"""How much do the headline probabilities depend on our choices?

Three kinds of uncertainty are kept apart:

* Monte Carlo (numerical) error: sampling noise from using a finite number of simulated futures. Tiny.
* Prior choice: the same model with different, separately motivated assumptions about the most subjective inputs.
  Implemented by importance-reweighting the main run (no re-simulation), so the futures are identical and only
  their weights change.
* Model structure: alternative equations for things the main model fixes by construction (no-sign-off autonomy,
  unordered automation, extra demand channels, payer pushback). Implemented by re-simulating.

The resulting range is a sensitivity band, not a confidence interval: it shows how far defensible alternative
choices move the answer.
"""
from __future__ import annotations

import numpy as np

from .params import CAL, PARAM_INDEX, REGIME_WEIGHTS
from .sampling import sample
from .simulate import COUNTERFACTUALS, STRUCTURES, YEARS, consistent_with_today, simulate, subset

OVERSUPPLY = 1.10
YRS = (2030, 2035, 2045, 2055, 2066)
BASE_W = np.array(REGIME_WEIGHTS)


def _panel_weights(slow, moderate, rapid):
    """Map a slow / moderate / rapid split onto the four regimes the same way as the main weights (model/calibrate.py)."""
    t = CAL["regimes"]["trend_share_of_moderate"]
    w = np.array([slow, moderate * t, moderate * (1 - t), rapid], dtype=float)
    return w / w.sum()

PRIOR_SETS = {
    "main": dict(label="This site's assumptions", weights=BASE_W, util=None,
                 note="AI-progress regimes weighted by the expert panel's latest wave (about 26/40/13/21); imaging growth per person starts near 1.2%/yr.",
                 sources=["leap_2026"]),
    "ai_skeptic": dict(label="Superforecasters, mid-2025", weights=_panel_weights(37.23, 48.88, 13.89), util=None,
                       note="The panel's superforecasters in its first wave (slow 37%, moderate 49%, rapid 14%), the most skeptical recent group forecast.",
                       sources=["leap_2025"]),
    "ai_bullish": dict(label="AI Futures Project", weights=np.array([0.05, 0.25, 0.10, 0.60]), util=None,
                       note="Transformative AI 60% likely: the AI Futures Project's August 2026 model puts superhuman AI researchers at a median of late 2028 and 90% by 2037, so about 60% by 2031 (the other regimes' split is a judgment).",
                       sources=["aifutures_2026", "ai2027"]),
    "imaging_restraint": dict(label="Imaging restraint", weights=BASE_W, util=(0.4, 0.7),
                              note="Imaging per person grows ~0.4%/yr: close to claims-based 2018-22 trends, plus payer and Medicare cost pressure (v1.5 assumed 0.6%/yr).",
                              sources=["christensen_util", "trustees_2026"]),
    "imaging_growth": dict(label="Imaging growth", weights=BASE_W, util=(1.8, 0.8),
                           note="Imaging per person grows ~1.8%/yr: what the history reconstruction implies for 2022-2026, near recent CT growth.",
                           sources=["smith_bindman_2025", "rosenkrantz_2025"]),
    "medicare_trend": dict(label="Medicare's imaging trend continues", weights=BASE_W, util=(2.1, 0.8),
                           note="Total imaging work per person grows ~2.5%/yr, what Medicare claims show for 2013-2025 (2.1 here plus 0.4 for work per exam).",
                           sources=["cms_psps", "cms_enrollment"]),
    "residency_slows": dict(label="Residency growth slows", weights=BASE_W, util=None, slot=(0.5, 0.6),
                            note="Positions grow only ~0.5%/yr as Medicare GME caps bind.", sources=["malhotra_2026"]),
    "residency_growth": dict(label="Residency growth continues", weights=BASE_W, util=None, slot=(1.9, 0.8),
                             note="Residency positions keep growing ~1.9%/yr, the 2010-2025 pace.", sources=["malhotra_2026"]),
    # the two corners: change both of the most consequential priors at once
    "favorable": dict(label="Lowest-risk combination: superforecasters + imaging growth", weights=_panel_weights(37.23, 48.88, 13.89),
                      util=(1.8, 0.8), note="Combines the two single changes that lower oversupply risk most.", sources=[]),
    "unfavorable": dict(label="Highest-risk combination: AI Futures Project + imaging restraint", weights=np.array([0.05, 0.25, 0.10, 0.60]),
                        util=(0.4, 0.7), note="Combines the two single changes that raise oversupply risk most.", sources=[]),
}
CORNERS = ("favorable", "unfavorable")
COMBINED_STRUCTURES = ("hi_assist_shortage_only",)


def _cond(o):
    keep = consistent_with_today(o)
    out = subset(o, keep)
    out["kept_share"] = float(keep.mean())
    return out


def _wquantile(x, w, q):
    i = np.argsort(x)
    c = np.cumsum(w[i])
    return float(x[i][np.searchsorted(c, q * c[-1])])


def _metrics(o, w):
    kept = o.get("kept_share")
    w = np.ones(len(o["R"])) if w is None else w
    w = w / w.sum()
    yi = {y: int(y - YEARS[0]) for y in YRS}
    ess = 1.0 / np.sum(w ** 2)
    out = {"ess": float(ess), "kept_share": kept}
    nt = o["regime"] != 3
    for y in YRS:
        i = yi[y]
        p = float(np.sum(w * (o["R"][:, i] > OVERSUPPLY)))
        p_nt = float(np.sum(w[nt] * (o["R"][nt, i] > OVERSUPPLY)) / max(np.sum(w[nt]), 1e-12))
        out[str(y)] = {
            "p_over": p,
            "p_over_non_tai": p_nt,
            "se": float(np.sqrt(p * (1 - p) / ess)),
            "p_short10": float(np.sum(w * (o["R"][:, i] < 0.9))),
            "p_over_pre": float(np.sum(w * (o["R"][:, i] * np.exp(o["adj"][:, i]) > OVERSUPPLY))),
            "p_below_today": float(np.sum(w * (o["D"][:, i] < 1.0))),
            "p_below_50": float(np.sum(w * (o["D"][:, i] < 0.5))),
            "p_jevons": float(np.sum(w * o["jevons"][:, i])),
            "D_p50": _wquantile(o["D"][:, i], w, 0.5),
        }
    return out


def _util_density(x, mu, sd):
    return np.exp(-0.5 * ((x - mu) / sd) ** 2) / sd


def prior_sets(s, o):
    """Importance-reweight the main run to each alternative prior set."""
    reg = o["regime"]
    freq = np.bincount(reg, minlength=4) / len(reg)
    base_u = PARAM_INDEX["util_g0"].args
    res = {}
    for key, ps in PRIOR_SETS.items():
        # relative to the prior regime weights, so conditioning on events applies to every set alike
        w = np.ones(len(reg)) if key == "main" else ps["weights"][reg] / BASE_W[reg]
        if ps["util"]:
            mu, sd = ps["util"]
            w = w * _util_density(s["util_g0"], mu, sd) / _util_density(s["util_g0"], base_u["mu"], base_u["sd"])
        if ps.get("slot"):  # slot_g has no factor loadings, so reweighting its marginal is exact
            mu, sd = ps["slot"]
            bs = PARAM_INDEX["slot_g"].args
            w = w * _util_density(s["slot_g"], mu, sd) / _util_density(s["slot_g"], bs["mu"], bs["sd"])
        res[key] = {"label": ps["label"], "note": ps["note"], "sources": ps["sources"], **_metrics(o, w)}
    return res


STRUCT_SHORT = {"base": "Main model", "no_signoff": "No radiologist on AI-first reads", "unordered": "Tiers automated in any order",
                "open_demand": "Much more new imaging", "payer_pushback": "Stronger payer pushback",
                "uncapped_new_uses": "New uses not capped by scanners", "no_shortage_today": "Little or no shortage today",
                "tai_gated": "Transformative boost waits for regulation", "no_adjustment": "No market adjustment", "shortage_only": "Surpluses not absorbed",
                "adj_cap15": "Adjustment limits at most 0.15", "adj_phys_max": "Adjustment limits at their physical caps",
                "adj_zero_start": "Adjustment starts from zero in 2026",
                "assistive_only": "Assistive AI only", "no_ai": "No further radiology AI",
                "market_no_hires": "Market fitted without the hires series",
                "surplus_cap10": "Surplus absorption capped at 10%", "no_shortage_ai": "No shortage-driven AI speed-up",
                "hi_assist": "High-efficiency assistive AI, no transformative AI needed",
                "hi_assist_shortage_only": "High-efficiency assistive AI + surpluses not absorbed",
                "tai_no_surplus": "No surplus return in transformative AI",
                "early_scope_shift": "Scope shift with assistive AI (earlier)",
                "ir_growth": "Integrated IR and NM positions keep growing",
                "return_measured": "Surplus absorption capped at imaging others read today",
                "return_noncardiac": "Only non-cardiac imaging can return",
                "slow_uptake": "AI-first reading spreads half as fast",
                "claims_speed": "Market speed refitted to Medicare claims",
                "claims_market": "Market speed and imaging growth refitted to Medicare claims"}


def structures(n: int = 20000, seed: int = 20261007, cached_no_hires: dict | None = None):
    """Re-simulate the same sampled futures under each alternative model structure."""
    s = sample(n, seed=seed)
    res = {}
    for key, label in STRUCTURES.items():
        o = _cond(simulate(s, structure=key))
        res[key] = {"label": STRUCT_SHORT[key], "detail": label, "counterfactual": key in COUNTERFACTUALS,
                    **_metrics(o, np.ones(len(o["R"])))}
    # the main prior rules out a balanced market today (0.88-0.99); re-simulate with no shortage in 2026
    s2 = dict(s)
    s2["ratio0"] = np.random.default_rng(seed + 1).uniform(0.95, 1.03, n)
    if cached_no_hires is not None:
        res["market_no_hires"] = cached_no_hires
    else:
        # market history refitted without the hires-per-graduate series (a weak proxy: it counts lateral moves and some
        # planned hires); the same posterior quantiles are mapped to the refitted table
        from .calibrate import market_table
        from .sampling import market_rows
        alt = market_table(exclude=("hires_per_graduate",), ensembles=2)
        s4 = dict(s)
        s4.update(market_rows(s["market_u"], {k: np.asarray(v) for k, v in alt["table"].items()}))
        res["market_no_hires"] = {"label": STRUCT_SHORT["market_no_hires"], "counterfactual": False,
                                  "detail": "Market speed, limits and today's balance refitted without the hires-per-graduate series",
                                  **_metrics(_cond(simulate(s4)), None)}
    # the market history refitted with Medicare claims as extra data (model/claims.py)
    from .claims import fits
    from .sampling import market_rows
    for kind, detail in (("speed", "How fast work moves between radiologists and other clinicians refitted to its measured shift in Medicare claims, 2010-2025"),
                         ("market", "As above, with growth in work per person since 2015 also taken from claims, and absorption capped at the imaging others read today")):
        s5 = dict(s)
        s5.update(market_rows(s["market_u"], {k: np.asarray(v) for k, v in fits()["fits"][kind]["table"].items()}))
        o5 = simulate(s5, structure="return_measured" if kind == "market" else "base")
        res[f"claims_{kind}"] = {"label": STRUCT_SHORT[f"claims_{kind}"], "counterfactual": False, "detail": detail, **_metrics(_cond(o5), None)}
    res["no_shortage_today"] = {"label": STRUCT_SHORT["no_shortage_today"], "counterfactual": False,
                                "detail": "Today's supply ÷ demand anywhere from 0.95 to 1.03 (main model: full range 0.88-0.99)",
                                **_metrics(_cond(simulate(s2)), None)}
    return res


def resim_check(n: int = 20000, seed: int = 20261007):
    """Cross-check of importance reweighting: re-simulate the imaging-growth prior sets by changing only the
    util_g0 marginal (the copula and every other input unchanged)."""
    from .params import PARAM_INDEX as PI
    out = {}
    p = PI["util_g0"]
    saved = dict(p.args)
    try:
        for key in ("imaging_restraint", "imaging_growth"):
            mu, sd = PRIOR_SETS[key]["util"]
            p.args.update(mu=mu, sd=sd)
            o = _cond(simulate(sample(n, seed=seed)))
            out[key] = {str(y): float((o["R"][:, int(y - YEARS[0])] > OVERSUPPLY).mean()) for y in YRS}
    finally:
        p.args.clear()
        p.args.update(saved)
    return out


def run(s, o, n: int = 20000, seed: int = 20261007, cached_no_hires: dict | None = None) -> dict:
    pri = prior_sets(s, o)
    st = structures(n, seed, cached_no_hires=cached_no_hires)
    band = {}
    for y in YRS:
        alts_all = [v for v in st.values() if not v["counterfactual"]]
        alts_single = [v for k, v in st.items() if not v["counterfactual"] and k not in COMBINED_STRUCTURES]
        single = [v[str(y)]["p_over"] for k, v in pri.items() if k not in CORNERS] + [v[str(y)]["p_over"] for v in alts_single]
        vals = single + [pri[k][str(y)]["p_over"] for k in CORNERS] + [st[k][str(y)]["p_over"] for k in COMBINED_STRUCTURES if k in st]
        jev = [v[str(y)]["p_jevons"] for v in pri.values()] + [v[str(y)]["p_jevons"] for v in alts_all]
        band[str(y)] = {"lo": min(vals), "hi": max(vals), "single_lo": min(single), "single_hi": max(single),
                        "jev_lo": min(jev), "jev_hi": max(jev)}
    min_ess = min(v["ess"] for v in pri.values())
    return {"priors": pri, "structures": st, "band": band, "n": n, "min_ess": min_ess, "resim_check": resim_check(n, seed)}
