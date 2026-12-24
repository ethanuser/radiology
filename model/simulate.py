"""Core simulation: annual steps 2026-2066 (supply cohorts start in 2023 for calibration).

Notation (all demand quantities are indices with 2026 = 1):
  B(t)    baseline radiologist workload with AI frozen at its 2026 level
  W(t)    imaging work including AI-induced (rebound / Jevons) demand
  tau(t)  radiologist time per unit of work relative to a no-AI world (1.0 = no AI)
  D(t)    radiologist FTE demand = W·tau/tau0 + new non-reading tasks
  S(t)    radiologist FTE supply index
  R(t)    supply ÷ demand in absolute FTE (R(2026) = ratio0 < 1, i.e. today's shortage)
"""
from __future__ import annotations

import numpy as np

HI_ASSIST = {"interp": 0.55, "draft": 0.80}  # "hi_assist" structure: assistive ceilings without transformative AI

from .params import (REGIME_CUTS, TAI_ADOPT_MULT, TAI_AMAX, TAI_FSUB, TAI_LAG_MULT, TAI_NEW_MULT, TAI_SCOPE_MULT,
                     TAI_TASK_CEILINGS, TIER_FDA_MULT, TIER_PAY_MULT, TIER_VAL_MULT, ai_regime)

YEARS = np.arange(2026, 2067)
T = len(YEARS)
REPORT_YEARS = (2030, 2035, 2045, 2055, 2066)

# ----------------------------------------------------------------------------------------------- supply constants
# Entrant streams, the 2023 age structure and the exit hazard are fitted in model/supply_fit.py (v2.0).
from .supply_fit import (CAREER_MAX, CHRISTENSEN_FLAT_2055, H_RET, STOCK_2023, SUPPLY_START,  # noqa: E402,F401
                         TRAINING_LAG, cohorts, hazard, irnm_filled, v19_supply)
from .supply_fit import fit as _supply_fit  # noqa: E402

# NRMP 2026 Main Match, Table 2: diagnostic radiology PGY-1 156 offered / 148 filled, PGY-2 1,083 / 1,066, plus
# radiology-nuclear medicine 2 / 2 = 1,241 offered, 1,216 filled (98.0%). Reserved (R) positions are not counted. The 97.6%
# quoted in the trade press, and used through v1.6, also counts integrated interventional radiology (1,479 positions).
POSITIONS_2026 = 1_241
FILL_2026 = 0.980
GME_CAP = 1.8  # positions cannot exceed 1.8x 2026 level (GME funding constraint)

# Approximate filled DR positions by match year (NRMP; 2022-2026 anchored on reported totals).
FILLED_HIST = {
    2017: 1060, 2018: 1075, 2019: 1090, 2020: 1105, 2021: 1115, 2022: 1120,
    2023: 1135, 2024: 1150, 2025: 1190, 2026: round(POSITIONS_2026 * FILL_2026),
}


def logistic(t, mid, width):
    return 1.0 / (1.0 + np.exp(-(t - mid) / width))


def uptake(tau, half, width):
    """Share of eventual uptake reached `tau` years after a use becomes permitted: exactly zero until then, one half at
    `half`, and S-shaped in between (a logistic curve rescaled to start from zero). A plain logistic is already above zero
    at tau = 0, which would let hospitals adopt autonomous reads before validation, FDA authorization and payment exist.

    u(tau) = (1 - q) / (1 + a q),  q = exp(-tau / width),  a = exp(half / width) - 2,  so that u(half) = 1/2.
    If `half` is shorter than width x ln 2 no curve of this family is that fast, so the width is shortened to fit."""
    width = np.minimum(width, half / np.log(2.0))
    a = np.maximum(np.exp(half / width) - 2.0, 0.0)
    q = np.exp(-np.maximum(tau, 0.0) / width)
    return (1.0 - q) / (1.0 + a * q)


def _supply_mode(mode: str) -> dict:
    """Supply machinery. "v2.0": fitted age structure and hazard, DR + IR/NM entrant streams (the model).
    "v1.9": flat pre-1995 history, fixed hazard, kappa-scaled DR entrants. "streams": v1.9's age structure and hazard
    with v2.0's entrant streams (the middle step of the v1.9 -> v2.0 bridge)."""
    if mode == "v2.0":
        p = _supply_fit()["params"]
        h = hazard(p["y50"], p["h0"], p["hs"])
        c = cohorts(SUPPLY_START, h, p["base"], p["mid"])
        return dict(hazard=h, cohort=c * STOCK_2023 / c.sum(), kappa=1.0, irnm=True)
    v = v19_supply()
    return dict(hazard=v["hazard"], cohort=v["cohort"], kappa=v["kappa"] if mode == "v1.9" else 1.0,
                irnm=mode == "streams")


SUPPLY = _supply_mode("v2.0")
HAZARD = SUPPLY["hazard"]
COHORT_2023 = SUPPLY["cohort"]


def entrants_per_match(match_year: int, filled_dr, mode: dict | None = None):
    """New radiologists entering practice from one match year: filled DR positions (one-for-one in v2.0) plus filled
    integrated-IR and NM positions."""
    mode = SUPPLY if mode is None else mode
    return mode["kappa"] * filled_dr + (irnm_filled(match_year) if mode["irnm"] else 0.0)


# ----------------------------------------------------------------------------------------------- main simulation
STRUCTURES = {
    "base": "Main model",
    "no_signoff": "No audit or sign-off time at all on AI-first reads",
    "unordered": "Complex exams may be automated before simple ones",
    "open_demand": "3× as many new AI-enabled imaging uses and 2× the new radiologist tasks",
    "payer_pushback": "Payers' AI blocks twice as many scans; twice as many reads shift to other doctors",
    "uncapped_new_uses": "New uses such as screening existing scans are not limited by scanner capacity",
    "tai_gated": "Transformative AI's extra time savings must also wait for regulation and adoption",
    "no_adjustment": "Market adjustment removed (v1.5's design) but v1.6's other inputs kept; those were calibrated with the adjustment on",
    "shortage_only": "The market absorbs shortages as fitted but not surpluses: work does not flow back to radiologists, including work that moved away earlier",
    "surplus_cap10": "In a surplus, work returns to radiologists only up to 10% above today's level of their work (shortage side as fitted)",
    "no_shortage_ai": "A shortage does not speed AI adoption: the market adjustment is the only response to a shortage",
    "hi_assist": "High-efficiency assistive AI without transformative AI: in the fast regime and the upper half of trend, assistive interpretation savings reach up to 55% and drafting up to 80% with the radiologist still reading, no autonomous FDA label needed",
    "hi_assist_shortage_only": "High-efficiency assistive AI without transformative AI (as in hi_assist) combined with surpluses not absorbed (work never returns to radiologists in a surplus)",
    "tai_no_surplus": "In the transformative branch, surpluses are not absorbed (work does not return to radiologists when AI automates most cognitive work); other regimes unchanged",
    "early_scope_shift": "Assistive-AI scope shift: reads shift to non-radiologists on the assistive-adoption clock (midpoint adopt_mid + 4) rather than waiting for tier-2 autonomous readiness",
    "ir_growth": "Integrated IR and nuclear-medicine entrants step to 248 in 2026 (reflecting 2026 NRMP growth) and grow at the DR slot-growth trend (capped at 1.8×) rather than staying flat at 228",
    "adj_cap15": "Both adjustment limits at most 0.15 (log), about the largest imbalance measured since 1995",
    "adj_phys_max": "Both limits at their caps: every imaging study non-radiologists read could move to radiologists in a surplus",
    "adj_zero_start": "The adjustment starts from zero in 2026 (v1.7) instead of its fitted 2026 state",
    "return_measured": "In a surplus, work returns to radiologists only up to all the imaging other clinicians read in Medicare in 2025 (about a third of radiologists' work)",
    "return_noncardiac": "As above, but heart ultrasound and nuclear imaging, which cardiologists mostly read, never return (about 15% of radiologists' work)",
    "slow_uptake": "Once cleared and paid for, AI-first reading spreads half as fast as the technologies it is timed on",
    # counterfactuals (not alternatives): how much of the risk comes from AI at all
    "assistive_only": "AI helps radiologists read but never reads first",
    "no_ai": "Radiology AI frozen at its 2026 level (other diagnostics such as AI-ECG still displace some imaging)",
}
COUNTERFACTUALS = ("assistive_only", "no_ai")


def consistent_with_today(o: dict) -> np.ndarray:
    """Futures already contradicted by events: an autonomous radiology read FDA-authorized before October 2026."""
    return o["stages"][:, :, 2].min(axis=1) >= 2026.8


def subset(d: dict, mask: np.ndarray) -> dict:
    """Keep the futures in `mask` in every per-future array of a sample or output dict."""
    n = len(mask)
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out[k] = subset(v, mask)
        elif isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == n:
            out[k] = v[mask]
        else:
            out[k] = v
    return out


def simulate(s: dict, structure: str = "base", supply: str = "v2.0") -> dict:
    """Two-pass solve. Pass 1 runs with AI adoption on calendar time and yields the shortage path ln(D/S).
    Pass 2 re-runs with adoption clocks that run faster while demand exceeds supply (practices adopt
    labour-saving AI faster when radiologists are scarce): one fixed-point iteration of the coupled system."""
    n = len(s["dem_rate"])
    first = _simulate_once(s, np.zeros((n, T)), structure, supply)
    pressure = np.maximum(0.0, np.log(first["D_abs"] / first["S_fte"]))
    press_cum = np.zeros_like(pressure)
    press_cum[:, 1:] = np.cumsum(pressure[:, :-1], axis=1)  # lagged one year
    out = _simulate_once(s, press_cum, structure, supply)
    out["pressure_pass1"] = pressure
    out["Sd"] = out["R"] * out["D"]  # supply in units of 2026 demand: lines cross where supply = demand
    return out


def _simulate_once(s: dict, press_cum: np.ndarray, structure: str = "base", supply: str = "v2.0") -> dict:
    """`structure` switches between the main model and the alternative structures in STRUCTURES."""
    assert structure in STRUCTURES, structure
    n = len(s["dem_rate"])
    t = YEARS[None, :].astype(float)
    dt = t - 2026.0
    col = lambda k: np.asarray(s[k], dtype=float)[:, None]  # noqa: E731
    M = col("ai_u")
    sqM = np.sqrt(M)
    regime = ai_regime(np.asarray(s["ai_u_raw"]))
    tai = (regime == 3).astype(float)[:, None]  # transformative-AI branch indicator

    def lift(x, ceiling):
        """In the transformative branch, raise a ceiling parameter toward `ceiling` (never lower it)."""
        return x + tai * np.maximum(0.0, ceiling - x)

    def scaled(T0):
        # only future capability dates are compressed or stretched by the AI-speed multiplier
        d = col(T0) - 2026.0
        return 2026.0 + np.maximum(d, 0.0) * M + np.minimum(d, 0.0)

    out: dict[str, np.ndarray] = {}

    # ===================================================================== 1. baseline demand (AI frozen at 2026)
    late = np.where(t <= 2045, 1.0, 1.0 + (col("dem_late") - 1.0) * (t - 2045) / (2066 - 2045))
    r_dem = col("dem_rate") / 100 * late
    r_util = (col("util_ginf") + (col("util_g0") - col("util_ginf")) * 2 ** (-dt / col("util_half"))) / 100
    r_cmplx = col("cmplx_g0") / 100 * 2 ** (-dt / 20.0)

    def cum(r):
        g = 1 + r
        g[:, 0] = 1.0
        return np.cumprod(g, axis=1)

    B_dem, B_util, B_cmplx = cum(r_dem), cum(r_util), cum(r_cmplx)
    alt = col("alt_max") * logistic(t, col("alt_mid"), 4.0)
    B_alt = (1 - alt) / (1 - alt[:, :1])
    B = B_dem * B_util * B_cmplx * B_alt
    out.update(B=B, B_dem=B_dem, B_util=B_util, B_cmplx=B_cmplx, B_alt=B_alt)

    # ===================================================================== 2. AI productivity (task-based)
    cw = col("cap_width") * sqM
    cap = {
        "interp": logistic(t, scaled("cap_interp_T0"), cw),
        "draft": logistic(t, scaled("cap_draft_T0"), cw),
        "consult": logistic(t, scaled("cap_consult_T0"), cw),
        "admin": logistic(t, scaled("cap_admin_T0"), cw),
        # robotics lags software: procedural capability never compresses faster than M = 0.6
        "proc": logistic(t, 2026.0 + (col("cap_proc_T0") - 2026.0) * np.maximum(M, 0.6), cw),
    }
    kappa_a = col("adopt_pressure") * (0.0 if structure == "no_shortage_ai" else 1.0)
    t_adopt = t + kappa_a * press_cum  # adoption clock: calendar time plus shortage-driven acceleration
    adopt = col("adopt_max") * logistic(t_adopt, col("adopt_mid"), col("adopt_width"))
    no_ai = structure == "no_ai"
    if no_ai:
        cap = {k: np.zeros_like(v) for k, v in cap.items()}
    sig = {k: lift(col(f"m_{k}"), TAI_TASK_CEILINGS[k]) * cap[k] * adopt for k in cap}
    if structure in ("hi_assist", "hi_assist_shortage_only"):
        # high-efficiency assistive AI without transformative AI: radiologist-in-the-loop drafting and triage (cleared as
        # assistive devices, no autonomous label) push the interpretation and drafting ceilings to HI_ASSIST in the fast
        # regime and the upper half of the trend regime
        u = np.asarray(s["ai_u_raw"], dtype=float)[:, None]
        c1, c2, _ = REGIME_CUTS
        hi = ((regime[:, None] == 2) | ((regime[:, None] == 1) & (u > (c1 + c2) / 2))).astype(float)
        for k, ceiling in HI_ASSIST.items():
            m = lift(col(f"m_{k}"), TAI_TASK_CEILINGS[k])
            sig[k] = (m + hi * np.maximum(0.0, ceiling - m)) * cap[k] * adopt

    # ===================================================================== 3-4. autonomy through the regulatory pipeline
    w = [col("w1"), col("w2"), col("w3")]
    w.append(np.maximum(0.0, 1.0 - w[0] - w[1] - w[2]))
    tcap = [col("tcap1_T0"), scaled("tcap2_T0"), scaled("tcap3_T0"), scaled("tcap4_T0")]
    mult_val, mult_fda, mult_pay = TIER_VAL_MULT, TIER_FDA_MULT, TIER_PAY_MULT
    if structure == "unordered":
        # no universal difficulty ladder: each future assigns the four capability dates to tiers in random order,
        # and validation, FDA and payment are equally hard for every tier
        perm = np.random.default_rng(11).permuted(np.tile(np.arange(4), (n, 1)), axis=1)
        tcap4 = np.take_along_axis(np.hstack(tcap), perm, axis=1)
        tcap = [tcap4[:, j:j + 1] for j in range(4)]
        mult_val, mult_fda, mult_pay = (np.full(4, m.mean()) for m in (TIER_VAL_MULT, TIER_FDA_MULT, TIER_PAY_MULT))
    auto = np.zeros_like(t * M)
    auto_parts = []
    ready, stage = [], []
    lag_mult = 1 - (1 - TAI_LAG_MULT) * tai
    ahalf = col("ahalf") * (1 - (1 - TAI_ADOPT_MULT) * tai) * (2.0 if structure == "slow_uptake" else 1.0)
    for j in range(4):
        lm = lag_mult if j > 0 else 1.0  # tier 1 is already technically capable; its regulatory clock is not compressed
        lv = col("lval") * mult_val[j] * lm
        lf = col("lfda") * mult_fda[j] * lm
        lp = col("lpay") * mult_pay[j] * lm
        rj = tcap[j] + lv + lf + lp
        ready.append(rj)
        stage.append(np.hstack([tcap[j], tcap[j] + lv, tcap[j] + lv + lf, rj, rj + ahalf]))
        amax = lift(col(f"amax{j + 1}"), TAI_AMAX)
        # adoption progress since readiness, on the shortage-accelerated clock
        idx = np.clip(np.floor(rj[:, 0] - 2026).astype(int), 0, T - 1)
        pc_ready = np.where(rj[:, 0] < 2026, 0.0, press_cum[np.arange(n), idx])[:, None]
        tau_j = (t - rj) + kappa_a * np.maximum(0.0, press_cum - pc_ready) * (t >= rj)
        part = w[j] * amax * uptake(tau_j, ahalf, col("awidth"))  # no AI-first reading before the tier is ready
        if structure in ("assistive_only", "no_ai"):
            part = np.zeros_like(part)
        auto_parts.append(part)
        auto = auto + part
    out["auto"] = auto
    out["stages"] = np.stack(stage, axis=1)
    if structure == "tai_gated":
        # extra assistive savings in the transformative branch count as de facto autonomy: they phase in only as the
        # tier-3 (complex exams) validation, FDA and payment pipeline clears, not on capability alone
        gate = uptake(t - ready[2], ahalf, col("awidth"))  # tier-3 regulatory clearance plus hospital adoption
        sig = {k: (col(f"m_{k}") + tai * gate * np.maximum(0.0, TAI_TASK_CEILINGS[k] - col(f"m_{k}"))) * cap[k] * adopt
               for k in cap}  # (n, tier, [capability, validated, FDA, paid/liability, 50% adoption])

    fsub = lift(col("f_sub"), TAI_FSUB)
    # radiologist time left on AI-first studies (share of interpretive work); zero in every tier under "no_signoff"
    fsub_t = [np.ones_like(fsub) if structure == "no_signoff" else fsub for j in range(4)]
    resid = sum(auto_parts[j] * (1 - fsub_t[j]) for j in range(4))
    iI = col("s_interp") * ((1 - auto) * (1 - sig["interp"]) + resid)
    iD = col("s_draft") * ((1 - auto) * (1 - sig["draft"]) + resid)
    iC = col("s_consult") * (1 - sig["consult"])
    iA = col("s_admin") * (1 - sig["admin"])
    iP = col("s_proc") * (1 - sig["proc"])
    raw = iI + iD + iC + iA + iP
    ovh = col("ovh_max") * np.minimum(1.0, (1 - raw) / 0.4)
    tau = raw + ovh
    tau0 = tau[:, :1]
    out.update(tau=tau, P=tau0 / tau, time_saved=1 - raw, adopt=adopt, cap_interp=cap["interp"], cap_draft=cap["draft"])

    # ===================================================================== 5. Jevons / rebound channels
    thru = col("thru_H") * logistic(t, scaled("thru_T0"), 3.0 * sqM) * (0.0 if no_ai else 1.0)
    price_cut = col("pass_through") * (col("pc_share") * (1 - tau) + (1 - col("pc_share")) * 0.5 * thru / (1 + thru))
    J_price = (1 - price_cut) ** col("elasticity") - 1
    k_new, k_nt, k_um = {"open_demand": (3.0, 2.0, 1.0), "payer_pushback": (1.0, 1.0, 2.0),
                         "no_ai": (0.0, 0.0, 0.0)}.get(structure, (1.0, 1.0, 1.0))
    new_max = k_new * col("new_max") * (1 + (TAI_NEW_MULT - 1) * tai)
    J_new = col("lambda_new") * new_max * logistic(t, scaled("new_T0"), col("new_width") * sqM)
    J_inc = col("iota") * adopt * cap["interp"]
    J_lat = col("latent") * thru / col("thru_H")
    J_acc = col("access") * (1 - tau)  # faster turnaround / 24-7 availability releases rationed demand
    G_pot = J_price + J_new + J_inc + J_lat + J_acc
    capacity = thru + col("cap_invest") * dt / 40 + 0.02
    if structure == "uncapped_new_uses":  # new uses that need no extra scanner time bypass the capacity cap
        G_rest = G_pot - J_new
        G = G_rest * (1 + (np.maximum(G_rest, 0) / capacity) ** 4) ** -0.25 + J_new
    else:
        G = G_pot * (1 + (G_pot / capacity) ** 4) ** -0.25  # smooth min(G_pot, capacity)
    share = np.divide(G, G_pot, out=np.zeros_like(G), where=G_pot > 1e-12)
    J_um = k_um * col("um_max") * adopt
    scope_mid = col("adopt_mid") + 4.0 if structure == "early_scope_shift" else ready[1]
    J_scope = k_um * col("scope_max") * (1 + (TAI_SCOPE_MULT - 1) * tai) * logistic(t, scope_mid, 4.0)
    J = G - J_um - J_scope
    NT = k_nt * col("nt_max") * logistic(t, col("adopt_mid") + 8.0, 4.0)
    out["thru"] = thru
    out["capacity_bind"] = 1 - share  # fraction of potential induced exams blocked by capacity

    J0 = J[:, :1]
    rel_tau = tau / tau0
    W = B * (1 + J) / (1 + J0)
    D = W * rel_tau + B * (NT - NT[:, :1])
    out.update(W=W, D=D, J=J)

    # Jevons decomposition (FTE index units, relative to AI frozen at 2026)
    L = B * (1 - rel_tau)  # labour saved by productivity, holding work fixed at B
    k = B / (1 + J0) * rel_tau
    ch = {
        "Cheaper interpretation (price)": k * (J_price * share - (J_price * share)[:, :1]),
        "Faster turnaround & availability": k * (J_acc * share - (J_acc * share)[:, :1]),
        "Scanner throughput / latent demand": k * (J_lat * share - (J_lat * share)[:, :1]),
        "New applications & screening": k * (J_new * share - (J_new * share)[:, :1]),
        "Incidental findings & follow-up": k * (J_inc * share - (J_inc * share)[:, :1]),
        "New radiologist tasks": B * (NT - NT[:, :1]),
        "Utilization management (AI)": -k * (J_um - J_um[:, :1]),
        "Scope shift to non-radiologists": -k * (J_scope - J_scope[:, :1]),
    }
    I = sum(ch.values())
    out.update(L=L, I=I, channels=ch)
    out["offset"] = np.divide(I, L, out=np.full_like(I, np.nan), where=L > 1e-4)
    out["jevons"] = D > B

    # task composition of radiologist time (shares)
    nt_fte = B * (NT - NT[:, :1])
    read_share = np.clip(1 - nt_fte / D, 0, 1)
    comp = {"interp": iI, "draft": iD, "consult": iC, "admin": iA, "proc": iP, "oversight": ovh}
    out["composition"] = {kk: v / tau * read_share for kk, v in comp.items()}
    out["composition"]["newtasks"] = 1 - read_share

    # ===================================================================== 6. supply with endogenous residency response
    sup = simulate_supply(s, D, out["P"], structure, supply)
    out.update(sup)
    out["D_struct"] = D  # before the market adjustment; the Jevons accounting D_struct = B - L + I refers to this
    out["D"] = D * np.exp(sup["adj"])  # demand for radiologists after work shifts to or from them with the market
    out["regime"] = regime
    out["M"] = np.asarray(s["ai_u"])
    out["ready"] = np.hstack(ready)
    return out


def simulate_supply(s: dict, D: np.ndarray, P: np.ndarray, structure: str = "base", supply: str = "v2.0") -> dict:
    mode = SUPPLY if supply == "v2.0" else _supply_mode(supply)
    n = D.shape[0]
    ratio0 = np.asarray(s["ratio0"])
    gamma = np.asarray(s["resid_gamma"])
    kappa_f = np.asarray(s["fill_kappa"])
    lag = np.clip(np.rint(np.asarray(s["resid_lag"])), 1, 3).astype(int)
    fear = np.asarray(s["fear"])
    slot_g = np.asarray(s["slot_g"]) / 100
    drift = np.asarray(s["fte_drift"]) / 100
    hz = np.clip(mode["hazard"][None, :] * np.asarray(s["attr_mult"])[:, None], 0, 1)
    hz[:, -1] = 1.0

    coh = np.tile(mode["cohort"], (n, 1))
    filled = {y: np.full(n, float(v)) for y, v in FILLED_HIST.items()}
    positions = np.full(n, float(POSITIONS_2026))
    trend_level = np.full(n, float(POSITIONS_2026))  # the trend only accrues growth while the market is not in surplus

    S_fte = np.zeros((n, T))
    head = np.zeros((n, T))
    entrants_t = np.zeros((n, T))
    openings = np.zeros((n, T))
    pos_t = np.zeros((n, T))
    fill_t = np.zeros((n, T))
    lnratio = np.zeros((n, T))  # ln(D_abs / S_fte), + = shortage
    D_abs = None
    rows = np.arange(n)
    adjusting = "adj_speed" in s and structure != "no_adjustment"
    adj_speed = np.asarray(s["adj_speed"]) if adjusting else None
    adj_max = np.asarray(s["adj_max"]) if adjusting else None  # how far work can flow away from radiologists in a shortage
    adj_up = np.asarray(s.get("adj_max_up", s.get("adj_max"))) if adjusting else None  # ... and to them in a surplus
    one_way = adjusting and structure in ("shortage_only", "hi_assist_shortage_only")  # work leaves in a shortage, never returns
    tai_one_way = adjusting and structure == "tai_no_surplus"
    tai_mask = (ai_regime(np.asarray(s["ai_u_raw"])) == 3) if tai_one_way else None
    if adjusting and structure == "adj_cap15":
        adj_max, adj_up = np.minimum(adj_max, 0.15), np.minimum(adj_up, 0.15)
    elif adjusting and structure == "adj_phys_max":  # limits at their caps: all non-radiologist imaging could move back
        adj_max, adj_up = np.full(n, 0.5), np.full(n, float(np.log(1.5)))
    adj = np.zeros(n)
    if adjusting and structure not in ("adj_zero_start",) and "adj0" in s:
        # start from the fitted 2026 state: the limits bound the cumulative shift since 1995, as in the history fit
        adj = np.clip(np.asarray(s["adj0"], dtype=float), -adj_max, adj_up)
    adj0 = adj.copy()  # demand and the balance in 2026 are as observed; only the room left to adjust changes
    if adjusting and structure == "surplus_cap10":
        # in a surplus, work can return to radiologists only up to 10% above today's level of their work
        adj_up = np.minimum(adj_up, adj0 + np.log(1.10))
    elif adjusting and structure in ("return_measured", "return_noncardiac"):
        from .claims import return_room
        adj_up = np.minimum(adj_up, adj0 + np.log1p(return_room()["all" if structure == "return_measured" else "noncardiac"]))
    adj_t = np.zeros((n, T))

    for year in range(SUPPLY_START + 1, 2067):
        exits = coh * hz
        surv = coh - exits
        match_year = year - TRAINING_LAG
        if structure == "ir_growth" and mode["irnm"] and match_year >= 2025:
            irnm_m = 238.0 if match_year == 2025 else np.minimum(248.0 * (1 + slot_g) ** (match_year - 2026), GME_CAP * 248.0)
            ent = mode["kappa"] * filled[match_year] + irnm_m
        else:
            ent = entrants_per_match(match_year, filled[match_year], mode)
        coh = np.concatenate([ent[:, None], surv[:, :-1]], axis=1)
        if year < 2026:
            continue
        i = year - 2026
        fte = (1 + drift) ** (year - 2026)
        head[:, i] = coh.sum(axis=1)
        S_fte[:, i] = head[:, i] * fte
        entrants_t[:, i] = ent
        if i == 0:
            D_abs = D * (S_fte[:, :1] / ratio0[:, None])
            D_struct_abs = D_abs.copy()
        elif adj_speed is not None:
            # market adjustment: each year a share of the remaining imbalance is closed by work moving between radiologists
            # and other clinicians, up to a cumulative limit (history test, model/history.py)
            if one_way:
                step = np.maximum(lnratio[:, i - 1], 0.0)
            elif tai_one_way:
                step = np.where(tai_mask, np.maximum(lnratio[:, i - 1], 0.0), lnratio[:, i - 1])
            else:
                step = lnratio[:, i - 1]
            adj = np.clip(adj - adj_speed * step, -adj_max, adj_up)
            D_abs[:, i] = D_struct_abs[:, i] * np.exp(adj - adj0)
        lnratio[:, i] = np.log(D_abs[:, i] / S_fte[:, i])
        adj_t[:, i] = adj - adj0
        surv_fte = surv.sum(axis=1) * fte
        openings[:, i] = np.maximum(0.0, D_abs[:, i] - surv_fte) / np.maximum(ent * fte, 1.0)

        # ---- next residency match (year+1) reacts to the market signal observed `lag` years earlier
        m = year + 1
        if m > max(FILLED_HIST):
            idx_hi = np.clip(i + 1 - lag, 0, i)
            idx_lo = np.clip(idx_hi - 2, 0, i)
            xbar = (lnratio[rows, idx_hi] + lnratio[rows, idx_lo] + lnratio[rows, (idx_hi + idx_lo) // 2]) / 3
            xbar = np.clip(xbar, -0.7, 0.4)
            growing = xbar >= 0
            trend_level = np.minimum(trend_level * (1 + slot_g * growing), GME_CAP * POSITIONS_2026)
            trend = trend_level
            g_eff = np.where(xbar < 0, gamma, 0.3 * gamma)
            target = np.minimum(trend * np.exp(g_eff * xbar), GME_CAP * POSITIONS_2026)
            grown = np.minimum(positions * (1 + slot_g * growing), GME_CAP * POSITIONS_2026)
            positions = grown + 0.35 * (target - grown)
            vis = np.clip((1 - 1 / P[:, i]) / 0.3, 0, 1)  # visible AI labour-saving deters applicants
            fill = np.clip(FILL_2026 * np.exp(kappa_f * np.minimum(xbar, 0)) - fear * vis, 0.4, 0.99)
            filled[m] = positions * fill
            if m - 2026 < T:
                pos_t[:, m - 2026] = positions
                fill_t[:, m - 2026] = fill
    pos_t[:, 0], fill_t[:, 0] = POSITIONS_2026, FILL_2026

    S_idx = S_fte / S_fte[:, :1]
    R = S_fte / D_abs
    return dict(S=S_idx, R=R, head=head, entrants=entrants_t, openings=openings, positions=pos_t,
                fill=fill_t, D_abs=D_abs, S_fte=S_fte, adj=adj_t)
