"""Read-only audit of v1.6; writes only audit results beside this script.

Run from the repository root: .venv/bin/python audit/2026-11-01/checks.py
Experimental variants are compiled in memory; production modules are not edited.
"""
from pathlib import Path
import json
import sys
import types

import numpy as np
import pandas as pd
import scipy
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model import analysis, labor
from model.sampling import sample
from model.simulate import YEARS, consistent_with_today, subset


def variant(name, edits=()):
    source = (ROOT / "model/simulate.py").read_text()
    source = source.replace('    out["auto"] = auto',
                            '    out["auto_parts_audit"] = np.stack(auto_parts, axis=1)\n    out["auto"] = auto')
    for before, after in edits:
        assert source.count(before) == 1, before
        source = source.replace(before, after)
    mod = types.ModuleType(f"model._audit_{name}")
    mod.__package__ = "model"
    exec(compile(source, f"<audit-{name}>", "exec"), mod.__dict__)
    return mod


def metrics(o):
    return {str(y): {
        "demand_median": float(np.median(o["D"][:, y - 2026])),
        "oversupply_probability": float((o["R"][:, y - 2026] > 1.1).mean()),
        "auto_median": float(np.median(o["auto"][:, y - 2026])),
    } for y in (2026, 2030, 2035, 2045, 2055, 2066)}


def main():
    draws = sample(20000, seed=20261007)
    base_mod = variant("base")
    raw = base_mod.simulate(draws)
    keep = consistent_with_today(raw)
    s, o = subset(draws, keep), subset(raw, keep)
    result = {"seed": 20261007, "draws": 20000, "retained": int(keep.sum()), "base": metrics(o),
              "environment": {"numpy": np.__version__, "scipy": scipy.__version__,
                              "pandas": pd.__version__, "pytest": pytest.__version__}}
    fresh = analysis.summary_table(o)
    saved = pd.read_csv(ROOT / "outputs/summary_by_year.csv")
    result["headline_csv_max_absolute_difference"] = float(np.max(np.abs(fresh.to_numpy() - saved[fresh.columns].to_numpy())))
    print("Reproduced baseline and stored headline table", flush=True)

    parts = o["auto_parts_audit"]
    pre_fda = YEARS[None, None, :] < o["stages"][:, :, 2, None]
    pre_ready = YEARS[None, None, :] < o["ready"][:, :, None]
    result["premature_adoption"] = {}
    for y in (2026, 2030, 2035, 2045):
        i = y - 2026
        total, badf, badr = o["auto"][:, i], (parts * pre_fda).sum(1)[:, i], (parts * pre_ready).sum(1)[:, i]
        result["premature_adoption"][str(y)] = {
            "median_total_share": float(np.median(total)),
            "median_share_before_own_fda": float(np.median(badf)),
            "median_share_before_own_readiness": float(np.median(badr)),
            "fraction_of_all_ai_first_work_before_own_fda": float(badf.sum() / total.sum()),
            "fraction_of_all_ai_first_work_before_own_readiness": float(badr.sum() / total.sum()),
            "p_total_share_above_one_percent": float((total > .01).mean()),
            "p90_total_share": float(np.quantile(total, .9)),
        }

    # Minimal gating change only; preserves the original logistic curve after the gate.
    # This introduces a jump at readiness and is a diagnostic, not a proposed final diffusion model.
    expr = 'part = w[j] * amax * logistic(tau_j, ahalf, col("awidth"))'
    gate_mod = variant("hard_ready_gate", [(expr, expr + " * (t >= rj)")])
    gate = subset(gate_mod.simulate(draws), keep)
    result["hard_readiness_gate_diagnostic"] = metrics(gate)
    result["hard_readiness_gate_delta_pp"] = {
        str(y): float(100 * ((gate["R"][:, y - 2026] > 1.1).mean() - (o["R"][:, y - 2026] > 1.1).mean()))
        for y in (2030, 2035, 2045, 2055, 2066)}
    print("Checked readiness gating", flush=True)

    # Evaluate the actual half-adoption time including shortage acceleration, as opposed
    # to the reported calendar date rj + ahalf. Annual grid implies <=1 year resolution.
    tai = o["regime"] == 3
    for j in (0, 1, 2):
        amax = np.where(tai, np.maximum(s[f"amax{j+1}"], .95), s[f"amax{j+1}"])
        threshold = .5 * s[f"w{j+1}"] * amax
        crosses = parts[:, j] >= threshold[:, None]
        observable = crosses.any(1)
        first = YEARS[crosses.argmax(1)]
        result[f"tier{j+1}_half_adoption_date"] = {
            "fraction_reached_by_2066": float(observable.mean()),
            "reported_minus_actual_years_median_among_reached": float(np.median(o["stages"][observable, j, 4] - first[observable])),
            "reported_minus_actual_years_p90_among_reached": float(np.quantile(o["stages"][observable, j, 4] - first[observable], .9)),
        }

    # Check fixed-point approximation against further Picard iterations, same samples.
    prev = raw
    convergence = []
    for iteration in range(3, 11):
        pressure = np.maximum(0, np.log(prev["D_abs"] / prev["S_fte"]))
        cum = np.zeros_like(pressure)
        cum[:, 1:] = np.cumsum(pressure[:, :-1], axis=1)
        new = base_mod._simulate_once(draws, cum)
        convergence.append({"pass": iteration, "max_change_log_demand": float(np.max(np.abs(np.log(new["D"] / prev["D"]))))})
        prev = new
    result["feedback_iteration"] = {"convergence": convergence, "pass10": metrics(subset(prev, keep))}
    print("Checked feedback iteration", flush=True)

    result["career_risk"] = {}
    for start in (2026, 2031, 2036, 2038):
        event = o["R"][:, start - 2026:] > 1.1
        result["career_risk"][str(start)] = {
            "p_any_oversupply_through_2066": float(event.any(1).mean()),
            "expected_oversupply_years_through_2066": float(event.sum(1).mean()),
        }
    # A terminal workforce projection is not independent calibration of its response to entry.
    result["entry_multiplier"] = float(base_mod.KAPPA)
    result["market_bound_conversion"] = {str(b): {"up": float(np.expm1(b)), "down": float(np.expm1(-b))} for b in (.15, .19, .3)}
    result["beta_uniform_quantiles"] = {str(q): float(labor.BETA[0] + q * (labor.BETA[1] - labor.BETA[0])) for q in (.1, .5, .9)}
    result["transformative_jevons_observed"] = {str(y): int(o["jevons"][tai, y - 2026].sum()) for y in (2035, 2045, 2055, 2066)}
    # Keep subjective inputs at medians except a high but finite throughput and new-use draw.
    # Since these two inputs have unbounded lognormal supports, "impossible by construction"
    # can be refuted by a supported (very rare) parameter configuration.
    from model.params import PARAMS
    extremes = sample(1, overrides={p.name: .5 for p in PARAMS} | {"ai_u": .94, "task_shares": .5})
    extremes["thru_H"][:] = 10
    extremes["new_max"][:] = 10
    extreme = base_mod.simulate(extremes)
    result["rare_transformative_jevons_counterexample"] = {
        "thru_H": 10, "new_max": 10, "passes_2026_condition": bool(consistent_with_today(extreme)[0]),
        "2045_demand_structural": float(extreme["D_struct"][0, 19]),
        "2045_baseline": float(extreme["B"][0, 19]),
        "2045_jevons": bool(extreme["jevons"][0, 19]),
    }
    path = Path(__file__).with_name("results.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
