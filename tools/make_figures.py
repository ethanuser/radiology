#!/usr/bin/env python3
"""Redraw every figure without re-running the sensitivity and robustness analyses.

    python tools/make_figures.py            # all figures -> figures/ (pdf, svg, png)
    python tools/make_figures.py fig01 fig05  # only figures whose file name starts with these

Re-runs the main simulation (same seed and size as run_model.py, about a second) and reads the tornado, η², evidence,
backtest, market-fit, labor and robustness results from outputs/, so the figures match the last full run of
run_model.py exactly. Use run_model.py after changing the model itself.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model import analysis, plots  # noqa: E402

OUT = ROOT / "outputs"
FIG = ROOT / "figures"


def main() -> None:
    only = sys.argv[1:]
    want = (lambda name: not only or any(name.startswith(p) for p in only))  # noqa: E731
    s, o = analysis.run(analysis.N_MAIN, 20261007)
    probs = pd.read_csv(OUT / "probabilities_by_year.csv")
    tor = pd.read_csv(OUT / "sensitivity_tornado.csv")
    eta = pd.read_csv(OUT / "sensitivity_eta2.csv")
    eta_nt = pd.read_csv(OUT / "sensitivity_eta2_excluding_transformative.csv")
    ev = pd.read_csv(OUT / "evidence_attribution.csv")
    load = lambda n: json.loads((OUT / n).read_text())  # noqa: E731
    jobs = [
        ("fig01", lambda: plots.fig_demand_supply(o, FIG)),
        ("fig02", lambda: plots.fig_ratio(o, FIG)),
        ("fig03", lambda: plots.fig_ai(o, FIG)),
        ("fig04", lambda: plots.fig_probs(probs, FIG)),
        ("fig05", lambda: plots.fig_jevons(o, FIG)),
        ("fig06", lambda: plots.fig_tornado(tor, FIG)),
        ("fig06b", lambda: plots.fig_tornado(tor, FIG, metric="pOver2045", title="P(meaningful oversupply) in 2045",
                                             fname="fig06b_tornado_oversupply")),
        ("fig07", lambda: plots.fig_eta2(eta, FIG)),
        ("fig07b", lambda: plots.fig_eta2(eta_nt, FIG, fname="fig07b_eta2_excluding_transformative")),
        ("fig08", lambda: plots.fig_composition(o, FIG)),
        ("fig09", lambda: plots.fig_baseline(o, FIG)),
        ("fig10", lambda: plots.fig_pipeline(o, FIG)),
        ("fig11", lambda: plots.fig_regimes(o, FIG)),
        ("fig12", lambda: plots.fig_evidence(ev, FIG)),
        ("fig13", lambda: plots.fig_backtest(load("backtest.json"), FIG)),
        ("fig14", lambda: plots.fig_robustness(load("robustness.json"), FIG)),
        ("fig18", lambda: plots.fig_claims(load("claims.json"), FIG)),
        ("fig15", lambda: plots.fig_history(load("market_fit.json"), FIG)),
        ("fig17", lambda: plots.fig_pay(load("extra_metrics.json")["labor"], o, FIG)),
    ]
    for name, job in jobs:
        if want(name) or (name == "fig15" and want("fig16")):
            job()
            print("drew", name)


if __name__ == "__main__":
    main()
