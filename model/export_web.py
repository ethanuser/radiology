"""Export model results as compact JSON for the website (docs/data)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .analysis import OVERSUPPLY, SEVERE, yi
from .params import PARAMS, REGIME_NAMES, SHORT, TASK_LABELS, TASK_MEANS, TASKS
import json as _json
from pathlib import Path as _Path

from .references import REFERENCES, USES, format_ama, href
from .stages import STAGES
from .simulate import REPORT_YEARS, YEARS
from .version import VERSION

QSET = (5, 10, 25, 50, 75, 90, 95)


def _r(x, d=4):
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_r(v, d) for v in np.asarray(x).tolist()]
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return None
    return round(float(x), d)


def _quants(arr):
    return {f"p{q}": _r(np.nanpercentile(arr, q, axis=0)) for q in QSET}


def forecast_json(s, o, summary, probs, jev, regimes, tor, eta, ev, val) -> dict:
    out = {"version": VERSION, "release_date": "December 2026",
           "years": YEARS.tolist(), "report_years": list(REPORT_YEARS), "n_sims": int(len(o["D"])), "n_drawn": int(o.get("n_drawn", len(o["D"]))),
           "oversupply_threshold": OVERSUPPLY, "severe_threshold": SEVERE}
    out["series"] = {k: _quants(o[k]) for k in ("D", "S", "Sd", "R", "P", "auto", "B", "W")}
    out["series"]["time_saved"] = _quants(1 - 1 / o["P"])
    out["probs"] = {c: _r(probs[c].values) for c in probs.columns if c != "year"}
    out["summary"] = [{k: (_r(v) if not isinstance(v, (int, np.integer)) else int(v)) for k, v in row.items()}
                      for row in summary.to_dict("records")]
    out["jevons"] = {
        "labor_saved_mean": _r(o["L"].mean(0)), "induced_mean": _r(o["I"].mean(0)),
        "offset_p50": _r(np.nanmedian(o["offset"], 0)), "offset_p10": _r(np.nanpercentile(o["offset"], 10, 0)),
        "offset_p90": _r(np.nanpercentile(o["offset"], 90, 0)), "p_jevons": _r(o["jevons"].mean(0)),
        "channels": {k: _r(v.mean(0)) for k, v in o["channels"].items()},
        "table": [{k: _r(v) for k, v in row.items()} for row in jev.to_dict("records")],
    }
    out["composition"] = {k: _r(v.mean(0)) for k, v in o["composition"].items()}
    out["composition_labels"] = {**TASK_LABELS, "newtasks": "New radiologist tasks"}
    out["regimes"] = {
        "names": list(REGIME_NAMES),
        "weights": [_r((o["regime"] == r).mean()) for r in range(4)],
        "D_p50": [_r(np.median(o["D"][o["regime"] == r], 0)) for r in range(4)],
        "R_p50": [_r(np.median(o["R"][o["regime"] == r], 0)) for r in range(4)],
        "P_p50": [_r(np.median(o["P"][o["regime"] == r], 0)) for r in range(4)],
        "auto_p50": [_r(np.median(o["auto"][o["regime"] == r], 0)) for r in range(4)],
        "table": [{k: (_r(v) if not isinstance(v, str) else v) for k, v in row.items()} for row in regimes.to_dict("records")],
    }
    out["tornado"] = [{k: (_r(v) if isinstance(v, (float, np.floating)) else (bool(v) if isinstance(v, (bool, np.bool_)) else v))
                       for k, v in row.items()} for row in tor.to_dict("records")]
    cols = ["param", "label", "short", "evidence", "Demand 2035", "Demand 2045", "Demand 2055", "Supply/demand 2035",
            "Supply/demand 2045", "Supply/demand 2055", "rho::Demand 2045"]
    out["eta2"] = [{k: (_r(row[k]) if k not in ("param", "label", "short", "evidence") else row[k]) for k in cols}
                   for row in eta.head(25).to_dict("records")]
    out["evidence_attribution"] = [{k: (_r(v) if not isinstance(v, str) else v) for k, v in row.items()}
                                   for row in ev.to_dict("records")]
    out["validation"] = {k: (_r(v) if isinstance(v, (float, np.floating)) else (_r(v) if isinstance(v, list) else v))
                         for k, v in val.items()}
    st = o["stages"]
    out["pipeline"] = {
        "stages": ["Technically capable", "Clinically validated", "FDA authorized", "Paid & liability-accepted",
                   "50% of eventual adoption"],
        "tiers": ["Normal radiographs & negative screens", "Other radiographs & screening", "Most CT, MRI, US & NM",
                  "Hardest remaining work"],
        "p10": _r(np.percentile(st, 10, axis=0), 1), "p50": _r(np.percentile(st, 50, axis=0), 1),
        "p90": _r(np.percentile(st, 90, axis=0), 1),
    }
    out["market"] = {k: {f"q{q}": _r(float(np.percentile(np.asarray(s[k]), q)), 3) for q in (10, 50, 90)}
                     for k in ("adj_speed", "adj_max", "adj_max_up", "adj0", "ratio0")}
    out["params"] = []
    for p in PARAMS:
        q10, q50, q90 = p.quantiles()
        out["params"].append({"name": p.name, "short": SHORT.get(p.name, p.name), "group": p.group, "label": p.label, "dist": p.summary(), "unit": p.unit,
                              "evidence": p.evidence, "sources": p.sources, "note": p.note,
                              "loadings": p.loadings, "q10": _r(q10, 3), "q50": _r(q50, 3), "q90": _r(q90, 3)})
    out["task_means"] = dict(zip(TASKS, _r(TASK_MEANS)))
    passages = _json.loads((_Path(__file__).parent / "passages.json").read_text())
    out["references"] = {k: {"html": format_ama(k, "html"), "href": href(k), "use": USES.get(k, ""),
                             "passage": passages.get(k)} for k in REFERENCES}
    out["stages"] = [{"key": k, "label": lab, "start": st} for k, lab, st in STAGES]
    return out


def samples_json(s, o, n_keep: int = 1500, seed: int = 3) -> dict:
    """Subsample of joint draws for the in-browser conditional explorer (values x1000 as ints)."""
    rng = np.random.default_rng(seed)
    idx = np.sort(rng.choice(len(o["D"]), size=n_keep, replace=False))
    enc = lambda a: np.rint(np.asarray(a)[idx] * 1000).astype(int).tolist()  # noqa: E731
    reg_lag = (s["lval"] * 1.2 + s["lfda"] * 1.0 + s["lpay"] * 1.0)  # tier-2 total regulatory lag (years)
    inputs = {
        "regime": o["regime"][idx].astype(int).tolist(),
        "M": enc(s["ai_u"]),
        "reg_lag": enc(reg_lag),
        "util_g0": enc(s["util_g0"]),
        "util_ginf": enc(s["util_ginf"]),
        "new_max": enc(s["new_max"]),
        "thru_H": enc(s["thru_H"]),
        "resid_gamma": enc(s["resid_gamma"]),
        "slot_g": enc(s["slot_g"]),
        "ratio0": enc(s["ratio0"]),
        "ready2": enc(o["ready"][:, 1]),
        "ready3": enc(o["ready"][:, 2]),
    }
    outputs = {k: [enc(o[k][:, j]) for j in range(len(YEARS))] for k in ("D", "Sd", "R", "P", "auto")}
    return {"years": YEARS.tolist(), "n": n_keep, "inputs": inputs, "outputs": outputs}


GRID_RETURNS = ("base", "surplus_cap10", "shortage_only")  # does surplus work come back? as fitted / up to 10% / none


def grid_json(s, o, ratios: dict) -> dict:
    """Chances by year for every setting of the site's "your read" panel, counted over all simulated futures.

    ratios: supply / demand under each surplus rule in GRID_RETURNS, for the same futures as `o`. Cells are indexed
    [AI regime (all, slow, trend, fast, transformative)][imaging growth (all, low, middle, high third)][surplus rule]."""
    reg, u = o["regime"], np.asarray(s["util_g0"])
    lo, hi = np.quantile(u, [1 / 3, 2 / 3])
    ai = [np.ones(len(reg), bool)] + [reg == k for k in range(4)]
    img = [np.ones(len(u), bool), u <= lo, (u > lo) & (u <= hi), u > hi]
    pm = lambda a: np.rint(1000 * a).astype(int).tolist()  # noqa: E731  (per thousand)
    cells = []
    for a in ai:
        row = []
        for g in img:
            k = a & g
            row.append([dict(n=int(k.sum()), over=pm((ratios[r][k] > 1.10).mean(axis=0)), short=pm((ratios[r][k] < 0.90).mean(axis=0)),
                             mid=pm(np.median(ratios[r][k], axis=0)), lo=pm(np.percentile(ratios[r][k], 10, axis=0)),
                             hi=pm(np.percentile(ratios[r][k], 90, axis=0))) for r in GRID_RETURNS])
        cells.append(row)
    # mean demand, step by step: growth without new AI, time AI saves, work AI creates, work moving with the market
    steps = {}
    for scope, k in (("all", ai[0]), ("no_tai", reg != 3)):
        m = lambda a: float(np.mean(a[k, i]))  # noqa: E731, B023
        steps[scope] = {}
        for y in (2035, 2045, 2055):
            i = y - int(YEARS[0])
            steps[scope][str(y)] = {"baseline": _r(m(o["B"]) - 1), "saved": _r(-m(o["L"])), "created": _r(m(o["I"])),
                                    "market": _r(m(o["D"]) - m(o["D_struct"])), "demand": _r(m(o["D"])), "supply": _r(m(o["Sd"]))}
    return {"steps": steps, "years": YEARS.tolist(), "returns": list(GRID_RETURNS), "imaging_cuts": [round(float(lo), 2), round(float(hi), 2)], "cells": cells}


def write(out_dir: Path, forecast: dict, samples: dict, grid: dict | None = None):
    out_dir.mkdir(parents=True, exist_ok=True)
    if grid is not None:
        (out_dir / "grid.json").write_text(json.dumps(grid, separators=(",", ":")))
    (out_dir / "forecast.json").write_text(json.dumps(forecast, separators=(",", ":"), ensure_ascii=False))
    (out_dir / "samples.json").write_text(json.dumps(samples, separators=(",", ":")))


def history_json(m: dict, h: dict) -> dict:
    """The parts of the market history fit the website shows."""
    mn, n0 = m["main"], m["noadj"]
    keep = ("lam", "b", "b_up", "f", "beta", "ratio2026", "adj2026", "work_2022_2026", "share_limit_binds", "b_up_bins")
    return {
        "years": mn["years"], "bands": mn["bands"], "bands_noadj": n0["bands"], "points": mn["points"],
        "series": m["series"], "fit": {k: mn[k] for k in keep if k in mn}, "b_up_max": m["b_up_max"],
        "backtest": m["backtest"], "supply": h["supply"],
    }


def main():
    """Rewrite docs/data/grid.json alone (same futures as run_model.py; seconds, not minutes)."""
    from . import analysis
    from .simulate import simulate
    s, o = analysis.run()
    ratios = {r: simulate(s, structure=r)["R"] if r != "base" else o["R"] for r in GRID_RETURNS}
    path = _Path(__file__).resolve().parents[1] / "docs" / "data" / "grid.json"
    path.write_text(json.dumps(grid_json(s, o, ratios), separators=(",", ":")))
    print("wrote", path)


if __name__ == "__main__":
    main()
