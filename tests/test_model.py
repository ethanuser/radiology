"""Sanity, calibration and accounting tests.  Run:  python -m pytest -q"""
import numpy as np
import pytest
from scipy import stats

from model.analysis import run, validation
from model.params import PARAM_INDEX, PARAMS
from model.sampling import sample
from model.simulate import YEARS, simulate


@pytest.fixture(scope="module")
def sim():
    return run(6000, seed=123)


def test_index_normalisation(sim):
    s, o = sim
    assert np.allclose(o["D"][:, 0], 1.0)
    assert np.allclose(o["S"][:, 0], 1.0)
    assert np.allclose(o["P"][:, 0], 1.0)
    assert np.allclose(o["R"][:, 0], s["ratio0"])


def test_supply_reproduces_christensen(sim):
    s, o = sim
    v = validation(s, o)
    assert abs(v["supply_flat_2055_vs_2023"] - 1.257) < 0.015  # flat positions: a target of the supply fit (se 0.02)
    assert 33.5 < v["mean_career_years"] < 36.0  # Christensen: 34.2-35.7 years of practice
    assert 0.019 <= v["attrition_2023"] <= 0.031  # between pre- and post-COVID attrition


def test_demographics_consistent_with_christensen(sim):
    _, o = sim
    g = np.median(o["B_dem"][:, YEARS == 2055]) - 1
    # Christensen 2023-2055: +16.9% to +26.9% (Census 2023); CBO 2026 implies slower growth -> lower end
    assert 0.10 < g < 0.25


def test_jevons_accounting_identity(sim):
    _, o = sim
    # D_struct = B - L + I  (labour saved and induced demand reconcile exactly, before the market adjustment)
    assert np.allclose(o["D_struct"], o["B"] - o["L"] + o["I"], atol=1e-9)
    assert np.allclose(sum(o["channels"].values()), o["I"], atol=1e-9)
    assert np.array_equal(o["jevons"], o["I"] > o["L"])


def test_composition_sums_to_one(sim):
    _, o = sim
    tot = sum(o["composition"].values())
    assert np.allclose(tot, 1.0, atol=1e-9)


def test_bounds(sim):
    _, o = sim
    assert (o["auto"] >= 0).all() and (o["auto"] <= 1).all()
    assert (o["tau"] > 0).all()
    assert (o["D"] > 0).all() and (o["S"] > 0).all()


def test_marginals_preserved_by_copula():
    s = sample(20000, seed=5)
    for p in PARAMS:
        if p.dist == "ai_mixture":
            continue
        qs = np.array([0.1, 0.5, 0.9])
        expected = p.ppf(qs)
        got = np.quantile(s[p.name], qs)
        scale = max(1e-9, expected[2] - expected[0])
        assert np.all(np.abs(got - expected) / scale < 0.06), p.name


def test_intended_correlations():
    s = sample(20000, seed=6)
    M = s["ai_u"]  # timeline multiplier: small = fast AI
    assert stats.spearmanr(M, s["new_max"]).statistic < -0.2  # faster AI -> more new applications
    assert stats.spearmanr(M, s["thru_H"]).statistic < -0.2  # faster AI -> more scanner throughput
    assert stats.spearmanr(M, s["m_draft"]).statistic < -0.2  # faster AI -> higher task ceilings
    assert stats.spearmanr(s["lfda"], s["lpay"]).statistic > 0.3  # common regulatory friction factor


def test_regime_weights():
    s, o = run(20000, seed=9)
    w = np.bincount(o["regime"], minlength=4) / len(o["regime"])
    from model.params import REGIME_WEIGHTS
    assert np.allclose(w, REGIME_WEIGHTS, atol=0.015)  # close to the prior weights after conditioning on events


def test_overrides_pin_parameters():
    s = sample(1000, seed=1, overrides={"util_g0": 0.9})
    assert np.allclose(s["util_g0"], PARAM_INDEX["util_g0"].ppf(np.array([0.9]))[0])


def test_adoption_feedback_off_matches_single_pass():
    from model.simulate import _simulate_once
    s = sample(2000, seed=21, overrides={"adopt_pressure": 1e-9})
    o2 = simulate(s)
    o1 = _simulate_once(s, np.zeros_like(o2["D"]))
    assert np.allclose(o1["D"], o2["D"], atol=1e-6)


def test_market_adjustment():
    """The adjustment closes part of each gap, never exceeds its limit, and switching it off restores the v1.5 dynamics."""
    s = sample(3000, seed=17)
    on, off = simulate(s), simulate(s, structure="no_adjustment")
    cum = on["adj"] + np.asarray(s["adj0"])[:, None]  # the limits bound the cumulative shift since 1995, as in the fit
    assert (cum <= np.asarray(s["adj_max_up"])[:, None] + 1e-12).all() and (cum >= -np.asarray(s["adj_max"])[:, None] - 1e-12).all()
    assert np.allclose(off["adj"], 0) and np.allclose(off["D"], off["D_struct"])
    assert np.allclose(on["D"], on["D_struct"] * np.exp(on["adj"]))
    # surpluses raise and shortages lower the work that flows to radiologists
    i = 2045 - 2026
    assert np.corrcoef(np.log(off["R"][:, i]), on["adj"][:, i])[0, 1] > 0.5
    # it narrows the spread of supply ÷ demand
    assert np.std(np.log(on["R"][:, i])) < np.std(np.log(off["R"][:, i]))


def test_calibration_is_current():
    """model/calibration.json was written from the current data and fitting code, and the model reads it unchanged."""
    from model import calibrate, labor
    from model.params import CAL, PARAM_INDEX, REGIME_WEIGHTS
    assert calibrate.inputs_hash() == CAL["inputs_hash"], "run python -m model.calibrate"
    assert np.allclose(REGIME_WEIGHTS, calibrate.regime_weights()["weights"]) and abs(sum(REGIME_WEIGHTS) - 1) < 1e-3
    assert PARAM_INDEX["ahalf"].args["median"] == round(CAL["adoption"]["ahalf_median"], 2)
    assert tuple(labor.BETA) == tuple(CAL["market"]["beta"])
    draws = labor.draw_beta(np.random.default_rng(0), 200_000)  # the sampler reproduces the fitted percentiles
    for pc, v in zip((10, 50, 90), labor.BETA):
        assert abs(np.percentile(draws, pc) - v) < 0.05
    t = CAL["market"]["table"]
    assert (np.diff(t["b_up"]) >= 0).all()  # rows sorted by the surplus-side limit
    up, down, a0 = (np.asarray(t[k]) for k in ("b_up", "b_down", "adj2026"))
    assert (a0 <= up + 1e-6).all() and (a0 >= -down - 1e-6).all() and (up <= np.log(1.5) + 1e-9).all()


def test_measurement_equations_invert():
    """The Beveridge-curve link between tightness and imbalance is invertible and symmetric in logs."""
    from model.market_fit import log_tightness
    f = 0.07
    x = np.linspace(-0.2, 0.2, 41)
    lt = log_tightness(x, f)
    assert np.allclose(2 * f * np.sinh(lt / 2), x) and np.allclose(lt, -log_tightness(-x, f)) and abs(log_tightness(0.0, f)) < 1e-12


def test_market_fit_converged():
    """The calibrated market table comes from independently started ensembles that agree: rank-normalized split R-hat
    across ensembles for every quantity the forecast draws (including the surplus-side limit and today's state)."""
    from model.params import CAL
    m = CAL["market"]
    assert m["ensembles"] >= 4 and m["burn"] >= 20000
    assert {"lam", "b", "b_up", "ratio2026", "adj2026"} <= set(m["rhat"])
    assert max(m["rhat"].values()) < 1.01


def test_split_rhat_flags_drift_and_disagreement():
    """The diagnostic is not fooled: chains that drift, or that sit in different places, give R-hat well above 1."""
    from model.market_fit import split_rhat
    rng = np.random.default_rng(0)
    good = rng.standard_normal((4, 4000))
    drift = good + np.linspace(0, 3, 4000)[None, :]
    apart = good + np.array([0, 0, 0, 1.5])[:, None]
    assert split_rhat(good) < 1.01 and split_rhat(drift) > 1.1 and split_rhat(apart) > 1.1


def test_adjustment_forecasts_better_from_2012():
    """From 2012, using only measurements published by then, the market adjustment forecasts later measurements better
    than accounting alone (one origin of the rolling-origin comparison in model/market_fit.py)."""
    from model import market_fit as mf
    obs = mf.load_indicators()
    known = [o for o in obs if o["year_end"] <= 2012 and o["available"] <= 2012]
    assert len(known) < sum(o["year_end"] <= 2012 for o in obs)  # some were published later and are excluded
    later = [o for o in obs if o["year"] > 2012]
    rng = np.random.default_rng(1)
    with_adj = mf.fit(known, asym=True, ensembles=1, keep=6000, seed=3)
    without = mf.fit(known, fixed={"lam": 0.0, "b": 0.0}, ensembles=1, keep=6000, seed=3)
    s1 = np.mean(mf.score(mf.forecast_paths(with_adj, 2012, "model", rng), later))
    s0 = np.mean(mf.score(mf.forecast_paths(without, 2012, "model", rng), later))
    assert s1 > s0


def test_shortage_only_never_returns_work():
    """'Surpluses not absorbed': the adjustment only ever moves work away from radiologists, never back."""
    from model.sampling import sample
    from model.simulate import simulate
    o = simulate(sample(3000, seed=5), structure="shortage_only")
    assert (np.diff(o["adj"], axis=1) <= 1e-12).all()


def test_adoption_fit_reproduces_precedents():
    from model import diffusion
    r = diffusion.run()
    assert all(f["rms_z"] < 1.0 for f in r["fits"].values())  # each precedent fitted within its measurement error
    assert 2.5 < r["ahalf_median"] < 7.5


def test_every_reference_has_link_and_formats():
    from model.references import REFERENCES, format_ama, href
    for k in REFERENCES:
        assert href(k).startswith("http"), k
        assert format_ama(k, "md") and format_ama(k, "html")


def test_alternative_structures():
    """Alternative structures run, the default is unchanged, and each moves the result in the expected direction."""
    from model.sampling import sample
    from model.simulate import simulate
    s = sample(3000, seed=5)
    base, base2 = simulate(s), simulate(s, structure="base")
    assert np.allclose(base["D"], base2["D"])
    nos = simulate(s, structure="no_signoff")
    assert (nos["time_saved"] >= base["time_saved"] - 1e-12).all()  # removing sign-off can only save more time
    opn = simulate(s, structure="open_demand")
    assert opn["jevons"][:, -1].mean() >= base["jevons"][:, -1].mean()
    pay = simulate(s, structure="payer_pushback")
    assert np.median(pay["D"][:, -1]) <= np.median(base["D"][:, -1])
    unord = simulate(s, structure="unordered")
    assert np.isfinite(unord["D"]).all()
    # market-adjustment variants: bounds respected and oversupply ranked as expected
    so, cap, wide = (simulate(s, structure=k) for k in ("shortage_only", "adj_cap15", "adj_phys_max"))
    a0 = np.asarray(s["adj0"])[:, None]
    so_cum = so["adj"] + np.minimum(a0, 0)  # shortage_only: no room above the 2026 state (capped at 0)
    assert (so_cum <= 1e-12).all() and (np.abs(cap["adj"] + np.clip(a0, -0.15, 0.15)) <= 0.15 + 1e-12).all()
    st = simulate(s, structure="adj_zero_start")
    for o in (base, so, cap, wide, st):  # demand starts at 1 and the balance has no jump after 2026
        assert np.allclose(o["D"][:, 0], 1.0) and np.allclose(o["R"][:, 0], s["ratio0"])
        assert np.abs(np.log(o["R"][:, 1] / o["R"][:, 0])).max() < 0.15
    p = {k: (o["R"][:, 2045 - 2026] > 1.10).mean() for k, o in (("wide", wide), ("base", base), ("cap", cap), ("so", so))}
    assert p["wide"] <= p["base"] <= p["cap"] <= p["so"]


def test_prior_reweighting_main_is_identity():
    from model import analysis, robustness
    s, o = analysis.run(3000, seed=9)
    pri = robustness.prior_sets(s, o)
    p = (o["R"][:, 2045 - 2026] > 1.10).mean()
    assert abs(pri["main"]["2045"]["p_over"] - p) < 0.01  # main weights ≈ sampled regime frequencies
    assert pri["ai_bullish"]["2045"]["p_over"] > pri["ai_skeptic"]["2045"]["p_over"]


def test_no_ai_counterfactual_equals_baseline():
    """With AI frozen at 2026, demand is exactly baseline demand and AI saves no time."""
    from model.sampling import sample
    from model.simulate import simulate
    s = sample(2000, seed=13)
    o = simulate(s, structure="no_ai")
    assert np.allclose(o["D_struct"], o["B"], atol=1e-9)
    assert np.allclose(o["time_saved"], 0, atol=1e-12)
    a = simulate(s, structure="assistive_only")
    assert np.allclose(a["auto"], 0)


def test_archived_predictions_match_current_release():
    """Predictions are archived once per release; changing the model without bumping RELEASE must fail here."""
    import json
    from pathlib import Path
    import run_model
    from model import analysis
    root = Path(__file__).resolve().parents[1]
    arch = root / "outputs" / "predictions" / f"{run_model.RELEASE}.json"
    if not arch.exists():
        pytest.skip("no archive for this release yet; run run_model.py")
    s, o = analysis.run(analysis.N_MAIN)
    now = analysis.extra_metrics(s, o)["predictions"]
    old = json.loads(arch.read_text())["predictions"]
    assert [p["id"] for p in now] == [p["id"] for p in old]
    for a, b in zip(now, old):
        for k in ("p", "p50"):
            if k in b:
                assert abs(a[k] - b[k]) < 1e-6, (b["id"], k)


def test_no_autonomy_before_readiness():
    """AI-first reading in a tier is zero until that tier is validated, FDA-authorized and paid for, and reaches half of its
    eventual uptake `ahalf` years later (v1.6's plain logistic had 9% of eventual uptake, at the median, on the day of readiness)."""
    from model.sampling import sample
    from model.simulate import YEARS, simulate, uptake
    s = sample(3000, seed=21)
    o = simulate(s)
    before_any = YEARS[None, :] < o["ready"].min(axis=1)[:, None]
    assert before_any.any() and np.allclose(o["auto"][before_any], 0)
    half, width = np.array([2.0, 5.5, 9.0]), np.array([3.5, 2.5, 1.5])
    assert np.allclose(uptake(0.0, half, width), 0) and np.allclose(uptake(-3.0, half, width), 0)
    assert np.allclose(uptake(half, half, width), 0.5) and (uptake(60.0, half, width) > 0.99).all()
    assert (np.diff(uptake(np.linspace(0, 40, 200)[:, None], half, width), axis=0) >= 0).all()


# ------------------------------------------------------------------------------------------------ v2.0
def test_entrant_streams_one_for_one():
    """v2.0 supply: one more filled DR position is one more new radiologist; IR/NM positions are their own stream, and the
    two streams add up to Christensen et al's pooled 1,378 filled positions in 2024."""
    from model.simulate import FILLED_HIST, SUPPLY, entrants_per_match
    from model.supply_fit import POOLED_FILLED_2024, irnm_filled
    assert SUPPLY["kappa"] == 1.0 and SUPPLY["irnm"]
    assert entrants_per_match(2030, 1201.0) - entrants_per_match(2030, 1200.0) == pytest.approx(1.0)
    assert FILLED_HIST[2024] + irnm_filled(2024) == POOLED_FILLED_2024


def test_supply_fit_beats_flat_history():
    """The fitted age structure and hazard meet the supply-history targets far better than v1.9's flat pre-1995 history,
    keep career length in Christensen et al's range, and reproduce their flat-positions projection."""
    from model import supply_fit as sf
    f, v19 = sf.fit(), sf.evaluate(36.0, 0.004, 3.0, 1.0, 1980)
    assert f["loss"] < 0.2 * v19["loss"]
    assert sf.CAREER[0] - 0.75 <= f["career"] <= sf.CAREER[1] + 0.75
    assert abs(f["flat_2055"] - sf.CHRISTENSEN_FLAT_2055) < 0.02
    assert abs(f["headcount"][0] - 0.392) < 0.06  # 1995-2011 growth (v1.9's machinery: about 0%)


def test_tier1_conditioning_keeps_regimes():
    """Tier 1 dated 2022-2023: a healthy share of futures survives 'no U.S. autonomous authorization by late 2026', and
    because regulatory lags no longer load on AI progress, the survivors keep the prior regime weights."""
    from model.params import REGIME_WEIGHTS
    from model.simulate import consistent_with_today
    s = sample(20000, seed=21)
    assert abs(s["tcap1_T0"].mean() - 2022.5) < 0.05
    o = simulate(s)
    keep = consistent_with_today(o)
    assert 0.35 < keep.mean() < 0.8
    w = np.bincount(o["regime"][keep], minlength=4) / keep.sum()
    assert np.allclose(w, REGIME_WEIGHTS, atol=0.02)


def test_two_layer_decomposition(sim):
    """Full mixture = weight x transformative branch + (1 - weight) x the other three regimes."""
    s, o = sim
    tai = o["regime"] == 3
    over = o["R"][:, 2045 - 2026] > 1.10
    w = tai.mean()
    assert over.mean() == pytest.approx(w * over[tai].mean() + (1 - w) * over[~tai].mean())


def test_fee_readout_identities(sim):
    """Fee decomposition: pi = 0 keeps volume at 1, pi = 1 keeps hours at 1, and revenue at 2026 hours is
    fee x P x min(1, R_2026 / R) (v2.0.2): capped by the work available, so it never exceeds fee x P and an oversupplied
    future bills less work than its radiologists could do."""
    from model import labor
    s, o = sim
    f = labor.fee_readout(o, years=(2045,))
    i = 2045 - 2026
    P, R0, R = o["P"][:, i], o["R"][:, 0], o["R"][:, i]
    assert f["0.0"]["2045"]["volume"]["p50"] == pytest.approx(1.0)
    assert f["1.0"]["2045"]["hours"]["p50"] == pytest.approx(1.0)
    work = P * np.minimum(1, R0 / R)
    assert f["0.0"]["2045"]["revenue"]["p50"] == pytest.approx(np.median(work))
    assert f["1.0"]["2045"]["revenue"]["p50"] == pytest.approx(np.median(np.minimum(1, R0 / R)))
    assert (work <= P + 1e-12).all()
    over = R > 1.10
    assert (work[over] < P[over]).all()  # in a surplus the cap binds: less work billed than radiologists could do


def test_fee_revenue_in_a_balanced_market():
    """Dimensional check of the v2.0.2 fix: with R == R_2026, fixed fees earn P (more work at the same fee) and full
    pass-through (fee = 1/P) earns exactly 2026 revenue."""
    from model.labor import revenue_at_2026_hours
    P = np.array([1.0, 1.2, 1.5, 2.3])
    R = np.full_like(P, 0.92)
    assert revenue_at_2026_hours(1 / P, P, R, R) == pytest.approx(np.ones_like(P))
    assert revenue_at_2026_hours(np.ones_like(P), P, R, R) == pytest.approx(P)
    assert revenue_at_2026_hours(np.ones_like(P), P, R, 2 * R) == pytest.approx(P / 2)  # a surplus halves billed work
    assert revenue_at_2026_hours(np.ones_like(P), P, R, R / 2) == pytest.approx(P)  # a shortage cannot exceed capacity


def test_surplus_cap_and_shortage_ai_variants():
    """'Surplus absorption capped at 10%': work never returns more than 10% above today's level. 'No shortage-driven AI
    speed-up': the market adjustment is applied once (D = structural demand x exp(A - A0)) and is unchanged in form."""
    s = sample(3000, seed=8)
    cap = simulate(s, structure="surplus_cap10")
    assert (cap["adj"] <= np.log(1.10) + 1e-12).all()
    base, nsa = simulate(s), simulate(s, structure="no_shortage_ai")
    for o in (base, nsa):
        assert np.allclose(o["D"], o["D_struct"] * np.exp(o["adj"]))
    assert (nsa["adopt"] <= base["adopt"] + 1e-12).all()  # no shortage can only slow adoption


def test_bridge_ends_at_the_model():
    """The last row of the v1.9 -> v2.0 bridge is the main model."""
    from model import bridge
    from model.simulate import consistent_with_today, subset
    rows = bridge.run(4000, seed=3)
    s = sample(4000, seed=3)
    o = simulate(s)
    keep = consistent_with_today(o)
    m = bridge.metrics(subset(o, keep), keep.mean())
    assert rows[-1]["2045"]["p_over"] == pytest.approx(m["2045"]["p_over"])
    assert rows[0]["key"] == "v1.9" and rows[-1]["key"] == "loadings"


# ------------------------------------------------------------------------------------------------ v2.0.1
def test_tornado_reference_is_the_headline():
    """The tornado runs on the main run's draws, so its reference row is the headline."""
    import pandas as pd
    tor = pd.read_csv("outputs/sensitivity_tornado.csv")
    sm = pd.read_csv("outputs/summary_by_year.csv").set_index("year")
    assert tor["pOver2045_base"].iloc[0] == pytest.approx(sm.loc[2045, "p_oversupply"], abs=2e-4)
    assert tor["kept_low"].min() > 0.2 * tor["kept_base"].iloc[0] and tor["kept_high"].min() > 0.2 * tor["kept_base"].iloc[0]


def test_regulatory_delay_pins_are_consistent():
    """Pinning the regulatory lags jointly keeps a large sample, the regime balance, and the expected direction: faster
    regulation, more oversupply; slower, less (v2.0's member-by-member pins kept 26 of 16,000 futures in the fast tail)."""
    from model.analysis import GROUPS, joint_pins, run
    from model.simulate import consistent_with_today, subset
    n, seed = 12000, 7
    s_all, o_all = run(n, seed, condition=False)
    keep = consistent_with_today(o_all)
    base = subset(o_all, keep)
    p = lambda o: (o["R"][:, 2055 - 2026] > 1.10).mean()  # noqa: E731
    out = {}
    for q in (0.1, 0.9):
        _, o = run(n, seed, joint_pins(s_all, keep, GROUPS["Regulatory delay"], q))
        assert len(o["R"]) > 0.3 * keep.sum()
        assert abs((o["regime"] == 3).mean() - (base["regime"] == 3).mean()) < 0.03
        out[q] = p(o)
    assert out[0.1] > p(base) > out[0.9]


def test_hi_assist_changes_only_fast_and_upper_trend():
    from model.params import REGIME_CUTS, ai_regime
    s = sample(4000, seed=12)
    base, hi = simulate(s), simulate(s, structure="hi_assist")
    reg = ai_regime(np.asarray(s["ai_u_raw"]))
    u = np.asarray(s["ai_u_raw"])
    c1, c2, _ = REGIME_CUTS
    moved = (reg == 2) | ((reg == 1) & (u > (c1 + c2) / 2))
    assert (hi["time_saved"] >= base["time_saved"] - 1e-12).all()
    assert np.allclose(hi["time_saved"][~moved], base["time_saved"][~moved])
    assert (hi["time_saved"][moved, -1] > base["time_saved"][moved, -1]).mean() > 0.5


def test_career_stages_in_both_layers(sim):
    s, o = sim
    from model.analysis import extra_metrics
    st = extra_metrics(s, o)["stages"]
    for r in st:
        for k in ("entry_p_over", "y10_p_over", "y20_p_over", "p_any_over_career"):
            assert 0 <= r[k + "_nt"] <= 1 and k + "_nt" in r


def test_rounding_and_signed_zero():
    from model.fmt import largest_remainder
    import sys
    sys.path.insert(0, "tools")
    w = largest_remainder([0.2650, 0.3966, 0.1306, 0.2078])
    assert sum(w) == 100 and w == [26, 40, 13, 21]
    import build_docs as bd
    assert bd.pct(-0.0001) == "0%" and bd.pct(-0.0) == "0%" and bd.pct(0.003) == "<1%"


def test_documents_show_the_current_version():
    from pathlib import Path
    from model.version import VERSION
    rep = Path("REPORT.md").read_text()
    assert f"Version {VERSION}," in rep
    assert VERSION in Path("paper/generated/version.tex").read_text()


# ------------------------------------------------------------------------------------------------ v2.0.3
def test_career_length_matches_supply_fit(sim):
    from model import supply_fit
    s, o = sim
    assert validation(s, o)["mean_career_years"] == pytest.approx(supply_fit.fit()["career"], abs=1e-6)


def test_v203_structures():
    from model.params import ai_regime
    s = sample(3000, seed=19)
    base = simulate(s)
    hi = simulate(s, structure="hi_assist")
    so = simulate(s, structure="shortage_only")
    hiso = simulate(s, structure="hi_assist_shortage_only")
    i45 = 2045 - 2026
    assert (hiso["R"][:, i45] > 1.10).mean() >= (hi["R"][:, i45] > 1.10).mean()
    assert (hiso["R"][:, i45] > 1.10).mean() >= (so["R"][:, i45] > 1.10).mean()
    assert (np.diff(hiso["adj"], axis=1) <= 1e-12).all()

    tns = simulate(s, structure="tai_no_surplus")
    reg = ai_regime(np.asarray(s["ai_u_raw"]))
    assert np.allclose(tns["D"][reg != 3], base["D"][reg != 3])
    i55 = 2055 - 2026
    assert (tns["D"][reg == 3, i55] < 0.5).mean() >= (base["D"][reg == 3, i55] < 0.5).mean()

    ess = simulate(s, structure="early_scope_shift")
    i35 = 2035 - 2026
    assert np.mean(np.abs(ess["channels"]["Scope shift to non-radiologists"][:, i35])) > np.mean(
        np.abs(base["channels"]["Scope shift to non-radiologists"][:, i35])
    )

    irg = simulate(s, structure="ir_growth")
    assert irg["head"][:, i55].mean() > base["head"][:, i55].mean()


def test_web_and_docs_consistency():
    import json
    from pathlib import Path
    from model.version import VERSION
    idx = Path("docs/index.html").read_text()
    eth = Path("docs/ethan/index.html").read_text()
    app = Path("docs/assets/js/app.js").read_text()
    diag = Path("paper/model_diagram.tex").read_text()
    assert r"-\beta \ln R" in idx and r"= \beta \ln R" not in idx
    assert "97.6%" not in idx and "97.6%" not in eth
    assert "20,000" not in idx and "20,000" not in eth
    assert "tier1_2022" not in app and "1995–2013" not in app
    assert r"7\enspace market adjustment" not in diag
    fj = json.loads(Path("docs/data/forecast.json").read_text())
    assert fj.get("version") == VERSION


# ---------------------------------------------------------------------- v2.1: Medicare claims check and the "Your read" grid
def test_claims_growth_and_room():
    """The claims tables give the growth, shift and room figures the report quotes, and stay inside plausible bounds."""
    from model import claims
    g = claims.growth()
    assert 2.0 < g["medicare"] < 3.0
    assert 1.0 < g["all_ages"][0] <= g["all_ages"][1] < g["medicare"]
    # the model's starting growth in work per person (use + work per exam) lies within 0.5 points of the measured range
    assert g["all_ages"][0] - 0.5 < g["model_assumes"] < g["all_ages"][1] + 0.5
    room = claims.return_room()
    assert 0.1 < room["noncardiac"] < room["all"] < 0.5
    assert np.isclose(sum(room["by_modality"].values()), room["all"], atol=1e-3)
    mods = claims.by_modality()
    assert np.isclose(sum(m["share_2025"] for m in mods), 1, atol=0.02)
    assert all(0 <= m["read_by_rad"] <= 1 for m in mods)


def test_claims_fit_is_current():
    """model/claims_fit.json was written from the present market data and claims tables, and its chains converged."""
    from model import calibrate, claims
    f = claims.fits()
    assert f["inputs_hash"] == calibrate.inputs_hash()
    now = claims.era_ranges()
    assert set(f["era_ranges"]) == set(now)
    assert all(np.allclose(v, now[era], atol=1e-6) for era, v in f["era_ranges"].items())
    assert all(r < 1.01 for fit in f["fits"].values() for r in fit["rhat"].values())
    med = {k: v["lam"][1] for k, v in f["fits"].items()}  # 10th, 50th, 90th percentile of the yearly adjustment speed
    assert med["speed"] < med["main"] and med["market"] < med["main"]


def test_claims_structures(sim):
    """Caps on returning work only ever remove absorption; slower uptake only ever delays AI-first reading."""
    s, base = sim
    i45 = 2045 - 2026
    over = lambda o: (o["R"][:, i45] > 1.10).mean()  # noqa: E731
    measured, narrow, slow = (simulate(s, structure=k) for k in ("return_measured", "return_noncardiac", "slow_uptake"))
    assert over(base) <= over(measured) + 1e-9 and over(measured) <= over(narrow) + 1e-9
    assert slow["auto"][:, i45].mean() < base["auto"][:, i45].mean()


def test_grid_matches_forecast():
    """docs/data/grid.json (the site's "Your read" panel) agrees with the forecast and is internally consistent."""
    import json
    from pathlib import Path
    fj = json.loads(Path("docs/data/forecast.json").read_text())
    g = json.loads(Path("docs/data/grid.json").read_text())
    c = g["cells"]
    assert g["years"] == fj["years"] and len(c) == 5 and all(len(a) == 4 and all(len(b) == 3 for b in a) for a in c)
    main = c[0][0][0]
    assert np.allclose(np.array(main["over"]) / 1000, fj["probs"]["p_oversupply"], atol=0.001)
    assert np.allclose(np.array(main["short"]) / 1000, fj["probs"]["p_shortage_10"], atol=0.001)
    assert np.allclose(np.array(main["mid"]) / 1000, fj["series"]["R"]["p50"], atol=0.002)
    assert main["n"] == fj["n_sims"]
    for a in c:  # the thirds of imaging growth, and the four AI regimes, each add back to the whole
        assert abs(sum(b[0]["n"] for b in a[1:]) - a[0][0]["n"]) == 0
    assert sum(a[0][0]["n"] for a in c[1:]) == main["n"]
    for a in c:  # the less work returns in a surplus, the likelier an oversupply
        for b in a:
            assert np.all(np.array(b[0]["over"]) <= np.array(b[1]["over"]) + 1) and np.all(np.array(b[1]["over"]) <= np.array(b[2]["over"]) + 1)
    for scope in g["steps"].values():
        for v in scope.values():
            assert abs(1 + v["baseline"] + v["saved"] + v["created"] + v["market"] - v["demand"]) < 0.01


def test_site_links_and_separators():
    """Every in-page link and citation on the site resolves, and no middle dots or bullets are used as separators."""
    import json
    import re
    from pathlib import Path
    keys = set(json.loads(Path("docs/data/forecast.json").read_text())["references"])
    pages = {p: Path(p).read_text() for p in ("docs/index.html", "docs/ethan/index.html")}
    ids = {p: set(re.findall(r'id="([^"]+)"', t)) | set(re.findall(r'data-peek="([^"]+)"', t)) for p, t in pages.items()}
    for p, t in pages.items():
        assert not set(re.findall(r'href="#([^"]+)"', t)) - ids[p], p
        assert not {k for d in re.findall(r'data-ref="([^"]+)"', t) for k in d.split(",")} - keys, p
    assert not set(re.findall(r'href="\.\./#([^"]+)"', pages["docs/ethan/index.html"])) - ids["docs/index.html"]
    for t in (*pages.values(), *(Path(f"docs/assets/js/{f}.js").read_text() for f in ("app", "read", "charts"))):
        assert "\u00b7" not in t and "\u2022" not in t
