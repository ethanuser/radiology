"""Run the full radiology workforce forecast: simulation, analysis, figures, tables and web data.

    python run_model.py               # 40,000 simulated futures drawn (default); about half are kept
    python run_model.py --n 50000     # more simulations
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from model import analysis, backtest, calibrate, claims, export_web, history, labor, market_fit, plots, robustness
from model.params import CAL, PARAMS, evidence_counts

ROOT = Path(__file__).parent
from model.version import PREDICTIONS_RELEASE as RELEASE  # noqa: E402  (archive id; see model/version.py)


def _fmt_num(v: float) -> str:
    """Readable parameter values: years as integers, otherwise 3 significant digits."""
    return f"{v:.0f}" if abs(v) >= 1000 else f"{v:.3g}"


def params_markdown() -> str:
    lines = ["| Parameter | Distribution | P10 / P50 / P90 | Unit | Evidence | Sources |", "|---|---|---|---|---|---|"]
    for p in PARAMS:
        q = p.quantiles()
        lines.append(f"| `{p.name}`: {p.label} | {p.summary()} | {_fmt_num(q[0])} / {_fmt_num(q[1])} / {_fmt_num(q[2])} | {p.unit} | "
                     f"{p.evidence} | {', '.join(p.sources)} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40000)  # ~half survive the conditioning on events (v2.0)
    ap.add_argument("--seed", type=int, default=20261007)
    ap.add_argument("--tornado-n", type=int, default=16000)
    ap.add_argument("--reuse-market-fit", action="store_true",
                    help="Reuse cached outputs/market_fit.json and market_no_hires when inputs_hash and --n match")
    args = ap.parse_args()
    t0 = time.time()
    if calibrate.inputs_hash() != CAL["inputs_hash"]:
        raise SystemExit("data/ or the fitting code changed since model/calibration.json was written: run python -m model.calibrate")
    if claims.fits()["inputs_hash"] != CAL["inputs_hash"]:
        raise SystemExit("the market history changed since model/claims_fit.json was written: run python -m model.claims")

    s, o = analysis.run(args.n, args.seed)
    summary = analysis.summary_table(o)
    probs = analysis.yearly_probs(o)
    jev = analysis.jevons_table(o)
    regimes = analysis.regime_table(o)
    eta = analysis.eta2_table(s, o)
    eta_ntai = analysis.eta2_table(s, o, mask=o["regime"] != 3)
    tor = analysis.tornado(args.n, args.seed)  # same draws as the main run
    ev = analysis.evidence_attribution(args.tornado_n)
    val = analysis.validation(s, o)
    extra = analysis.extra_metrics(s, o)
    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    bt = backtest.run_backtest()
    hist = history.run()
    mkt_path = out / "market_fit.json"
    rb_path = out / "robustness.json"
    if args.reuse_market_fit and mkt_path.exists():
        mkt = json.loads(mkt_path.read_text())
    else:
        mkt = market_fit.run()
    cached_no_hires = None
    if args.reuse_market_fit and rb_path.exists():
        old_rb = json.loads(rb_path.read_text())
        if old_rb.get("n") == args.n and "market_no_hires" in old_rb.get("structures", {}):
            cached_no_hires = old_rb["structures"]["market_no_hires"]
    extra["labor"] = labor.summary(o)
    rb = robustness.run(s, o, args.n, args.seed, cached_no_hires=cached_no_hires)
    from model import bridge
    from model.simulate import simulate, subset
    br = bridge.run(args.n, args.seed)  # v1.9 -> v2.0, one change at a time
    summary_nt = analysis.summary_table(subset(o, o["regime"] != 3))  # results without the transformative branch
    summary.to_csv(out / "summary_by_year.csv", index=False, float_format="%.4f")
    summary_nt.to_csv(out / "summary_non_tai.csv", index=False, float_format="%.4f")
    (out / "bridge.json").write_text(json.dumps(br, indent=2, default=float))
    probs.to_csv(out / "probabilities_by_year.csv", index=False, float_format="%.4f")
    jev.to_csv(out / "jevons_by_year.csv", index=False, float_format="%.4f")
    regimes.to_csv(out / "regimes.csv", index=False, float_format="%.4f")
    eta.to_csv(out / "sensitivity_eta2.csv", index=False, float_format="%.4f")
    eta_ntai.to_csv(out / "sensitivity_eta2_excluding_transformative.csv", index=False, float_format="%.4f")
    tor.to_csv(out / "sensitivity_tornado.csv", index=False, float_format="%.4f")
    ev.to_csv(out / "evidence_attribution.csv", index=False, float_format="%.4f")
    (out / "validation.json").write_text(json.dumps(val, indent=2, default=float))
    (out / "extra_metrics.json").write_text(json.dumps(extra, indent=2, default=float))
    (out / "backtest.json").write_text(json.dumps(bt, indent=2, default=float))
    (out / "history.json").write_text(json.dumps(hist, indent=1, default=float))
    (out / "market_fit.json").write_text(json.dumps(mkt, indent=1, default=float))
    cl = claims.summary()  # inputs checked against Medicare claims (model/claims.py)
    (out / "claims.json").write_text(json.dumps(cl, indent=1, default=float))
    (out / "robustness.json").write_text(json.dumps(rb, indent=2, default=float))
    # prospective tracking: archive this release's checkable predictions once; never overwrite an archived file
    arch = out / "predictions" / f"{RELEASE}.json"
    arch.parent.mkdir(exist_ok=True)
    if not arch.exists():
        arch.write_text(json.dumps({"release": RELEASE, "predictions": extra["predictions"]}, indent=2, default=float))
    (out / "parameters.md").write_text(params_markdown())
    for k in ("D", "S", "R", "P", "auto"):
        q = np.percentile(o[k], [5, 10, 25, 50, 75, 90, 95], axis=0)
        pd.DataFrame(q.T, columns=["p5", "p10", "p25", "p50", "p75", "p90", "p95"]).assign(year=range(2026, 2067)) \
          .to_csv(out / f"quantiles_{k}.csv", index=False, float_format="%.4f")

    plots.make_all(s, o, probs, tor, eta, ev, ROOT / "figures", eta_ntai=eta_ntai)
    plots.fig_backtest(bt, ROOT / "figures")
    plots.fig_history(mkt, ROOT / "figures")
    plots.fig_pay(extra["labor"], o, ROOT / "figures")
    plots.fig_robustness(rb, ROOT / "figures")
    plots.fig_claims(cl, ROOT / "figures")
    fj = export_web.forecast_json(s, o, summary, probs, jev, regimes, tor, eta, ev, val)
    fj["eta2_excluding_transformative"] = [
        {k: (export_web._r(r[k]) if k not in ("param", "label", "short", "evidence") else r[k])
         for k in ("param", "label", "short", "evidence", "Demand 2045", "Supply/demand 2045")}
        for r in eta_ntai.sort_values("Demand 2045", ascending=False).head(15).to_dict("records")]
    fj["evidence_counts"] = evidence_counts()
    fj["extra"] = json.loads(json.dumps(extra, default=float))
    # show the archived predictions (the record that will be scored), not a fresh recomputation
    archived = json.loads(arch.read_text())
    fj["extra"]["predictions"] = archived["predictions"]
    fj["extra"]["predictions_release"] = archived["release"]
    fj["backtest"] = json.loads(json.dumps(bt, default=float))
    fj["history"] = json.loads(json.dumps(export_web.history_json(mkt, hist), default=float))
    fj["robust"] = json.loads(json.dumps(rb, default=lambda v: v.tolist() if hasattr(v, "tolist") else float(v)))
    fj["claims"] = json.loads(json.dumps(cl, default=float))
    ratios = {r: simulate(s, structure=r)["R"] if r != "base" else o["R"] for r in export_web.GRID_RETURNS}
    export_web.write(ROOT / "docs" / "data", fj, export_web.samples_json(s, o), export_web.grid_json(s, o, ratios))
    print(f"done in {time.time() - t0:.1f}s  ->  outputs/, figures/, docs/data/")
    with pd.option_context("display.width", 200, "display.max_columns", 50):
        print(summary.round(3).T)


if __name__ == "__main__":
    main()
