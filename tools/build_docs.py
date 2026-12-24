"""Build REPORT.md (and docs/report.html) from report/REPORT.src.md.

* `{{ expr }}` placeholders are evaluated against the model outputs in outputs/, so every number in the
  report is regenerated whenever the model is re-run.
* `[@key]` / `[@a; @b]` citations become AMA-style superscript numbers in order of first appearance, and a
  numbered reference list is appended.

    python tools/build_docs.py
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model.params import PARAMS, REGIME_NAMES  # noqa: E402
from model.references import REFERENCES, format_ama  # noqa: E402
from model.stages import STAGES  # noqa: E402

OUT = ROOT / "outputs"


# ----------------------------------------------------------------------------------------------------- context
def _fmt_num(v: float) -> str:
    """Readable parameter values: years as integers, otherwise 3 significant digits."""
    return f"{v:.0f}" if abs(v) >= 1000 else f"{v:.3g}"


def _by(df: pd.DataFrame, key: str) -> dict:
    return {r[key]: r for r in df.to_dict("records")}


sm = _by(pd.read_csv(OUT / "summary_by_year.csv"), "year")
snt = _by(pd.read_csv(OUT / "summary_non_tai.csv"), "year")  # without the transformative branch (v2.0 layer 1)
br = json.loads((OUT / "bridge.json").read_text())
pr = _by(pd.read_csv(OUT / "probabilities_by_year.csv"), "year")
jv = _by(pd.read_csv(OUT / "jevons_by_year.csv"), "year")
rg = _by(pd.read_csv(OUT / "regimes.csv"), "regime")
tor = _by(pd.read_csv(OUT / "sensitivity_tornado.csv"), "group")
ev = pd.read_csv(OUT / "evidence_attribution.csv")
eta = pd.read_csv(OUT / "sensitivity_eta2.csv")
eta_nt = pd.read_csv(OUT / "sensitivity_eta2_excluding_transformative.csv")
val = json.loads((OUT / "validation.json").read_text())
x = json.loads((OUT / "extra_metrics.json").read_text())
bt = json.loads((OUT / "backtest.json").read_text())
rb = json.loads((OUT / "robustness.json").read_text())
hist = json.loads((OUT / "history.json").read_text())
mkt = json.loads((OUT / "market_fit.json").read_text())
cl = json.loads((OUT / "claims.json").read_text(), object_hook=lambda d: {int(k) if k.isdigit() else k: v for k, v in d.items()})
clm = {m["modality"]: m for m in cl["modalities"]}
cl_sd = json.loads((ROOT / "model" / "claims_fit.json").read_text())["shift_sd"]
cal = json.loads((ROOT / "model" / "calibration.json").read_text())
lab = x["labor"]
YEARS5 = (2030, 2035, 2045, 2055, 2066)


def pct(v, d=0):
    v = float(v) * 100
    if 0 < v < 0.5 and d == 0:
        return "<1%"
    if abs(v) < 0.5 * 10 ** -d:  # also -0.3% -> "0%", never "-0%"
        return "0%"
    return f"{v:.{d}f}%"


def num(v, d=2):
    return f"{float(v):.{d}f}".replace("-", "−")


def chg(v, d=0):
    out = f"{(float(v) - 1) * 100:+.{d}f}%"
    if float(out[:-1]) == 0:  # "+0%" or "-0%": say unchanged rather than print a signed zero
        return "about unchanged (0%)"
    return out.replace("-", "−")


def yr(v):
    return f"{float(v):.0f}"


def ev_shrink(grade, year, metric="D"):
    r = ev[(ev["grade"] == grade) & (ev["year"] == year) & (ev["metric"] == metric)].iloc[0]
    return r["shrink"]


def ev_n(grade):
    return int(ev[ev["grade"] == grade]["n_params"].iloc[0])


def headline_table():
    rows = ["| Metric | " + " | ".join(str(y) for y in YEARS5) + " |", "|---|" + "---|" * len(YEARS5)]

    def band(key, fmt):
        return [f"{fmt(sm[y][f'{key}_p50'])} ({fmt(sm[y][f'{key}_p10'])}–{fmt(sm[y][f'{key}_p90'])})" for y in YEARS5]

    def iqr(key, fmt):
        return [f"{fmt(sm[y][f'{key}_p25'])}–{fmt(sm[y][f'{key}_p75'])}" for y in YEARS5]

    f2 = lambda v: num(v, 2)  # noqa: E731
    fp = lambda v: pct(v, 0)  # noqa: E731
    lines = [
        ("**FTE demand** (2026 demand = 1): median (P10–P90)", band("demand", f2)),
        ("  FTE demand: P25–P75", iqr("demand", f2)),
        ("**FTE supply** (2026 demand = 1): median (P10–P90)", band("supplyd", f2)),
        ("  FTE supply: P25–P75", iqr("supplyd", f2)),
        (f"**Supply ÷ demand** (2026 ≈ {num(mkt['main']['ratio2026']['p50'])}): median (P10–P90)", band("ratio", f2)),
        ("  Supply ÷ demand: P25–P75", iqr("ratio", f2)),
        ("**AI productivity** (work per radiologist-hour, 2026 = 1)", band("productivity", f2)),
        ("  AI productivity: P25–P75", iqr("productivity", f2)),
        ("**AI-first / autonomous share** of interpretive work", band("autonomous", fp)),
        ("  AI-first share: P25–P75", iqr("autonomous", fp)),
        ("P(demand < 2026 level), after the market adjustment", [pct(sm[y]["p_demand_below_today"]) for y in YEARS5]),
        ("  P(workload < 2026 level) before the market adjustment", [pct(sm[y]["p_work_below_today_pre"]) for y in YEARS5]),
        ("P(demand < 80% of 2026)", [pct(sm[y]["p_demand_below_80"]) for y in YEARS5]),
        ("P(demand < 50% of 2026)", [pct(sm[y]["p_demand_below_50"]) for y in YEARS5]),
        ("P(supply > demand)", [pct(sm[y]["p_supply_exceeds_demand"]) for y in YEARS5]),
        ("**P(meaningful oversupply: S/D > 1.10)**", [pct(sm[y]["p_oversupply"]) for y in YEARS5]),
        ("  P(meaningful oversupply), stall, trend and fast AI only", [pct(snt[y]["p_oversupply"]) for y in YEARS5]),
        ("  P(surplus of 10%+ before the market adjustment)", [pct(sm[y]["p_oversupply_pre"]) for y in YEARS5]),
        ("  P(meaningful oversupply) if surpluses are not absorbed (§8.4)", [pct(rb["structures"]["shortage_only"][str(y)]["p_over"]) for y in YEARS5]),
        ("P(severe oversupply: S/D > 1.25)", [pct(sm[y]["p_severe_oversupply"]) for y in YEARS5]),
        ("P(shortage worse than 10%: S/D < 0.90)", [pct(sm[y]["p_shortage_10"]) for y in YEARS5]),
    ]
    for label, vals in lines:
        rows.append(f"| {label} | " + " | ".join(vals) + " |")
    return "\n".join(rows)


def jevons_md():
    ch = [c for c in jv[2035] if c.startswith("ch::")]
    rows = ["| | " + " | ".join(str(y) for y in YEARS5) + " |", "|---|" + "---|" * len(YEARS5)]
    rows.append("| Labor saved by AI productivity (mean, share of 2026 FTE) | " +
                " | ".join(num(jv[y]["labor_saved_mean"], 3) for y in YEARS5) + " |")
    for c in ch:
        rows.append(f"| ↳ induced: {c[4:]} | " + " | ".join(f"{float(jv[y][c]):+.3f}".replace("-", "−") for y in YEARS5) + " |")
    rows.append("| **Net AI-induced demand (mean)** | " + " | ".join(num(jv[y]["induced_mean"], 3) for y in YEARS5) + " |")
    rows.append("| Offset ratio, induced ÷ saved: median (P10–P90) | " + " | ".join(
        f"{num(jv[y]['offset_p50'])} ({num(jv[y]['offset_p10'])}–{num(jv[y]['offset_p90'])})" for y in YEARS5) + " |")
    rows.append("| Ratio of means | " + " | ".join(num(jv[y]["offset_mean_ratio"]) for y in YEARS5) + " |")
    rows.append("| **P(true Jevons paradox: induced > saved)** | " + " | ".join(pct(jv[y]["p_jevons"], 1) for y in YEARS5) + " |")
    return "\n".join(rows)


def regimes_md():
    rows = ["| AI regime | Weight | Timeline multiplier M | Median demand 2035 / 2045 / 2055 | AI productivity 2045 | "
            "AI-first share 2045 | P(oversupply) 2035 / 2045 / 2055 |", "|---|---|---|---|---|---|---|"]
    mdesc = {"Stall": "1.6–3.0", "Trend": "≈0.65–1.6 (median 1)", "Fast": "0.40–0.65", "Transformative": "0.25–0.45 + ceilings lifted"}
    from model.fmt import largest_remainder
    w = dict(zip(REGIME_NAMES, largest_remainder([rg[nm]["weight"] for nm in REGIME_NAMES])))
    for name in REGIME_NAMES:
        r = rg[name]
        rows.append(f"| {name} | {w[name]}% | {mdesc[name]} | {num(r['D2035_p50'])} / {num(r['D2045_p50'])} / "
                    f"{num(r['D2055_p50'])} | {num(r['P2045_p50'])}× | {pct(r['auto2045_p50'])} | "
                    f"{pct(r['pOver2035'])} / {pct(r['pOver2045'])} / {pct(r['pOver2055'])} |")
    return "\n".join(rows)


def tornado_md(focus_only=False):
    rows = ["| Assumption group (10th → 90th percentile) | Median demand 2035 | Median demand 2045 | Median demand 2055 | "
            "P(oversupply) 2035 | P(oversupply) 2045 | P(oversupply) 2055 |", "|---|---|---|---|---|---|---|"]
    for g, r in tor.items():
        if focus_only and not r["focus"]:
            continue
        star = "**" if r["focus"] else ""
        rows.append(f"| {star}{g}{star} | {num(r['D2035_p50_low'])} → {num(r['D2035_p50_high'])} | "
                    f"{num(r['D2045_p50_low'])} → {num(r['D2045_p50_high'])} | {num(r['D2055_p50_low'])} → {num(r['D2055_p50_high'])} | "
                    f"{pct(r['pOver2035_low'])} → {pct(r['pOver2035_high'])} | {pct(r['pOver2045_low'])} → {pct(r['pOver2045_high'])} | "
                    f"{pct(r['pOver2055_low'])} → {pct(r['pOver2055_high'])} |")
    b = next(iter(tor.values()))
    rows.append(f"| *All assumptions at their sampled distributions (reference)* | {num(b['D2035_p50_base'])} | {num(b['D2045_p50_base'])} | "
                f"{num(b['D2055_p50_base'])} | {pct(b['pOver2035_base'])} | {pct(b['pOver2045_base'])} | {pct(b['pOver2055_base'])} |")
    return "\n".join(rows)


def signposts_md():
    rows = ["| If we observe… | Share of simulated worlds | P(oversupply) 2035 | P(oversupply) 2045 | P(oversupply) 2055 | "
            "Median demand 2045 |", "|---|---|---|---|---|---|"]
    for r in x["signposts"]:
        rows.append(f"| {r['label']} | {pct(r['share'])} | {pct(r['p_over_2035'])} | {pct(r['p_over_2045'])} | "
                    f"{pct(r['p_over_2055'])} | {num(r['D2045_p50'])} |")
    return "\n".join(rows)


def eta_md(df=None, n=10):
    df = eta if df is None else df
    rows = ["| Rank | Parameter | Evidence | η² demand 2035 | η² demand 2045 | η² demand 2055 | η² S/D 2045 | Spearman ρ (demand 2045) |",
            "|---|---|---|---|---|---|---|---|"]
    for k, r in enumerate(df.sort_values("Demand 2045", ascending=False).head(n).to_dict("records"), 1):
        rows.append(f"| {k} | {r['label']} (`{r['param']}`) | {r['evidence']} | {num(r['Demand 2035'])} | {num(r['Demand 2045'])} | "
                    f"{num(r['Demand 2055'])} | {num(r['Supply/demand 2045'])} | {float(r['rho::Demand 2045']):+.2f} |")
    return "\n".join(rows)


def composition_md():
    labels = {"interp": "Interpretation / reporting", "draft": "Measurement & report drafting",
              "consult": "Clinical synthesis & consultation", "admin": "Administrative (protocoling, QA)",
              "proc": "Physical / procedural", "oversight": "AI oversight (new task)", "newtasks": "Other new radiologist tasks"}
    ys = ["2026", "2035", "2045", "2055", "2066"]
    rows = ["| Task | " + " | ".join(ys) + " |", "|---|" + "---|" * len(ys)]
    for k, lab in labels.items():
        rows.append(f"| {lab} | " + " | ".join(pct(x["composition"][y][k]) for y in ys) + " |")
    return "\n".join(rows)


def backtest_md():
    rows = ["| Occupation | Employment 2016 → 2025, actual | This method: median (80% interval) | BLS + trend combination, no AI layer | "
            "BLS projection (2016) | Prior trend | Inside 80% interval? | Frey & Osborne automation probability |", "|---|---|---|---|---|---|---|---|"]
    for r in bt["occupations"]:
        q = r["q"]
        rows.append(f"| {r['label']} | {num(r['actual'])} | {num(q['p50'])} ({num(q['p10'])}–{num(q['p90'])}) | {num(r['combo'])} | {num(r['bls'])} | "
                    f"{num(r['trend'])} | {'yes' if r['in80'] else 'no'} | {r['fo_prob']:.2f} |")
    return "\n".join(rows)


def _cites(keys):
    return "[" + "; ".join(f"@{k}" for k in keys) + "]"


MEAS = {
    "listings_per_seeker": ("ln(listings ÷ seekers) = 2 asinh(x ÷ 2f)", "0.25–0.30 in logs"),
    "desired_workload": ("net desired change = ln(supply ÷ demand)", "1.2 points"),
    "job_ads": ("ln ads = a + ln V + ln workforce", "0.15 in logs"),
    "hires_per_graduate": ("ln(hires ÷ 1,200) = c + 0.5 ln(V ÷ U)", "0.12–0.20 in logs"),
    "relative_pay_growth": ("pay growth gap = β × x(previous year)", "2 points"),
}


def market_data_md():
    rows = ["| Measurement | Years | Values | Linked to the imbalance x by | Error | Sources |", "|---|---|---|---|---|---|"]
    obs = list(csv.DictReader(open(ROOT / "data" / "market_indicators.csv")))
    for k, d in mkt["series"].items():
        src = sorted({x for o in obs if o["series"] == k for x in o["source"].split(";")})
        a, b = d["years"]
        rows.append(f"| {d['label']} | {a}–{b} | {d['n']} | {MEAS[k][0]} | {MEAS[k][1]} | {_cites(src)} |")
    return "\n".join(rows)


def market_fit_md():
    m, s0, n0 = mkt["main"], mkt["sym"], mkt["noadj"]
    q = lambda d, k, f=num: f"{f(d[k]['p50'])} ({f(d[k]['p10'])}–{f(d[k]['p90'])})"  # noqa: E731
    rows = ["| Quantity | Prior | Fitted: median (80%) | One limit for both sides | No adjustment |", "|---|---|---|---|---|",
            f"| Adjustment speed λ (share of a gap closed per year) | 0–0.8 | {q(m, 'lam')} | {q(s0, 'lam')} | 0 |",
            f"| Shortage-side limit (log) | 0–0.5 | {q(m, 'b')} | {q(s0, 'b')} | 0 |",
            f"| Surplus-side limit (log) | 0–{num(mkt['b_up_max'])} | {q(m, 'b_up')} | (same as above) | 0 |",
            f"| Balanced vacancy rate f | lognormal, median 0.05 | {q(m, 'f', lambda v: pct(v, 1))} | {q(s0, 'f', lambda v: pct(v, 1))} | {q(n0, 'f', lambda v: pct(v, 1))} |",
            f"| Pay response β | lognormal, median 1 | {q(m, 'beta')} | {q(s0, 'beta')} | {q(n0, 'beta')} |",
            f"| Supply ÷ demand, 2026 | (derived) | {q(m, 'ratio2026')} | {q(s0, 'ratio2026')} | {q(n0, 'ratio2026')} |",
            f"| Cumulative adjustment since 1995, in 2026 (log) | (derived) | {q(m, 'adj2026')} | {q(s0, 'adj2026')} | 0 |",
            f"| Work per person, 2022–2026 (%/yr) | 0.5–3.0 | {q(m, 'work_2022_2026', lambda v: f'{v:.1f}')} | "
            f"{q(s0, 'work_2022_2026', lambda v: f'{v:.1f}')} | {q(n0, 'work_2022_2026', lambda v: f'{v:.1f}')} |"]
    return "\n".join(rows)


def bridge_md():
    """v1.9 -> v2.0, one change at a time (model/bridge.py)."""
    rows = ["| Step | Futures kept | Transformative share | P(oversupply) 2035 | 2045 | 2055 | Stall–fast only: 2035 | 2045 | 2055 | Median demand 2045 |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in br:
        rows.append(f"| {r['label']} | {pct(r['kept_share'])} | {pct(r['tai_share'])} | " +
                    " | ".join(pct(r[y]['p_over']) for y in ("2035", "2045", "2055")) + " | " +
                    " | ".join(pct(r[y]['p_over_non_tai']) for y in ("2035", "2045", "2055")) +
                    f" | {num(r['2045']['D_p50'])} |")
    return "\n".join(rows)


def fee_md():
    """Fee-revaluation readout (model/labor.py): medians, stall–fast futures / all futures."""
    rows = ["| Share of AI time savings recaptured by fee cuts | Year | Fee per unit of work | Studies per day for constant income | "
            "Hours per day for those studies | Revenue per radiologist at 2026 hours (capped by available work) |",
            "|---|---|---|---|---|---|"]
    fa, fn = lab["fees"], lab["fees_non_tai"]
    for k, lab_ in (("0.0", "0% (fees fixed)"), ("0.5", "50%"), ("1.0", "100% (fees fall with time saved)")):
        for y in ("2035", "2045"):
            g = lambda m: f"{num(fn[k][y][m]['p50'])} / {num(fa[k][y][m]['p50'])}"  # noqa: E731
            rows.append(f"| {lab_} | {y} | {g('fee')} | {g('volume')} | {g('hours')} | {g('revenue')} |")
    return "\n".join(rows)


def later_risk_share():
    """'all but 2' / 'all': how many tested variants (prior sets and non-counterfactual structures) have lower
    oversupply risk in 2035 than in both 2045 and 2055."""
    vs = list(rb["priors"].values()) + [v for k, v in rb["structures"].items() if k != "base" and not v["counterfactual"]]
    bad = sum(1 for v in vs if v["2035"]["p_over"] >= min(v["2045"]["p_over"], v["2055"]["p_over"]))
    return "all" if bad == 0 else f"all but {bad}"


def bt_known():
    """'9, 14, 22 and 27': measurements published by each back-test start year."""
    v = [str(mkt["backtest"]["n_known"][str(t)]) for t in mkt["backtest"]["origins"]]
    return ", ".join(v[:-1]) + " and " + v[-1]


def backtest_scores_md():
    bt = mkt["backtest"]
    names = [("model_trend", "Accounting + adjustment, recent trend in demand (v1.6 rule)"),
             ("model_blend", "Accounting + adjustment, halfway between recent and long-run demand growth"),
             ("model", "Accounting + adjustment, long-run demand growth"),
             ("noadj_trend", "Accounting only, recent trend"), ("noadj", "Accounting only, long-run"),
             ("persistence", "Persistence: no change from the last state, drifting at the historical rate"),
             ("balanced", "Always balanced: supply ÷ demand near 1 with the historical spread")]
    hdr = " | ".join(f"From {t} ({bt['n_obs'][str(t)]})" for t in bt["origins"])
    rows = [f"| Forecasting rule | All | {hdr} |", "|---|---|" + "---|" * len(bt["origins"])]
    for k, lab_ in names:
        rows.append(f"| {lab_} | **{num(bt['summary'][k])}** | " + " | ".join(num(bt["by_origin"][str(t)][k]) for t in bt["origins"]) + " |")
    return "\n".join(rows)


def adoption_md():
    names = {"cad_mammography": "CAD for screening mammography", "ehr_hospitals": "Hospital electronic health records",
             "dbt_facilities": "Breast tomosynthesis", "ffdm_units": "Digital mammography"}
    rows = ["| Technology | Permitted and paid for | Years to half of eventual uptake | Shape (width) | Eventual uptake | Sources |",
            "|---|---|---|---|---|---|"]
    for k, f in cal["adoption"]["fits"].items():
        rows.append(f"| {names[k]} | {f['event']} | {f['half']:.1f} | {f['width']:.1f} | {pct(f['ceiling'])} | {_cites(f['sources'])} |")
    return "\n".join(rows)


def history_drivers_md():
    lab = {"demo": "Population and aging", "work": "Radiologist work per person", "prod": "Work capacity per radiologist",
           "supply": "Practicing radiologists (FTE)"}
    rows = ["| Driver | Years | Range used (%/yr) | Fitted: median (80%) | Sources |", "|---|---|---|---|---|"]
    for k, d in mkt["main"]["drivers"].items():
        a, b = d["years"]
        q = d["post"]
        src = _cites(hist["drivers_meta"][d["driver"]]["sources"])
        rows.append(f"| {lab[d['driver']]} | {a}–{b} | {d['lo']:g} to {d['hi']:g} | {q['p50']:.1f} ({q['p10']:.1f} to {q['p90']:.1f}) | {src} |")
    return "\n".join(rows)


def history_supply_md():
    s = hist["supply"]
    rows = ["| Check | Measured | v1.9 machinery (flat entry before 1995) | v2.0 (fitted; used by the forecast) |",
            "|---|---|---|---|"]
    for h in s["headcount"]:
        a, b = h["years"]
        rows.append(f"| Practicing radiologists, {a}→{b} | {chg(1 + h['growth'])} [@{h['source']}] | {chg(1 + h['v19'])} | "
                    f"{chg(1 + h['v20'])} |")
    for e in s["exits"]:
        rows.append(f"| Share of radiologists leaving practice, {e['year']} | {pct(e['rate'], 1)} [@rula_2026] | "
                    f"{pct(e['v19'], 1)} | {pct(e['v20'], 1)} |")
    c, f = s["career"], s["flat_2055"]
    rows.append(f"| Mean career length (years) | {c['lo']:.1f}–{c['hi']:.1f} [@christensen_supply] | {c['v19']:.1f} | {c['v20']:.1f} |")
    rows.append(f"| Flat positions after 2024: radiologists in 2055 vs 2023 | {chg(f['target'])} [@christensen_supply] | "
                f"{chg(f['v19'])} (with 1.20 entrants per DR position) | {chg(f['v20'])} |")
    return "\n".join(rows)


def pay_md():
    ys = ("2030", "2035", "2045", "2055")
    by = lab["by_year"]
    rows = ["| | " + " | ".join(ys) + " |", "|---|" + "---|" * len(ys)]
    rows.append("| Radiologist pay ÷ other physicians' pay, 2026 = 1: median (80%) | " +
                " | ".join(f"{num(by[y]['pay_p50'])} ({num(by[y]['pay_p10'])}–{num(by[y]['pay_p90'])})" for y in ys) + " |")
    rows.append("| P(relative pay at least 10% below 2026) | " + " | ".join(pct(by[y]["p_pay_down10"]) for y in ys) + " |")
    rows.append("| P(relative pay at least 10% above 2026) | " + " | ".join(pct(by[y]["p_pay_up10"]) for y in ys) + " |")
    rows.append(f"| P(job market at least as weak as 2012–13, supply ÷ demand ≥ {lab['r_2012']:.2f}) | " +
                " | ".join(pct(by[y]["p_weak_hiring"]) for y in ys) + " |")
    rows.append("| P(meaningful oversupply, > 1.10) | " + " | ".join(pct(sm[int(y)]["p_oversupply"]) for y in ys) + " |")
    return "\n".join(rows)


def robust_md():
    ys = ("2035", "2045", "2055")
    rows = ["| Prior set or structure | " + " | ".join(f"P(oversupply) {y}" for y in ys) + " | P(Jevons) 2045 | Median demand 2045 |",
            "|---|" + "---|" * (len(ys) + 2)]
    for kind, d in (("Prior", rb["priors"]), ("Structure", rb["structures"])):
        for k, v in d.items():
            if kind == "Structure" and (k == "base" or v.get("counterfactual")):
                continue
            rows.append(f"| {kind}: {v['label']} | " + " | ".join(pct(v[y]["p_over"]) for y in ys) +
                        f" | {pct(v['2045']['p_jevons'])} | {num(v['2045']['D_p50'])} |")
    b = rb["band"]
    rows.append("| **Range across rows** | " + " | ".join(f"**{pct(b[y]['lo'])}–{pct(b[y]['hi'])}**" for y in ys) +
                f" | **{pct(b['2045']['jev_lo'])}–{pct(b['2045']['jev_hi'])}** | |")
    for k, v in rb["structures"].items():
        if v.get("counterfactual"):
            rows.append(f"| Counterfactual: {v['label']} | " + " | ".join(pct(v[y]["p_over"]) for y in ys) +
                        f" | {pct(v['2045']['p_jevons'])} | {num(v['2045']['D_p50'])} |")
    return "\n".join(rows)


def predictions_md():
    rows = ["| Check | Event | Resolution | Model's forecast |", "|---|---|---|---|"]
    for p in _fj["extra"]["predictions"]:  # the archived record for this release, not a recomputation
        f = f"{pct(p['p'])} chance" if "p" in p else f"{p['p50']:,.0f} (80% range {p['p10']:,.0f}–{p['p90']:,.0f})"
        rows.append(f"| {p['check']} | {p['event']} | {p['resolution']} | {f} |")
    return "\n".join(rows)


def pipeline_md():
    tiers = ["Tier 1 — normal radiographs & negative screens", "Tier 2 — other radiographs, screening mammography, standardized follow-up",
             "Tier 3 — most CT, MRI, US & NM", "Tier 4 — hardest remaining work"]
    stages = ["Capable", "Validated", "FDA-authorized", "Paid & liability-accepted", "50% of eventual adoption"]
    rows = ["| Tier | " + " | ".join(stages) + " |", "|---|" + "---|" * len(stages)]
    for j, t in enumerate(tiers):
        cells = [f"{yr(x['stages_p50'][j][k])} ({yr(x['stages_p10'][j][k])}–{yr(x['stages_p90'][j][k])})" for k in range(5)]
        rows.append(f"| {t} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def params_md():
    rows = ["| Group | Parameter | Distribution | P10 / P50 / P90 | Unit | Evidence | Sources & notes |", "|---|---|---|---|---|---|---|"]
    for p in PARAMS:
        q = p.quantiles()
        src = ", ".join(f"[@{s}]" for s in p.sources)
        corr = ", ".join(f"{k}: {v:+.1f}" for k, v in p.loadings.items())
        note = (p.note + (f" *Factor loadings: {corr}.*" if corr else "")).replace("|", "/")
        rows.append(f"| {p.group} | {p.label} (`{p.name}`) | {p.summary()} | {_fmt_num(q[0])} / {_fmt_num(q[1])} / {_fmt_num(q[2])} | {p.unit} | "
                    f"**{p.evidence}** | {src} {note} |")
    return "\n".join(rows)


_fj = json.loads((ROOT / "docs" / "data" / "forecast.json").read_text())
n_sims, n_drawn = _fj["n_sims"], _fj["n_drawn"]
SECTIONS = {
    "question": ("sec-question", "§1"), "approach": ("sec-approach", "§2"), "evidence": ("sec-evidence", "§3"),
    "model": ("sec-model", "§4"), "baseline": ("sec-baseline", "§4.1"), "ai": ("sec-ai", "§4.2"),
    "pipeline": ("sec-pipeline", "§4.3"), "jevons": ("sec-jevons", "§4.4"), "supply": ("sec-supply", "§4.5"),
    "uncertainty": ("sec-uncertainty", "§4.6"), "params": ("sec-params", "§5"), "validation": ("sec-validation", "§6"),
    "results": ("sec-results", "§7"), "ds": ("sec-ds", "§7.1"), "balance": ("sec-balance", "§7.2"),
    "aiprod": ("sec-aiprod", "§7.3"), "jevres": ("sec-jevres", "§7.4"), "regimes": ("sec-regimes", "§7.5"),
    "tasks": ("sec-tasks", "§7.6"), "baseres": ("sec-baseres", "§7.7"), "sensitivity": ("sec-sensitivity", "§8"),
    "tornado": ("sec-tornado", "§8.1"), "eta": ("sec-eta", "§8.2"), "evshare": ("sec-evshare", "§8.3"),
    "careers": ("sec-careers", "§9"), "margins": ("sec-margins", "§9.2"), "signposts": ("sec-signposts", "§9.3"),
    "limits": ("sec-limits", "§10"), "repro": ("sec-repro", "§11"), "approaches": ("sec-approaches", "§2.1"),
    "backtest": ("sec-backtest", "§6.2"), "robust": ("sec-robust", "§8.4"), "history": ("sec-history", "§6.3"),
    "market": ("sec-market", "§4.7"),
}


def m(key):
    """Inline link from a claim to the section that supports it."""
    anchor, label = SECTIONS[key]
    return f'<sup>[{label}](#{anchor} "Method / evidence for this claim")</sup>'


def anchor(key):
    return f'<a name="{SECTIONS[key][0]}"></a>'


def stage_table():
    """Career stages, both layers: stall, trend and fast AI only / all futures."""
    two = lambda r, k: f"{pct(r[k + '_nt'])} / {pct(r[k])}"  # noqa: E731
    rows = ["| Where you are in fall 2026 | Typical first attending year* | P(meaningful oversupply) when you start | 10 years in | 20 years in | "
            "30 years in (or 2066) | In at least one year from your start to 2066 | P(meaningful shortage) when you start |",
            "|---|---|---|---|---|---|---|---|"]
    for r in x["stages"]:
        rows.append(f"| {r['label']} | {r['start']} | {two(r, 'entry_p_over')} | {two(r, 'y10_p_over')} | "
                    f"{two(r, 'y20_p_over')} | {two(r, 'y30_p_over')} ({r['y30_year']}) | {two(r, 'p_any_over_career')} | "
                    f"{two(r, 'entry_p_short10')} |")
    return "\n".join(rows)


from model.supply_fit import IRNM_2024  # noqa: E402
from model.version import VERSION  # noqa: E402
CTX = dict(cl=cl, clm=clm, cl_sd=cl_sd, version=VERSION, irnm2024=IRNM_2024, snt=snt, br=br, bridge_md=bridge_md, fee_md=fee_md, _fj=_fj, m=m, anchor=anchor, stage_table=stage_table, n_params=len(PARAMS), n_sims=n_sims, n_drawn=n_drawn, len=len, sm=sm, pr=pr, jv=jv, rg=rg, tor=tor, val=val, x=x, pct=pct, num=num, chg=chg, yr=yr, ev_shrink=ev_shrink,
           ev_n=ev_n, headline_table=headline_table, jevons_md=jevons_md, regimes_md=regimes_md, tornado_md=tornado_md,
           signposts_md=signposts_md, backtest_md=backtest_md, bt=bt, robust_md=robust_md, rb=rb, predictions_md=predictions_md, eta_md=eta_md, eta_nt=eta_nt, composition_md=composition_md, pipeline_md=pipeline_md,
           params_md=params_md, float=float, round=round, abs=abs, min=min, max=max, hist=hist, lab=lab,
           history_drivers_md=history_drivers_md, history_supply_md=history_supply_md, pay_md=pay_md, mkt=mkt, cal=cal,
           market_data_md=market_data_md, market_fit_md=market_fit_md, bt_known=bt_known, later_risk_share=later_risk_share, backtest_scores_md=backtest_scores_md, adoption_md=adoption_md)


def fill(text: str) -> str:
    def rep(m):
        return str(eval(m.group(1), {"__builtins__": {}}, CTX))  # noqa: S307 (trusted local template)

    # iterate because tables can contain citations but not placeholders
    return re.sub(r"\{\{(.+?)\}\}", rep, text, flags=re.S)


# ----------------------------------------------------------------------------------------------------- citations
def _ranges(nums):
    nums = sorted(set(nums))
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(f"{nums[i]}-{nums[j]}" if j - i >= 2 else ",".join(str(n) for n in nums[i:j + 1]))
        i = j + 1
    return ",".join(out)


def cite(text: str):
    """Replace [@a; @b] with linked AMA superscripts; record each occurrence for back-links."""
    order: list[str] = []
    occ: dict[int, int] = {}

    def link(n):
        return f"[{n}](#ref-{n})"

    def rep(mobj):
        keys = [k.strip().lstrip("@") for k in mobj.group(1).split(";")]
        nums = []
        for k in keys:
            if k not in REFERENCES:
                raise KeyError(f"unknown citation key: {k}")
            if k not in order:
                order.append(k)
            nums.append(order.index(k) + 1)
        nums = sorted(set(nums))
        anchors = ""
        for n in nums:
            occ[n] = occ.get(n, 0) + 1
            anchors += f'<a name="c{n}-{occ[n]}"></a>'
        # ranges of 3+ consecutive numbers are shown as first-last (AMA)
        parts, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            if j - i >= 2:
                parts.append(f"{link(nums[i])}-{link(nums[j])}")
            else:
                parts.extend(link(n) for n in nums[i:j + 1])
            i = j + 1
        return f"{anchors}<sup>{','.join(parts)}</sup>"

    body = re.sub(r"\[(@[^\]]+)\]", rep, text)
    return body, order, occ


def ama_md(s: str) -> str:
    return s.replace("<i>", "*").replace("</i>", "*").replace("&amp;", "&")


def build():
    src = (ROOT / "report" / "REPORT.src.md").read_text()
    body = fill(src)
    body, order, occ = cite(body)
    refs = ["", '<a name="references"></a>', "", "## References", "",
            "*AMA Manual of Style, 11th edition. ↩ links return to each place a source is cited.*", ""]
    letters = "abcdefghijklmnopqrstuvwxyz"
    for n, k in enumerate(order, 1):
        back = " ".join(f"[↩{letters[i] if occ[n] > 1 else ''}](#c{n}-{i + 1})" for i in range(occ.get(n, 0)))
        refs.append(f'{n}. <a name="ref-{n}"></a>{format_ama(k, "md")} {back}')
    marker = "<!-- REFERENCES -->"
    body = body.replace(marker, "\n".join(refs)) if marker in body else body + "\n".join(refs)
    (ROOT / "REPORT.md").write_text(body)
    print(f"REPORT.md: {len(body.split())} words, {len(order)} references")
    build_html(body)


def build_html(md_text: str):
    try:
        import markdown
    except ImportError:
        print("python-markdown not installed; skipping docs/report.html")
        return
    # protect TeX from the markdown parser (underscores/asterisks), restore afterwards for KaTeX
    stash: list[str] = []

    def keep(m):
        stash.append(m.group(0))
        return f"@@MATH{len(stash) - 1}@@"

    md_text = re.sub(r"\$\$.+?\$\$", keep, md_text, flags=re.S)
    md_text = re.sub(r"(?<![\\$])\$(?!\s)([^$\n]+?)\$", keep, md_text)
    html = markdown.markdown(md_text, extensions=["tables", "fenced_code", "toc", "attr_list"])
    html = re.sub(r"@@MATH(\d+)@@", lambda m: stash[int(m.group(1))].replace("<", "&lt;").replace(">", "&gt;"), html)
    html = html.replace('src="figures/', 'src="figures/')
    html = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',
                  lambda m: '<pre class="mermaid">' + m.group(1).replace("&gt;", ">").replace("&lt;", "<").replace("&amp;", "&") + "</pre>",
                  html, flags=re.S)
    tpl = (ROOT / "report" / "report_template.html").read_text()
    (ROOT / "docs" / "report.html").write_text(tpl.replace("<!--CONTENT-->", html))
    dst = ROOT / "docs" / "figures"
    dst.mkdir(exist_ok=True)
    for f in [*(ROOT / "figures").glob("*.png"), *(ROOT / "figures").glob("*.svg")]:
        shutil.copy2(f, dst / f.name)
    print("docs/report.html written")


def readme_block() -> str:
    """Headline numbers for README.md (between the RESULTS markers), regenerated with the report."""
    ys = YEARS5
    row = lambda label, vals: f"| {label} | " + " | ".join(vals) + " |"  # noqa: E731
    band = lambda k, f: [f"{f(sm[y][k + '_p50'])} ({f(sm[y][k + '_p10'])}–{f(sm[y][k + '_p90'])})" for y in ys]  # noqa: E731
    f2 = lambda v: num(v, 2)  # noqa: E731
    lines = ["| | " + " | ".join(map(str, ys)) + " |", "|---|" + "---|" * len(ys),
             row("FTE demand, median (P10–P90), 2026 demand = 1", band("demand", f2)),
             row("FTE supply, median, 2026 demand = 1", [f2(sm[y]["supplyd_p50"]) for y in ys]),
             row(f"Supply ÷ demand, median (2026 ≈ {num(mkt['main']['ratio2026']['p50'])})", [f2(sm[y]["ratio_p50"]) for y in ys]),
             row("AI productivity, median", [f"{float(sm[y]['productivity_p50']):.2f}×" for y in ys]),
             row("AI-first / autonomous share, median", [pct(sm[y]["autonomous_p50"]) for y in ys]),
             row("P(demand < 2026), after the market adjustment", [pct(sm[y]["p_demand_below_today"]) for y in ys]),
             row("P(workload < 2026) before the market adjustment", [pct(sm[y]["p_work_below_today_pre"]) for y in ys]),
             row("P(demand < 50% of 2026)", [pct(sm[y]["p_demand_below_50"]) for y in ys]),
             row("**P(meaningful oversupply, S/D > 1.10)**", [f"**{pct(sm[y]['p_oversupply'])}**" for y in ys]),
             row("P(meaningful oversupply), stall, trend and fast AI only", [pct(snt[y]["p_oversupply"]) for y in ys]),
             row("P(surplus of 10%+ before the market adjustment)", [pct(sm[y]["p_oversupply_pre"]) for y in ys]),
             row("P(true Jevons paradox)", [pct(jv[y]["p_jevons"]) for y in ys])]
    ts = x["tai_split"]["2045"]
    bts = mkt["backtest"]["summary"]
    para = (f"**In one paragraph:** these are shares of simulated futures under the model's assumptions, not measured odds. Today's "
            f"shortage most likely eases into rough balance by the mid-2030s. Meaningful oversupply occurs in "
            f"{pct(sm[2035]['p_oversupply'])} of futures in 2035, {pct(sm[2045]['p_oversupply'])} in 2045 and {pct(sm[2055]['p_oversupply'])} in 2055. "
            f"Most of it comes from one input: a transformative-AI branch weighted {pct(cal['regimes']['weights'][3])}, the probability a standing "
            f"expert panel gives to rapid AI progress by 2030, in which {pct(ts['p_over_tai'])} of futures are oversupplied in 2045, against "
            f"{pct(ts['p_over_other'])} of the rest. A meaningful shortage is {pct(sm[2045]['p_shortage_10'])} likely in 2045. The market's "
            f"response is fitted to {mkt['n_obs']} measurements of radiology's job market since 1995 (job listings per seeker, desired "
            f"workload, job ads, hires and pay): refitted at four past dates, a market adjustment forecast later measurements better than "
            f"accounting alone (log score {num(bts['model'])} vs {num(bts['noadj'])}), but neither beat assuming a balanced market "
            f"({num(bts['balanced'])}). If the market absorbed shortages but not surpluses, the 2045 figure would be "
            f"{pct(rb['structures']['shortage_only']['2045']['p_over'])}. With the AI Futures Project's view of AI progress it is "
            f"{pct(rb['priors']['ai_bullish']['2045']['p_over'])}, with mid-2025 superforecasters' {pct(rb['priors']['ai_skeptic']['2045']['p_over'])}; "
            f"across all tested alternatives {pct(rb['band']['2045']['lo'])} to {pct(rb['band']['2045']['hi'])} (report §4.6, §6.3, §8.4).")
    return "\n".join(lines) + "\n\n*Numbers from the default run (`python run_model.py`, seed 20261007), regenerated by `tools/build_docs.py`.*\n\n" + para


def update_readme():
    p = ROOT / "README.md"
    text = p.read_text()
    a, b = "<!-- RESULTS:START -->", "<!-- RESULTS:END -->"
    if a in text and b in text:
        text = text[: text.index(a) + len(a)] + "\n" + readme_block() + "\n" + text[text.index(b):]
        p.write_text(text)
        print("README.md results updated")


if __name__ == "__main__":
    build()
    update_readme()
