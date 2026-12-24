"""Turn the measured data in data/ into the forecast's calibrated inputs, written to model/calibration.json.

    python -m model.calibrate        # refit after changing anything in data/ or model/history.py's driver ranges

Three fits, each from one data file:
* Market history (data/market_indicators.csv, model/market_fit.py): a joint posterior sample of the adjustment speed, the
  shortage-side and surplus-side limits, today's supply / demand and today's adjustment state, and the pay response. The
  forecast draws whole rows of this table, so their correlations are kept.
* Adoption timing (data/diffusion.csv, model/diffusion.py): the half-time and shape of hospital uptake once a use is
  permitted and paid for.
* AI-progress regime weights (data/ai_forecasts.csv): the Longitudinal Expert AI Panel's latest wave.

calibration.json records a hash of its inputs; a test fails if the data change without a refit.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).with_name("calibration.json")
ROWS = 2000  # posterior rows kept for the forecast

# How the panel's three scenarios map onto the model's four regimes. Slow -> stall; rapid -> transformative; moderate is
# split between trend and fast in the ratio the model used before it was tied to the panel (55:18), a judgment, because the
# panel does not split it.
TREND_SHARE_OF_MODERATE = 55 / 73
REGIME_SOURCES = (("leap_wave6", "experts"), ("leap_wave6", "superforecasters"))


def inputs_hash() -> str:
    h = hashlib.sha256()
    for p in sorted((ROOT / "data").glob("*.csv")):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    from .history import DRIVERS
    h.update(repr(DRIVERS).encode())
    h.update((ROOT / "model" / "market_fit.py").read_bytes())
    h.update((ROOT / "model" / "diffusion.py").read_bytes())
    return h.hexdigest()[:16]


def regime_weights(path: Path = ROOT / "data" / "ai_forecasts.csv") -> dict:
    rows = list(csv.DictReader(open(path)))
    use = [r for r in rows if (r["source"], r["group"]) in REGIME_SOURCES]
    slow, mod, rapid = (np.mean([float(r[k]) for r in use]) for k in ("slow", "moderate", "rapid"))
    tot = slow + mod + rapid
    w = np.array([slow, mod * TREND_SHARE_OF_MODERATE, mod * (1 - TREND_SHARE_OF_MODERATE), rapid]) / tot
    return dict(weights=w.round(4).tolist(), sources=[f"{s}:{g}" for s, g in REGIME_SOURCES],
                panel={"slow": slow / tot, "moderate": mod / tot, "rapid": rapid / tot},
                trend_share_of_moderate=TREND_SHARE_OF_MODERATE)


def market_table(seed: int = 1995, exclude: tuple = (), ensembles: int = 4) -> dict:
    """Posterior table the forecast draws from. exclude: measurement series left out (robustness checks)."""
    from . import market_fit as mf
    obs = [o for o in mf.load_indicators() if o["series"] not in exclude]
    post = mf.fit(obs, asym=True, seed=seed, ensembles=ensembles)
    P = post["P"]
    pa = mf.paths(P, post["b_up"])
    rng = np.random.default_rng(seed)
    k = rng.choice(len(P), ROWS, replace=False)
    tab = dict(lam=P[k, mf.IDX["lam"]], b_down=P[k, mf.IDX["b"]], b_up=post["b_up"][k], adj2026=pa["A"][k, -1],
               ratio2026=np.exp(pa["lnR"][k, -1]), beta=np.exp(P[k, mf.IDX["log_beta"]]))
    order = np.argsort(tab["b_up"])  # rows sorted by the surplus-side limit, so a quantile of the draw means something
    tab = {c: v[order].round(5).tolist() for c, v in tab.items()}
    beta = np.exp(P[:, mf.IDX["log_beta"]])
    return dict(table=tab, rows=ROWS, acc=post["acc"], rhat=post["rhat"], mcse=post["mcse"],
                ensembles=post["ensembles"], steps=post["steps"], burn=post["burn"],
                beta=[float(np.percentile(beta, q)) for q in (10, 50, 90)],
                b_up_max=mf.B_UP_MAX)


def run(write: bool = True) -> dict:
    from . import diffusion
    dif = diffusion.run()
    cal = dict(inputs_hash=inputs_hash(), market=market_table(), regimes=regime_weights(),
               adoption=dict(ahalf_median=dif["ahalf_median"], ahalf_sigma=dif["ahalf_sigma"], awidth=dif["awidth_range"],
                             fits=dif["fits"]))
    if write:
        OUT.write_text(json.dumps(cal, indent=1))
    return cal


if __name__ == "__main__":
    c = run()
    print("wrote", OUT, "hash", c["inputs_hash"], "regimes", c["regimes"]["weights"],
          "ahalf", round(c["adoption"]["ahalf_median"], 2), "beta", [round(b, 2) for b in c["market"]["beta"]])
