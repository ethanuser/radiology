"""Monte Carlo sampling through a structured Gaussian copula (see params.py for the factor model)."""
from __future__ import annotations

import numpy as np
from scipy import stats

from .params import FACTORS, MARKET, PARAMS, TASK_CONC, TASK_MEANS, TASKS


def sample(n: int, seed: int = 20261007, overrides: dict | None = None) -> dict:
    """Draw `n` joint parameter sets.

    overrides: {param_name: quantile in (0,1)} pins a parameter at a quantile of its marginal
               (used for sensitivity analysis). Pinned parameters lose their factor correlation.
    Returns a dict of 1-D arrays, including the latent factors and Dirichlet task shares.
    """
    overrides = overrides or {}
    rng = np.random.default_rng(seed)
    z = {f: rng.standard_normal(n) for f in FACTORS}
    out: dict[str, np.ndarray] = {f: z[f] for f in FACTORS}

    for p in PARAMS:
        eps = rng.standard_normal(n)  # always drawn so common random numbers survive overrides
        if p.name in overrides:
            u = np.full(n, overrides[p.name])
        else:
            load = sum(p.loadings.get(f, 0.0) ** 2 for f in FACTORS)
            x = sum(p.loadings.get(f, 0.0) * z[f] for f in FACTORS) + np.sqrt(max(0.0, 1 - load)) * eps
            u = stats.norm.cdf(x)
        out[p.name] = p.ppf(u)
        if p.name == "ai_u":
            out["ai_u_raw"] = u  # keep quantile to classify regime

    # market history: one row of the fitted posterior per future (rows sorted by the surplus-side limit). When the
    # sensitivity analysis pins market_u at a percentile, a single row would also pin that row's speed, shortage-side
    # limit and 2026 state; instead draw rows from a band of +-5 percentiles around it, so the other quantities keep
    # their distribution given the surplus-side limit.
    if "market_u" in overrides:
        q = float(overrides["market_u"])
        lo, hi = max(q - 0.05, 0.0), min(q + 0.05, 1.0)
        band = np.random.default_rng(seed + 991).random(n)  # own stream: the main draws stay common random numbers
        out["market_u"] = lo + (hi - lo) * band
    out.update(market_rows(out["market_u"]))
    if "ratio0" in overrides:  # sensitivity on today's balance alone: its marginal quantile, decoupled from the row
        out["ratio0"] = np.full(n, np.quantile(MARKET["ratio2026"], overrides["ratio0"]))
        out["adj0"] = np.clip(out["adj0"], -out["adj_max"], out["adj_max_up"])

    g = rng.gamma(TASK_MEANS * TASK_CONC, 1.0, size=(n, len(TASKS)))
    if "task_shares" in overrides:
        g = np.tile(TASK_MEANS, (n, 1))
    g /= g.sum(axis=1, keepdims=True)
    for i, t in enumerate(TASKS):
        out[f"s_{t}"] = g[:, i]
    return out


def market_rows(market_u, table: dict | None = None) -> dict:
    """The fitted market-history quantities for each future: row floor(u * rows) of the posterior table."""
    table = MARKET if table is None else table
    m = len(table["lam"])
    rows = np.minimum((np.asarray(market_u) * m).astype(int), m - 1)
    return {key: np.asarray(table[col])[rows] for col, key in (("lam", "adj_speed"), ("b_down", "adj_max"),
                                                                ("b_up", "adj_max_up"), ("adj2026", "adj0"),
                                                                ("ratio2026", "ratio0"))}
