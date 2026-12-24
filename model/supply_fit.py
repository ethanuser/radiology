"""Radiologist supply: entrant streams, the starting age structure and the exit hazard (v2.0).

Through v1.9 the supply model put a flat entry history before 1995 under the 2023 stock, used a fixed exit hazard, and
scaled filled diagnostic-radiology (DR) positions by a fitted factor (1.20 entrants per position) so that flat positions
reproduced Christensen et al's +25.7% by 2055. That projection pools DR, interventional radiology (IR) and nuclear
medicine (NM). The factor was close to the pooled-to-DR ratio of filled positions (1,378 / 1,150 = 1.198 in 2024), so
v1.9 behaved like a pooled workforce whose IR and NM positions moved in lockstep with DR, and every change in DR matches
was amplified by 1.2. The flat history also made the model's own cohort machinery imply no headcount growth in
1995-2011, when measured growth was +39%.

v2.0:
* Two entrant streams in pooled units (the workforce Christensen et al and the market data describe): filled DR positions,
  which respond to the market, one-for-one; and integrated IR + NM positions, taken from the data and held at their 2024
  level (228 = 1,378 - 1,150), which do not respond to the DR market.
* The 2023 age structure and the exit hazard are fitted jointly to measured headcount growth (1995-2011, 2010-2022),
  measured exit rates (2014, 2019, 2022), Christensen et al's career length (34.2-35.7 years) and their flat-positions
  projection (+25.7% by 2055, which embeds their measured age distribution), with radiology's entry before 1995 allowed
  to ramp up (the specialty grew rapidly from the 1960s). No factor scales the entrants.

This module has no dependency on the rest of the model, so the fit runs at import (well under a second).
"""
from __future__ import annotations

from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

SUPPLY_START = 2023
STOCK_2023 = 37_482  # Medicare-enrolled radiologists (DR, IR, NM), Christensen et al (supply)
CAREER_MAX = 55      # years-of-practice bins
H_RET = 0.30         # plateau of the late-career exit hazard
CHRISTENSEN_FLAT_2055 = 1.257  # +25.7% 2023->2055 if residency positions stop growing after 2024
POOLED_FILLED_2024 = 1_378     # filled DR + IR + NM positions in 2024 (Christensen et al)
TRAINING_LAG = 6               # match year -> independent practice (PGY1 + 4 DR + ~1 fellowship)

# Approximate filled DR positions by match year (NRMP; 2022-2026 anchored on reported totals). 2026 is set in simulate.py.
FILLED_DR_HIST = {2017: 1060, 2018: 1075, 2019: 1090, 2020: 1105, 2021: 1115, 2022: 1120, 2023: 1135, 2024: 1150,
                  2025: 1190}
IRNM_2024 = POOLED_FILLED_2024 - FILLED_DR_HIST[2024]  # 228


def irnm_filled(match_year: int) -> float:
    """Filled integrated-IR + NM positions. Integrated IR residencies began matching in 2016 (the first graduates entered
    practice around 2022); approximate linear ramp from NM alone (about 20) in 2015 to the 2024 level, flat afterwards."""
    if match_year >= 2024:
        return float(IRNM_2024)
    if match_year <= 2015:
        return 20.0
    return 20.0 + (match_year - 2015) * (IRNM_2024 - 20.0) / 9


def _post1995_entrants(year: int) -> float:
    """Shape of entry into practice from 1995 (1990s residency cuts, 2000s expansion); the level is set by the 2023 stock."""
    if year <= 1995:
        return 950.0
    if year <= 2000:
        return 950.0 + (year - 1995) * 10
    if year <= 2003:
        return 830.0
    if year <= 2012:
        return 830.0 + (year - 2003) * (1150 - 830) / 9
    return 1150.0 + (year - 2012) * 5


def hazard(y50: float, h0: float, hs: float) -> np.ndarray:
    y = np.arange(CAREER_MAX)
    h = np.clip(h0 + H_RET / (1 + np.exp(-(y - y50) / hs)), 0, 1)
    h[-1] = 1.0
    return h


def entrants_history(year, base: float, mid: float):
    """Entry into practice before the forecast: before 1995 a logistic ramp up to the 1995 level (base = its floor as a
    share of 1995 entry, mid = midpoint year); from 1995 the published shape above. base = 1 gives v1.9's flat history."""
    year = np.asarray(year, dtype=float)
    f = lambda y: base + (1 - base) / (1 + np.exp(-(y - mid) / 4.0))  # noqa: E731
    pre = _post1995_entrants(1995) * f(year) / f(1995.0)
    post = np.vectorize(_post1995_entrants)(np.maximum(year, 1995))
    return np.where(year < 1995, pre, post)


def cohorts(year: int, h: np.ndarray, base: float, mid: float) -> np.ndarray:
    """Practicing radiologists by years in practice at the end of `year` (unscaled)."""
    surv = np.cumprod(np.r_[1.0, 1 - h[:-1]])
    return entrants_history(year - np.arange(CAREER_MAX), base, mid) * surv


def flat_projection(coh2023: np.ndarray, h: np.ndarray, end: int = 2055) -> float:
    """Stock in `end` relative to 2023 with positions flat from 2024 (Christensen et al's scenario), pooled entrants."""
    c = coh2023 * STOCK_2023 / coh2023.sum()
    for year in range(SUPPLY_START + 1, end + 1):
        m = year - TRAINING_LAG
        ent = (FILLED_DR_HIST.get(m, FILLED_DR_HIST[2024]) if m < 2024 else FILLED_DR_HIST[2024]) + irnm_filled(m)
        c = np.r_[ent, (c - c * h)[:-1]]
    return float(c.sum() / STOCK_2023)


# measured targets: (value, standard error used in the fit)
HEADCOUNT = [dict(years=(1995, 2011), growth=0.392, se=0.05, source="rosenkrantz_2016"),
             dict(years=(2010, 2022), growth=0.12, se=0.05, source="malhotra_2026")]
EXIT_RATES = [dict(year=2014, rate=0.011), dict(year=2019, rate=0.020), dict(year=2022, rate=0.025)]  # rula_2026
EXIT_SE = 0.004
CAREER = (34.2, 35.7)  # Christensen et al, female and male


def evaluate(y50, h0, hs, base, mid) -> dict:
    h = hazard(y50, h0, hs)
    surv = np.cumprod(np.r_[1.0, 1 - h[:-1]])
    out = dict(params=dict(y50=y50, h0=h0, hs=hs, base=base, mid=mid))
    out["career"] = float((surv * h * (np.arange(CAREER_MAX) + 0.5)).sum())
    out["headcount"] = [float(cohorts(b, h, base, mid).sum() / cohorts(a, h, base, mid).sum() - 1)
                        for a, b in (t["years"] for t in HEADCOUNT)]
    out["exits"] = [float((cohorts(e["year"], h, base, mid) * h).sum() / cohorts(e["year"], h, base, mid).sum())
                    for e in EXIT_RATES]
    out["flat_2055"] = flat_projection(cohorts(SUPPLY_START, h, base, mid), h)
    loss = sum(((g - t["growth"]) / t["se"]) ** 2 for g, t in zip(out["headcount"], HEADCOUNT))
    loss += sum(((x - e["rate"]) / EXIT_SE) ** 2 for x, e in zip(out["exits"], EXIT_RATES))
    loss += ((out["flat_2055"] - CHRISTENSEN_FLAT_2055) / 0.02) ** 2
    mean_c = sum(CAREER) / 2
    loss += (max(0.0, abs(out["career"] - mean_c) - (CAREER[1] - CAREER[0]) / 2) / 0.5) ** 2
    out["loss"] = float(loss)
    return out


CACHE = Path(__file__).with_name("supply_fit.json")


@lru_cache(maxsize=1)
def fit() -> dict:
    """The best fit, from model/supply_fit.json if it was written by this exact version of this file, else refitted
    (a few seconds) and cached."""
    src = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]
    if CACHE.exists():
        c = json.loads(CACHE.read_text())
        if c.get("source_hash") == src:
            return c["fit"]
    best = _grid_fit()
    CACHE.write_text(json.dumps({"source_hash": src, "fit": best}, indent=1))
    return best


def _grid_fit() -> dict:
    """Grid search over the pre-1995 ramp and the hazard; returns the best fit and its achieved targets."""
    best = None
    for base, mid, y50, h0, hs in itertools.product((0.2, 0.3, 0.4, 0.5, 0.7, 1.0), range(1966, 1994, 3),
                                                    np.arange(31.0, 39.5, 0.5), (0.0005, 0.001, 0.002, 0.004, 0.006),
                                                    (2.0, 3.0, 4.0)):
        r = evaluate(float(y50), h0, hs, base, mid)
        if best is None or r["loss"] < best["loss"]:
            best = r
    return best


def v19_supply() -> dict:
    """The v1.9 machinery, for the v1.9 -> v2.0 bridge: flat history before 1995, fixed hazard, kappa-scaled DR entrants."""
    h = hazard(36.0, 0.004, 3.0)
    coh = cohorts(SUPPLY_START, h, 1.0, 1980)
    c0 = coh * STOCK_2023 / coh.sum()

    def proj(e_flat):
        c = c0.copy()
        for _ in range(SUPPLY_START + 1, 2056):
            c = np.r_[e_flat, (c - c * h)[:-1]]
        return c.sum() / STOCK_2023

    lo, hi = 500.0, 3000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if proj(mid) < CHRISTENSEN_FLAT_2055 else (lo, mid)
    return dict(hazard=h, cohort=c0, kappa=lo / FILLED_DR_HIST[2024])
