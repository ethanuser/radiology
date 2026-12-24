"""The v1.9 -> v2.0 bridge: the headline metrics after each v2.0 change, applied one at a time in order.

Every step re-simulates the same draws (same size and seed as the main run) and conditions on events, so the differences
between consecutive rows are what each change does given the ones before it. The market posterior is the same in v1.9 and
v2.0 (model/calibration.json), so no step refits it. Changes that only add reporting (the two result layers, the fee
readout, new sensitivities) do not move these metrics and are not steps.
"""
from __future__ import annotations

from contextlib import contextmanager

import numpy as np

from .params import PARAM_INDEX
from .sampling import sample
from .simulate import YEARS, consistent_with_today, simulate, subset

OVERSUPPLY = 1.10
YRS = (2035, 2045, 2055)

V19_PRIORS = {  # the v1.9 values of the inputs v2.0 changes
    "tcap1": {"tcap1_T0": (dict(mu=2025, sd=1.0), None)},
    "tails": {"lval": (dict(sigma=0.4), None), "lfda": (dict(sigma=0.5), None), "lpay": (dict(sigma=0.6), None)},
    "loadings": {"lval": (None, {"z_reg": 0.3, "z_ai": -0.3}), "lfda": (None, {"z_reg": 0.7, "z_ai": -0.3}),
                 "lpay": (None, {"z_reg": 0.7, "z_ai": -0.3})},
}
STEPS = [  # (key, label, supply mode, v1.9 prior groups still in force)
    ("v1.9", "v1.9", "v1.9", ("tcap1", "tails", "loadings")),
    ("streams", "+ separate DR and IR/NM entrant streams (no 1.20 factor)", "streams", ("tcap1", "tails", "loadings")),
    ("age", "+ age structure and exit hazard fitted to supply history", "v2.0", ("tcap1", "tails", "loadings")),
    ("tcap1", "+ tier-1 capability dated 2022-2023 (was 2025)", "v2.0", ("tails", "loadings")),
    ("tails", "+ heavier-tailed validation, FDA and payment lags", "v2.0", ("loadings",)),
    ("loadings", "+ regulatory lags not tied to AI progress (= v2.0)", "v2.0", ()),
]


@contextmanager
def priors(groups):
    """Temporarily restore the v1.9 values of the given prior groups."""
    saved = {}
    try:
        for g in groups:
            for name, (args, load) in V19_PRIORS[g].items():
                p = PARAM_INDEX[name]
                saved.setdefault(name, (dict(p.args), dict(p.loadings)))
                if args:
                    p.args.update(args)
                if load is not None:
                    p.loadings.clear()
                    p.loadings.update(load)
        yield
    finally:
        for name, (args, load) in saved.items():
            p = PARAM_INDEX[name]
            p.args.clear()
            p.args.update(args)
            p.loadings.clear()
            p.loadings.update(load)


def metrics(o: dict, kept: float) -> dict:
    nt = o["regime"] != 3
    out = {"kept_share": float(kept), "tai_share": float((~nt).mean())}
    for y in YRS:
        i = int(y - YEARS[0])
        over = o["R"][:, i] > OVERSUPPLY
        out[str(y)] = {"p_over": float(over.mean()), "p_over_non_tai": float(over[nt].mean()),
                       "D_p50": float(np.median(o["D"][:, i])), "D_p50_non_tai": float(np.median(o["D"][nt, i])),
                       "S_p50": float(np.median(o["Sd"][:, i]))}
    return out


def run(n: int, seed: int = 20261007) -> list[dict]:
    rows = []
    for key, label, supply, v19 in STEPS:
        with priors(v19):
            s = sample(n, seed=seed)
        o = simulate(s, supply=supply)
        keep = consistent_with_today(o)
        rows.append({"key": key, "label": label, **metrics(subset(o, keep), keep.mean())})
    return rows
