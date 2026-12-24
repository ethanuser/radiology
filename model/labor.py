"""How a shortage or surplus would be felt: pay relative to other physicians, and the job market for new graduates.

This is a readout of supply ÷ demand (R), not a labour-market model: pay does not feed back into supply or demand.

Pay. In radiology's history, pay relative to other physicians rose while radiologists were scarce and fell while they were
plentiful, roughly in proportion to the size of the imbalance:
    d ln(relative pay)/dt = -beta * ln R(t-1) - alpha * [ln(relative pay)(t-1) - ln p*].
beta is drawn from a lognormal matching the 10th, 50th and 90th percentiles of the market fit (model/market_fit.py), where
six single-year pay differences (2006, 2010, 2014, 2022, 2024, 2025) are among the measured indicators, so it is estimated
jointly with the imbalance rather than fitted afterwards. Those years had imbalances of only about ±5%, so the yearly response
is clipped there (a sensitivity with ±10% is reported); the 40-year horizon and the AI setting remain extrapolations. alpha,
a slow drift toward a normal relative level p* as fees, hours and entry respond, is a judgment (half-life 3.5-14 years);
without it a long surplus would cut pay without limit. p* is the pre-shortage relative level, between about 15% below
today's (before the 2022-2025 premium of about +4%/yr) and today's.

Job market for new graduates. Compared with 2012-13, the last surplus, which the market fit puts at supply ÷
demand ≈1.05 (hiring flat at roughly the number of graduates; many took extra fellowships). "Meaningful oversupply"
(R > 1.10) is about twice that surplus.

Fees (v2.0.1; revenue cap corrected in v2.0.2). Who keeps AI's time savings is a policy question: Medicare's fee schedule revalues work RVUs when the time a
service takes falls, and commercial fees often follow. With P(t) the work a radiologist completes per hour relative to 2026,
a pass-through share pi of the time savings recaptured through fee cuts sets the fee per unit of work to
    fee = 1 - pi (1 - 1/P),
so pi = 0 keeps fees fixed and pi = 1 cuts them in proportion to the time saved. Three explicit cases (0, 50%, 100%), no new
uncertain inputs, no feedback into supply or demand, and no use of the relative-pay readout above (which already responds to
supply / demand, so combining them would count the market twice):
    studies per day for constant income   = 1 / fee                (= 1 when pi = 0)
    hours per day for those studies       = 1 / (fee x P)          (= 1 when pi = 1)
    revenue per radiologist at 2026 hours = fee x P x min(1, R(2026) / R(t))   (v2.0.2),
since at 2026 hours a radiologist can complete P units of 2026 work, and the work available per radiologist relative to
2026 is P x R(2026) / R(t) (D is FTE demand, already divided by P). A surplus caps billed work at what exists; a balanced
market with fixed fees earns P, and with full pass-through earns 1. Work per study is held at its 2026 level and other
physicians' fees are unchanged; these are identities, not forecasts.
"""
from __future__ import annotations

import numpy as np

from .simulate import YEARS

from .params import CAL

BETA = tuple(CAL["market"]["beta"])  # pay response: p10, p50, p90 of the joint market fit (model/market_fit.py)
BETA_SIGMA = float(np.log(BETA[2] / BETA[0]) / (2 * 1.2816))  # lognormal with that median and 80% range
ALPHA = (0.05, 0.20)  # judgment
CLIP = 0.05           # largest |ln R| fed to the pay response: about the largest era-average imbalance in the fit
P_STAR = (0.85, 1.0)  # judgment: normal relative pay, as a ratio to 2026
R_2012 = 1.05         # history reconstruction, 2012-13 episode, median (checked in tests)


def draw_beta(rng, n: int) -> np.ndarray:
    """Pay response per unit of imbalance: a lognormal whose 10th, 50th and 90th percentiles are those of the history fit.
    (Through v1.6 this was drawn uniformly between the fit's 10th and 90th percentiles, which cut off both tails and made the
    stated 80% range narrower than the fitted one.)"""
    return BETA[1] * np.exp(BETA_SIGMA * rng.standard_normal(n))


def pay_index(R: np.ndarray, seed: int = 41) -> np.ndarray:
    """Radiologist pay relative to other physicians, 2026 = 1, for each future."""
    rng = np.random.default_rng(seed)
    n = R.shape[0]
    beta = draw_beta(rng, n)
    alpha = rng.uniform(*ALPHA, n)
    lnstar = np.log(rng.uniform(*P_STAR, n))
    lnp = np.zeros_like(R)
    for j in range(1, R.shape[1]):
        x = np.clip(np.log(R[:, j - 1]), -CLIP, CLIP)  # do not extrapolate the history fit to much larger imbalances
        lnp[:, j] = lnp[:, j - 1] - beta * x - alpha * (lnp[:, j - 1] - lnstar)
    return np.exp(lnp)


def summary(o: dict, years=(2030, 2035, 2045, 2055, 2066)) -> dict:
    global CLIP
    R = o["R"]
    pay = pay_index(R)
    saved, CLIP = CLIP, 0.10  # sensitivity: let larger imbalances move pay further
    pay10 = pay_index(R)
    CLIP = saved
    yi = lambda y: int(y - YEARS[0])  # noqa: E731
    q = np.percentile(pay, [10, 25, 50, 75, 90], axis=0)
    out = {
        "pay_q": {f"p{p}": q[k].tolist() for k, p in enumerate((10, 25, 50, 75, 90))},
        "r_2012": R_2012, "beta": (BETA[0], BETA[2]), "beta_p50": BETA[1], "alpha": ALPHA, "p_star": P_STAR, "clip": CLIP,
        "by_year": {},
    }
    out["fees"] = fee_readout(o)
    out["fees_non_tai"] = fee_readout(o, mask=o["regime"] != 3)
    for y in years:
        i = yi(y)
        out["by_year"][str(y)] = {
            "pay_p10": float(q[0, i]), "pay_p50": float(q[2, i]), "pay_p90": float(q[4, i]),
            "p_pay_down10": float((pay[:, i] <= 0.9).mean()), "p_pay_up10": float((pay[:, i] >= 1.1).mean()),
            "p_weak_hiring": float((R[:, i] >= R_2012).mean()),
            "pay_p10_clip10": float(np.percentile(pay10[:, i], 10)), "pay_p90_clip10": float(np.percentile(pay10[:, i], 90)),
        }
    return out


PASS_THROUGH = (0.0, 0.5, 1.0)


def revenue_at_2026_hours(fee, P, R_2026, R):
    """Revenue per radiologist at 2026 hours, relative to 2026: fee x work billed, with work billed = P x min(1, R_2026 / R)."""
    return fee * P * np.minimum(1, R_2026 / R)


def fee_readout(o: dict, years=(2035, 2045), mask=None) -> dict:
    """The fee-revaluation identities above for each pass-through case; medians and 80% ranges across futures.
    mask: a subset of futures (e.g. outside the transformative branch)."""
    P, R = o["P"], o["R"]
    if mask is not None:
        P, R = P[mask], R[mask]
    out = {}
    for pi in PASS_THROUGH:
        fee = 1 - pi * (1 - 1 / P)
        series = dict(fee=fee, volume=1 / fee, hours=1 / (fee * P), revenue=revenue_at_2026_hours(fee, P, R[:, :1], R))
        out[f"{pi:.1f}"] = {str(y): {k: {f"p{q}": float(np.percentile(a[:, int(y - YEARS[0])], q)) for q in (10, 50, 90)}
                                     for k, a in series.items()} for y in years}
    return out
