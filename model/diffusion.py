"""How fast do paid imaging and health-IT technologies spread once they are allowed and paid for?

Calibrates the autonomy adoption curve (model/simulate.py `uptake`: zero until a tier is ready, half of eventual uptake
`ahalf` years later, shape `awidth`) on four U.S. precedents in data/diffusion.csv, each timed from the moment the
technology was permitted and paid for, which is what "ready" means for an AI-first read:

* CAD for screening mammography, from Medicare payment (2001): software added to an existing read, paid extra.
* Hospital EHRs, from the HITECH subsidies (2009): software, subsidized, later penalized if absent.
* Breast tomosynthesis, from its Category I CPT code (2015): capital equipment, paid extra.
* Digital mammography, from its Medicare payment codes (2002): capital equipment replacing film.

Each share is fitted as  start + (ceiling - start) * uptake(t - permitted; half, width), by least squares weighted by the
stated measurement error. The reference class has two software and two capital-equipment cases; AI-first reading is
software, but unlike the four precedents it takes billable work away from the radiologists who would adopt it.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

DATA = Path(__file__).resolve().parents[1] / "data"


def uptake(tau, half, width):
    # same curve as model/simulate.py (duplicated so this module has no import-time dependency on the main model)
    width = np.minimum(width, half / np.log(2.0))
    a = np.maximum(np.exp(half / width) - 2.0, 0.0)
    q = np.exp(-np.maximum(tau, 0.0) / width)
    return (1.0 - q) / (1.0 + a * q)


def load(path: Path = DATA / "diffusion.csv") -> dict:
    out: dict[str, dict] = {}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            d = out.setdefault(r["technology"], dict(permitted=float(r["permitted"]), event=r["permit_event"], t=[], y=[],
                                                      sd=[], sources=set()))
            d["t"].append(float(r["time"]))
            d["y"].append(float(r["share"]))
            d["sd"].append(float(r["sd"]))
            d["sources"].update(r["source"].split(";"))
    for d in out.values():
        for k in ("t", "y", "sd"):
            d[k] = np.array(d[k])
        d["sources"] = sorted(d["sources"])
    return out


def fit_one(d: dict) -> dict:
    tau = d["t"] - d["permitted"]
    pre = tau < 0
    start0 = float(d["y"][pre].max()) if pre.any() else 0.0

    def curve(p, tt):
        half, width, ceil, start = p
        return start + (ceil - start) * uptake(tt, half, width)

    def resid(p):
        return (curve(p, tau) - d["y"]) / d["sd"]

    best = None
    for h0 in (2.0, 4.0, 7.0):
        for w0 in (1.0, 2.5):
            r = least_squares(resid, x0=[h0, w0, min(0.99, d["y"].max() + 0.05), start0],
                              bounds=([0.3, 0.3, d["y"].max() - 0.02, 0.0], [20.0, 8.0, 1.0, max(start0, 1e-6) + 0.05]))
            if best is None or r.cost < best.cost:
                best = r
    half, width, ceil, start = best.x
    return dict(half=float(half), width=float(min(width, half / np.log(2))), ceiling=float(ceil), start=float(start),
                rms_z=float(np.sqrt(np.mean(best.fun ** 2))), n=int(len(tau)), permitted=d["permitted"], event=d["event"],
                sources=d["sources"])


def run() -> dict:
    data = load()
    fits = {k: fit_one(v) for k, v in data.items()}
    lh = np.log([f["half"] for f in fits.values()])
    widths = [f["width"] for f in fits.values()]
    n = len(lh)
    # predictive spread for a new member of the class: between-technology sd, inflated for the small sample
    sigma = float(np.std(lh, ddof=1) * np.sqrt(1 + 1 / n))
    return dict(fits=fits, ahalf_median=float(np.exp(lh.mean())), ahalf_sigma=sigma,
                awidth_range=(float(min(widths)), float(max(widths))), n=n)
