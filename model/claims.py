"""Three of the model's inputs checked against Medicare claims (data/claims/, built by tools/build_claims.py).

1. Imaging growth. Radiologists' work per Medicare beneficiary, every year valued at 2025 work RVUs and adjusted for the
   changing ages of fee-for-service beneficiaries. The MEPS household survey carries it over to people of all ages.
2. The market adjustment. The model says work moves toward radiologists in a surplus and away in a shortage; claims show
   how far their share of imaging work really moved, holding the mix of exams fixed.
3. Room to absorb a surplus. How much imaging other clinicians still read, in work RVUs, in 2025.

None of this changes the main model, whose predictions are archived. The market history is refitted with the claims as
extra data, and the forecast is rerun with that fit as an alternative (model/robustness.py).

    python -m model.claims        # refits (about 3 min on 8 cores) -> model/claims_fit.json
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "claims"
FIT = Path(__file__).with_name("claims_fit.json")
CARDIAC = ("Echocardiography", "Nuclear/PET")  # read mostly by cardiologists; the nuclear part is mostly heart perfusion scans
SHIFT_WINDOWS = ((2010, 2018), (2018, 2025))   # soft market, then shortage
SHIFT_SD = 0.02    # one payer, and one of several ways a market can adjust: wide on purpose
ERA_HALFWIDTH = 1.25  # points per year either side of the measured growth, as wide as the ranges they replace
ERAS = {"work_2015_2019": (2014, 2019), "work_2020_2021": (2019, 2021), "work_2022_2026": (2021, 2025)}
ROWS = 4000


@lru_cache
def _tables():
    y = pd.read_csv(DATA / "medicare_by_year.csv", index_col="year")
    m = pd.read_csv(DATA / "imaging_by_reader.csv")
    return y, m, pd.read_csv(DATA / "meps_trend.csv"), json.loads((DATA / "constants.json").read_text())


@lru_cache
def return_room() -> dict:
    """Imaging other clinicians read in 2025, as a share of all radiologists' work: everything, and without cardiac imaging."""
    y, m, _, _ = _tables()
    o = m[(m.year == 2025) & (m.reader == "other")].set_index("modality").work_rvu / y.radiologist_work_rvu_all_services[2025]
    return {"all": float(o.sum()), "noncardiac": float(o.drop(list(CARDIAC)).sum()), "by_modality": o.round(4).to_dict()}


def growth() -> dict:
    y, m, tr, const = _tables()
    work = m[m.reader == "radiologist"].groupby("year").work_rvu.sum()
    raw = (work / y.part_b_ffs_beneficiaries).dropna()
    adj = raw / y.age_mix_index.reindex(raw.index)
    rate = lambda s, a, b: float(100 * np.log(s[b] / s[a]) / (b - a))
    t = np.array([v for v in range(2013, 2024) if v != 2020], dtype=float)  # the survey's years, for a like-for-like trend
    matched = float(100 * np.polyfit(t, np.log(adj[t.astype(int)].values), 1)[0])
    s = tr.set_index(["group", "level_shift_2018"])
    # The survey was redesigned in 2018. Read as one trend it overstates, and with a break it understates, what claims show for
    # people 65 and over; the mix of the two readings that matches claims there is applied to everyone else.
    mix = (matched - s.slope["65+", 1]) / (s.slope["65+", 0] - s.slope["65+", 1])
    survey = {g: float(mix * s.slope[g, 0] + (1 - mix) * s.slope[g, 1]) for g in ("all", "65+", "<65")}
    # second route: claims for 65+, minus the survey's gap between older and younger people
    gap = float(np.mean([s.slope["65+", b] - s.slope["<65", b] for b in (0, 1)]))
    share = const["meps_share_65_plus"]
    route2 = share * matched + (1 - share) * (matched - gap)
    se = float(np.hypot(mix * s.se["all", 0], (1 - mix) * s.se["all", 1]))
    from .params import PARAM_INDEX as PI
    assumed = PI["util_g0"].args["mu"] + PI["cmplx_g0"].args["mu"]
    return dict(medicare_raw=rate(raw, 2013, 2025), medicare=rate(adj, 2013, 2025), medicare_2013_19=rate(adj, 2013, 2019),
                medicare_2019_25=rate(adj, 2019, 2025), medicare_2022_25=rate(adj, 2022, 2025), medicare_matched=matched,
                survey=survey, survey_mix=float(mix), gap_65=gap, share_65=share, all_ages=(survey["all"], route2), se=se,
                model_assumes=float(assumed), index={int(k): float(v / adj[2013]) for k, v in adj.items()},
                eras={k: rate(adj, a, b) for k, (a, b) in ERAS.items()})


def by_modality() -> list[dict]:
    y, m, _, _ = _tables()
    out = []
    for name, d in m.groupby("modality"):
        w = d.pivot_table(index="year", columns="reader", values="work_rvu", aggfunc="sum").fillna(0)
        r = (w.radiologist / y.part_b_ffs_beneficiaries).dropna()
        out.append(dict(modality=name, share_2025=float(w.radiologist[2025] / m[(m.reader == "radiologist") & (m.year == 2025)].work_rvu.sum()),
                        growth=float(100 * np.log(r[2025] / r[2013]) / 12), read_by_rad=float(w.radiologist[2025] / w.loc[2025].sum()),
                        read_by_rad_2013=float(w.radiologist[2013] / w.loc[2013].sum()), other_work=float(w.other[2025] / 1e6),
                        rad_work=float(w.radiologist[2025] / 1e6), index={int(k): float(v / r[2013]) for k, v in r.items()}))
    return sorted(out, key=lambda d: -d["rad_work"])


def shift() -> dict:
    """Change in radiologists' share of imaging work (log): the mean of holding exam codes fixed and holding modalities fixed."""
    y, _, _, _ = _tables()
    s = y[["share_shift_within_modality", "share_shift_within_code"]]
    out = {f"{a}_{b}": dict(modality=float(s.iloc[:, 0][b] - s.iloc[:, 0][a]), code=float(s.iloc[:, 1][b] - s.iloc[:, 1][a])) for a, b in SHIFT_WINDOWS}
    for d in out.values():
        d["mean"] = (d["modality"] + d["code"]) / 2
    return out


def paid_ai() -> dict:
    p = pd.read_csv(DATA / "paid_ai.csv")
    t = p.pivot_table(index="year", columns="service", values="services", aggfunc="sum").fillna(0)
    n = {c: next(k for k in t if k.startswith(c)) for c in ("Autonomous", "AI blood", "AI coronary", "Coronary", "Screening mam", "Screening tomo")}
    ct, mam = t[n["Coronary"]], t[n["Screening mam"]]
    pick = lambda s, a=2018: {int(k): float(v) for k, v in s.items() if k >= a}
    return dict(ffrct_share=pick(t[n["AI blood"]] / ct), plaque_share=pick(t[n["AI coronary"]] / ct, 2022),
                retina=pick(t[n["Autonomous"]], 2021), tomo_share=pick(t[n["Screening tomo"]] / mam))


def advantage() -> dict:
    d = pd.read_csv(DATA / "advantage_vs_ffs.csv").set_index(["kind", "year"])
    g = lambda c, k: float(100 * np.log(d[c][k, 2023] / d[c][k, 2019]) / 4)
    return {k: dict(advantage=g("advantage_per_1000", k), ffs=g("ffs_per_1000", k)) for k in ("CT", "MRI", "Radiography", "Ultrasound")}


# ------------------------------------------------------------------------------------------------ refits
def era_ranges() -> dict:
    """All-ages work-growth range for each recent era of the market history: Medicare's rate less the older-younger gap."""
    g = growth()
    off = (1 - g["share_65"]) * g["gap_65"]
    return {k: (round(v - off - ERA_HALFWIDTH, 2), round(v - off + ERA_HALFWIDTH, 2)) for k, v in g["eras"].items()}


def _chain(job):
    kind, e = job
    from . import market_fit as mf
    if kind == "market":
        r = era_ranges()
        mf.ERAS[:] = [(k, a, b, *r.get(f"{k}_{a}_{b}", (lo, hi))) for k, a, b, lo, hi in mf.ERAS]
    if kind != "main":
        obs_shift = [(a - 1995, b - 1995, shift()[f"{a}_{b}"]["mean"]) for a, b in SHIFT_WINDOWS]
        base = mf.make_logpost

        def with_claims(obs, fixed=None, asym=False):
            logpost, free, full = base(obs, fixed, asym)

            def f(Q):
                v = np.array(logpost(Q), dtype=float)
                ok = np.isfinite(v)
                if ok.any():
                    A = mf.paths(full(Q[ok]), Q[ok][:, -1] if asym else None)["A"]
                    v[ok] += sum(-0.5 * ((A[:, j] - A[:, i] - m) / SHIFT_SD) ** 2 for i, j, m in obs_shift)
                return v
            return f, free, full
        mf.make_logpost = with_claims
    post = mf.fit(mf.load_indicators(), asym=True, seed=1995 + 7919 * e, ensembles=1)
    return kind, post["P"], post["b_up"]


def refit(kinds=("main", "speed", "market"), ensembles: int = 4, processes: int = 8) -> dict:
    """The market history with the claims added. main: as calibrated (a check that this reproduces model/calibration.json);
    speed: plus the measured shift of work; market: plus claims-based growth of work per person since 2015."""
    from multiprocessing import get_context

    from . import market_fit as mf
    from .calibrate import inputs_hash
    with get_context("fork").Pool(processes, maxtasksperchild=1) as pool:
        res = pool.map(_chain, [(k, e) for k in kinds for e in range(ensembles)], chunksize=1)
    out = dict(inputs_hash=inputs_hash(), era_ranges=era_ranges(), shift_sd=SHIFT_SD, fits={})
    q = lambda v: [float(np.percentile(v, p)) for p in (10, 50, 90)]
    for k in kinds:
        ch = [(P, b) for kk, P, b in res if kk == k]
        P, b = np.concatenate([c[0] for c in ch]), np.concatenate([c[1] for c in ch])
        pa = mf.paths(P, b)
        lam, R = P[:, mf.IDX["lam"]], np.exp(pa["lnR"][:, -1])
        n = np.random.default_rng(1995).choice(len(P), ROWS, replace=False)
        tab = dict(lam=lam[n], b_down=P[n, mf.IDX["b"]], b_up=b[n], adj2026=pa["A"][n, -1], ratio2026=R[n], beta=np.exp(P[n, mf.IDX["log_beta"]]))
        order = np.argsort(tab["b_up"])
        out["fits"][k] = dict(
            rhat={"lam": mf.split_rhat(np.vstack([c[0][:, mf.IDX["lam"]] for c in ch])), "b_up": mf.split_rhat(np.vstack([c[1] for c in ch])),
                  "ratio2026": mf.split_rhat(np.vstack([np.exp(mf.paths(*c)["lnR"][:, -1]) for c in ch]))},
            lam=q(lam), b_up=q(b), ratio2026=q(R), adj2026=q(pa["A"][:, -1]),
            shift={f"{a}_{z}": q(pa["A"][:, z - 1995] - pa["A"][:, a - 1995]) for a, z in SHIFT_WINDOWS},
            **({} if k == "main" else {"table": {c: v[order].round(5).tolist() for c, v in tab.items()}}))
    FIT.write_text(json.dumps(out))
    return out


def fits() -> dict:
    return json.loads(FIT.read_text())


def summary() -> dict:
    """Everything the report and the site show."""
    f = fits()
    return dict(growth=growth(), modalities=by_modality(), shift=shift(), room=return_room(), paid_ai=paid_ai(), advantage=advantage(),
                era_ranges=f["era_ranges"], fits={k: {a: b for a, b in v.items() if a != "table"} for k, v in f["fits"].items()})


if __name__ == "__main__":
    r = refit()
    print("era ranges", r["era_ranges"])
    for k, v in r["fits"].items():
        print(k, {a: np.round(b, 3).tolist() for a, b in v.items() if a not in ("table", "rhat", "shift")}, {a: round(b, 3) for a, b in v["rhat"].items()})
        print("   shift", {a: np.round(b, 3).tolist() for a, b in v["shift"].items()})
