"""Radiology's job market, 1995-2026, fitted to measured indicators; and a rolling-origin backtest.

Replaces v1.6's eight judgment-coded "episode bands" with the numbers the sources report (data/market_indicators.csv).

State. x(t) = ln(demand / supply) for radiologist FTEs (+ = shortage). It evolves by the same accounting and market
adjustment as the forecast (model/simulate.py):
    ln R*(t) = ln R*(t-1) + supply growth + capacity per radiologist - demographics - work per person,
    A(t)     = clip(A(t-1) + lam ln R(t-1), -b, b),          ln R(t) = ln R*(t) - A(t),   x = -ln R.
The growth rates are the era ranges of model/history.py (published series), now estimated jointly with everything else.

Measurements. Every indicator is linked to x by one equation with a stated basis:
* Job listings per job seeker (ACR placement service). A Beveridge curve: vacancies V and job seekers U, as shares of the
  workforce, satisfy V - U = x (excess demand) and V U = f^2 (constant matching efficiency), so
      ln(V/U) = 2 asinh(x / 2f),
  where f is the vacancy (= seeker) rate when the market is balanced. One parameter, f.
* Desired workload (ACR surveys: how much more or less work radiologists want if income moves in proportion). Measures
  ln(supply/demand) directly, in FTE units. These two surveys (2003 and 2007) fix the scale, and with it f.
* Job advertisements in AJR and Radiology (1998-2002): proportional to vacancies, ln ads = a + ln(V/f) + ln(workforce).
* Hires per graduate (ACR workforce surveys, 2011-2018): a new graduate's job-finding rate rises with tightness with
  elasticity 0.5 (the standard matching-function estimate), ln(hires/1,200) = c + 0.5 ln(V/U).
* Relative pay growth (radiologists minus other physicians, single years): beta x(t-1), as in model/labor.py.
Each has a stated measurement error. Nothing is coded by hand into a band.

Inference. Affine-invariant ensemble MCMC (Goodman and Weare 2010) over 26 parameters.

Backtest. From 2002, 2007, 2012 and 2016, refit on the indicators known by then, forecast with the method's rules (driver
trends extrapolated as in the main model, adjustment continued), and score every later measurement by its log predictive
density. The same is done with no adjustment, with persistence (a random walk from the last state) and with "always
balanced", all sharing the same measurement equations.
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from scipy.special import log_ndtr

from .history import DRIVERS, HALF_LIFE, SD_G0, SD_GINF, SD_PROD, YH

DATA = Path(__file__).resolve().parents[1] / "data"
T = len(YH)
GRADUATES = 1200.0     # residents finishing training each year, as stated in the 2012-2014 ACR surveys
MATCH_ELASTICITY = 0.5  # job-finding rate vs tightness (Petrongolo and Pissarides 2001)
WIDTH = 1.5             # spread multiplier of the forecasting rule (the main model's choice since v1.6)
ORIGINS = (2002, 2007, 2012, 2016)
HORIZON = 16

# ------------------------------------------------------------------------------------------------ parameters
# name, prior kind, prior args
CORE = [
    ("r1995", "uniform", (0.95, 1.30)),     # supply / demand in 1995 (a surplus is documented; size unknown)
    ("lam", "uniform", (0.0, 0.8)),         # adjustment speed, share of the gap closed per year
    ("b", "uniform", (0.0, 0.5)),           # adjustment limit (log units)
    ("log_f", "normal", (np.log(0.05), 0.5)),  # balanced vacancy rate: ~9%/yr search inflow x 0.3-1 yr duration
    ("c_hire", "normal", (0.2, 0.5)),       # hires per graduate at balance (log); weakly informed
    ("a_ads", "normal", (np.log(2500), 1.0)),  # advertisements at balance in 1998 (log)
    ("log_beta", "normal", (0.0, 0.75)),    # pay response to imbalance
]
# Surplus-side limit (asymmetric fit): at most all imaging that non-radiologists read moves to radiologists. In Medicare,
# non-radiologists did 79,942 and radiologists 215,652 noninvasive diagnostic imaging studies per 100,000 beneficiaries in
# 1993, and 100,059 vs 207,270 in 1999 (Levin et al 2003): about half as many, so radiologists' work could rise by at most
# about 50%, ln(1.5) = 0.41, even if every such study moved to them.
B_UP_MAX = float(np.log(1.5))
ERAS = [(k, a, b_, lo, hi) for k, eras in DRIVERS.items() for a, b_, lo, hi in eras]
NAMES = [c[0] for c in CORE] + [f"{k}_{a}_{b_}" for k, a, b_, _, _ in ERAS]
IDX = {n: i for i, n in enumerate(NAMES)}
D = len(NAMES)


def _pub_year(key: str) -> int:
    """Year a source was published (model/references.py)."""
    from .references import REFERENCES
    r = REFERENCES[key]
    if r.get("year"):
        return int(r["year"])
    for f in ("published", "posted", "updated"):
        if r.get(f):
            return int(str(r[f])[-4:])
    raise ValueError(f"no publication year for {key}")


def load_indicators(path: Path = DATA / "market_indicators.csv") -> list[dict]:
    """Rows of data/market_indicators.csv. `available` is the first year the number could have been known: the
    earliest publication year among its sources (a 2005 paper's statement about 1997 was not available in 2002)."""
    rows = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            rows.append(dict(series=r["series"], year=int(r["year"]), year_end=int(r["year_end"]), value=float(r["value"]),
                             sd=float(r["sd"]), kind=r["kind"], source=r["source"], note=r["note"],
                             available=min(_pub_year(k) for k in r["source"].split(";"))))
    return rows


def log_prior(P: np.ndarray, fixed: dict | None = None) -> np.ndarray:
    lp = np.zeros(len(P))
    for i, (n, kind, args) in enumerate(CORE):
        if fixed and n in fixed:
            continue
        v = P[:, i]
        if kind == "uniform":
            lp = np.where((v < args[0]) | (v > args[1]), -np.inf, lp)
        else:
            lp = lp - 0.5 * ((v - args[0]) / args[1]) ** 2
    for j, (_, _, _, lo, hi) in enumerate(ERAS):
        v = P[:, len(CORE) + j]
        lp = np.where((v < lo) | (v > hi), -np.inf, lp)
    return lp


def draw_prior(n: int, rng) -> np.ndarray:
    P = np.empty((n, D))
    for i, (_, kind, args) in enumerate(CORE):
        P[:, i] = rng.uniform(*args, n) if kind == "uniform" else rng.normal(*args, n)
    for j, (_, _, _, lo, hi) in enumerate(ERAS):
        P[:, len(CORE) + j] = rng.uniform(lo, hi, n)
    return P


def rates(P: np.ndarray) -> dict:
    """Annual growth (fraction) per driver; year t's rate applies from t-1 to t."""
    out = {k: np.zeros((len(P), T)) for k in DRIVERS}
    for j, (k, a, b_, _, _) in enumerate(ERAS):
        out[k][:, (YH >= a) & (YH <= b_)] = P[:, len(CORE) + j][:, None] / 100
    return out


def paths(P: np.ndarray, b_up: np.ndarray | None = None) -> dict:
    """ln R (supply / demand), the adjustment A and ln(workforce) for 1995-2026. b_up: separate surplus-side limit."""
    r = rates(P)
    g = r["supply"] + r["prod"] - r["demo"] - r["work"]
    lam, b = P[:, IDX["lam"]], P[:, IDX["b"]]
    up = b if b_up is None else b_up
    lnR = np.zeros((len(P), T))
    A = np.zeros((len(P), T))
    lnR[:, 0] = np.log(P[:, IDX["r1995"]])
    star = lnR[:, 0].copy()
    a = np.zeros(len(P))
    for j in range(1, T):
        a = np.clip(a + lam * lnR[:, j - 1], -b, up)
        star = star + g[:, j]
        lnR[:, j] = star - a
        A[:, j] = a
    lnS = np.cumsum(r["supply"], axis=1)
    return dict(lnR=lnR, A=A, lnS=lnS, rates=r)


def log_tightness(x, f):
    """ln(vacancies / seekers) on a Beveridge curve V U = f^2 with V - U = x."""
    return 2.0 * np.arcsinh(x / (2.0 * f))


def predict(obs: dict, lnR: np.ndarray, lnS: np.ndarray, P: np.ndarray) -> np.ndarray:
    """Model value of one indicator observation for each parameter row (in the units of its likelihood)."""
    x = -lnR
    f = np.exp(P[:, IDX["log_f"]])
    j = obs["year"] - YH[0]
    s = obs["series"]
    if s == "listings_per_seeker":
        if obs["kind"] == "min":
            j1 = obs["year_end"] - YH[0]
            return log_tightness(x[:, j:j1 + 1], f[:, None]).min(axis=1)
        return log_tightness(x[:, j], f)
    if s == "desired_workload":
        return lnR[:, j]
    if s == "job_ads":
        v = (x[:, j] + np.sqrt(x[:, j] ** 2 + 4 * f ** 2)) / (2 * f)
        return P[:, IDX["a_ads"]] + np.log(v) + lnS[:, j] - lnS[:, 1998 - YH[0]]
    if s == "hires_per_graduate":
        return P[:, IDX["c_hire"]] + MATCH_ELASTICITY * log_tightness(x[:, j], f)
    if s == "relative_pay_growth":
        return np.exp(P[:, IDX["log_beta"]]) * x[:, j - 1] * 100
    raise ValueError(s)


def observed(obs: dict) -> float:
    s = obs["series"]
    if s in ("listings_per_seeker", "job_ads"):
        return float(np.log(obs["value"]))
    if s == "hires_per_graduate":
        return float(np.log(obs["value"] / GRADUATES))
    return obs["value"]


def obs_loglik(obs: dict, pred: np.ndarray) -> np.ndarray:
    y, sd = observed(obs), obs["sd"]
    if obs["kind"] == "upper":
        return log_ndtr((y - pred) / sd)
    if obs["kind"] == "lower":
        return log_ndtr((pred - y) / sd)
    return -0.5 * ((y - pred) / sd) ** 2 - np.log(sd * np.sqrt(2 * np.pi))


def make_logpost(obs: list[dict], fixed: dict | None = None, asym: bool = False):
    """Log posterior over the free parameters. fixed: {name: value}. asym: an extra last column is the surplus-side limit."""
    free = [i for i, n in enumerate(NAMES) if not (fixed and n in fixed)]

    def full(Q):
        P = np.empty((len(Q), D))
        P[:, free] = Q[:, :len(free)]
        for n, v in (fixed or {}).items():
            P[:, IDX[n]] = v
        return P

    def logpost(Q):
        P = full(Q)
        lp = log_prior(P, fixed)
        b_up = None
        if asym:
            b_up = Q[:, -1]
            lp = np.where((b_up < 0) | (b_up > B_UP_MAX), -np.inf, lp)
        ok = np.isfinite(lp)
        if not ok.any():
            return lp
        pa = paths(P[ok], None if b_up is None else b_up[ok])
        ll = np.zeros(ok.sum())
        for o in obs:
            ll += obs_loglik(o, predict(o, pa["lnR"], pa["lnS"], P[ok]))
        lp[ok] += ll
        return lp

    return logpost, free, full


def ensemble(logpost, x0: np.ndarray, steps: int, rng, a: float = 2.0, burn: int = 0,
             thin: int = 1) -> tuple[np.ndarray, np.ndarray, float]:
    """Affine-invariant stretch-move ensemble sampler. Returns the kept chain (every `thin`-th step after `burn`;
    shape kept x walkers x dim), its log posteriors, and the acceptance rate over all steps."""
    x = x0.copy()
    W, d = x.shape
    lp = logpost(x)
    keep = max(0, (steps - burn) // thin)
    chain = np.empty((keep, W, d))
    lps = np.empty((keep, W))
    half = W // 2
    acc_n = 0
    for s in range(steps):
        for lo, hi, clo, chi in ((0, half, half, W), (half, W, 0, half)):
            n = hi - lo
            z = ((a - 1) * rng.random(n) + 1) ** 2 / a
            c = x[clo:chi][rng.integers(0, chi - clo, n)]
            prop = c + z[:, None] * (x[lo:hi] - c)
            lpp = logpost(prop)
            accept = np.log(rng.random(n)) < (d - 1) * np.log(z) + lpp - lp[lo:hi]
            x[lo:hi][accept] = prop[accept]
            lp[lo:hi][accept] = lpp[accept]
            acc_n += accept.sum()
        if s >= burn and (s - burn) % thin == thin - 1 and (s - burn) // thin < keep:
            chain[(s - burn) // thin] = x
            lps[(s - burn) // thin] = lp
    return chain, lps, acc_n / (steps * W)


def split_rhat(chains: np.ndarray) -> float:
    """Rank-normalized split R-hat (Vehtari et al 2021) for chains shaped (n_chains, n_draws). Each chain is split
    in half over time, so drift within a chain shows up as well as disagreement between chains."""
    from scipy.stats import norm, rankdata
    m, n = chains.shape
    h = n // 2
    c = np.concatenate([chains[:, :h], chains[:, h:2 * h]])
    z = norm.ppf((rankdata(c, method="average").reshape(c.shape) - 0.375) / (c.size + 0.25))

    def rhat(x):
        w = x.var(axis=1, ddof=1).mean()
        b = x.shape[1] * x.mean(axis=1).var(ddof=1)
        return float(np.sqrt(((x.shape[1] - 1) / x.shape[1] * w + b / x.shape[1]) / w))

    folded = np.abs(c - np.median(c))
    zf = norm.ppf((rankdata(folded, method="average").reshape(c.shape) - 0.375) / (c.size + 0.25))
    return max(rhat(z), rhat(zf))  # bulk (location) and folded (scale) versions


def fit(obs: list[dict], fixed: dict | None = None, asym: bool = False, walkers: int = 120, burn: int = 20000,
        keep: int = 30000, thin: int = 60, seed: int = 1995, ensembles: int = 4) -> dict:
    """Posterior sample (rows: draws) of all parameters, with fixed ones filled in.

    `ensembles` independently started ensembles are run and pooled. The sampler mixes slowly (acceptance ~8%; the
    ensemble mean of the adjustment speed has an autocorrelation time of a few thousand steps and drifts for about
    20,000 steps from its start), hence the long burn-in. Convergence is judged by rank-normalized split R-hat across
    the ensembles (each ensemble's draws in time order form one chain), for every parameter the forecast uses and for
    today's balance and adjustment state; `mcse` gives the Monte Carlo error of each posterior median from the spread
    of the ensembles' medians."""
    logpost, free, full = make_logpost(obs, fixed, asym)
    runs = []
    for e in range(ensembles):
        rng = np.random.default_rng(seed + 7919 * e)
        cand = draw_prior(60_000, rng)[:, free]
        if asym:
            cand = np.hstack([cand, rng.uniform(0, B_UP_MAX, (len(cand), 1))])
        lp = logpost(cand)
        top = np.argsort(lp)[::-1][:2000]
        x0 = cand[rng.choice(top, walkers, replace=False)]
        chain, lps, acc = ensemble(logpost, x0, burn + keep, rng, burn=burn, thin=thin)
        runs.append((chain, lps, acc))
    Q = np.concatenate([c.reshape(-1, c.shape[2]) for c, _, _ in runs])
    post = full(Q)
    out = dict(P=post, lp=np.concatenate([l.ravel() for _, l, _ in runs]), acc=float(np.mean([a for _, _, a in runs])),
               fixed=fixed or {}, ensembles=ensembles, steps=burn + keep, burn=burn)
    if asym:
        out["b_up"] = Q[:, -1]
    # per-ensemble chains of each monitored quantity, draws in time order (kept steps x walkers, flattened)
    per = {}
    for n in ("lam", "b", "log_f", "log_beta", "r1995"):
        if n not in (fixed or {}):
            per[n] = [c[:, :, free.index(IDX[n])].ravel() for c, _, _ in runs]
    if asym:
        per["b_up"] = [c[:, :, -1].ravel() for c, _, _ in runs]
    derived = [paths(full(c.reshape(-1, c.shape[2])), c.reshape(-1, c.shape[2])[:, -1] if asym else None)
               for c, _, _ in runs]
    per["ratio2026"] = [np.exp(d["lnR"][:, -1]) for d in derived]
    per["adj2026"] = [d["A"][:, -1] for d in derived]
    if ensembles > 1:
        out["rhat"] = {n: split_rhat(np.vstack(v)) for n, v in per.items()}
        out["mcse"] = {n: float(np.std([np.median(x) for x in v], ddof=1) / np.sqrt(ensembles)) for n, v in per.items()}
    else:
        out["rhat"], out["mcse"] = {}, {}
    return out


def _q(v, qs=(10, 50, 90)):
    return {f"p{q}": float(np.percentile(v, q)) for q in qs}


# ------------------------------------------------------------------------------------------------ forecasting rule
def _trailing(r: dict, k: str, t0: int, span: int = 5) -> np.ndarray:
    j = t0 - YH[0]
    return r[k][:, j - span + 1:j + 1].mean(axis=1) * 100


def _longrun(r: dict, k: str, t0: int) -> np.ndarray:
    return r[k][:, 1:t0 - YH[0] + 1].mean(axis=1) * 100


def forecast_paths(post: dict, t0: int, method: str, rng, n: int = 2000, rule: str = "longrun") -> dict:
    """Paths of ln R and draws of the measurement parameters for t0..2026, as forecast at the end of year t0.
    rule: how a forecaster at t0 projects growth in work per person and capacity per radiologist:
      "trend"   the last five years' rate, decaying toward a third of it (v1.6's rule, the main model's through v1.7);
      "longrun" the average since 1995, held constant;
      "blend"   halfway between the two."""
    k = rng.choice(len(post["P"]), n)
    P = post["P"][k]
    up = post["b_up"][k] if post.get("b_up") is not None else None
    pa = paths(P, up)
    i0 = t0 - YH[0]
    yrs = YH[i0:]
    m = len(yrs)
    lnR = np.zeros((n, m))
    lnR[:, 0] = pa["lnR"][:, i0]
    if method in ("model", "noadj"):
        # demographics and headcount growth as a forecaster at t0 would project them: the fitted rates of the last
        # five years, held constant (not the realized ranges of later eras, which were not known at t0)
        g_tr, p_tr = _trailing(pa["rates"], "work", t0), _trailing(pa["rates"], "prod", t0)
        g_lr, p_lr = _longrun(pa["rates"], "work", t0), _longrun(pa["rates"], "prod", t0)
        if rule == "longrun":
            g_tr, p_tr = g_lr, p_lr
        elif rule == "blend":
            g_tr, p_tr = (g_tr + g_lr) / 2, (p_tr + p_lr) / 2
        dt = (yrs - t0).astype(float)[None, :]
        g0 = rng.normal(g_tr, SD_G0 * WIDTH)[:, None]
        ginf = rng.normal(g_tr if rule == "longrun" else g_tr / 3, SD_GINF * WIDTH)[:, None]
        hl = rng.uniform(*HALF_LIFE, n)[:, None]
        work = (ginf + (g0 - ginf) * 2 ** (-dt / hl)) / 100
        prod = rng.normal(p_tr, SD_PROD * WIDTH)[:, None] / 100
        sup = _trailing(pa["rates"], "supply", t0)[:, None] / 100
        demo = _trailing(pa["rates"], "demo", t0)[:, None] / 100
        g = sup + prod - demo - work
        lam, b = P[:, IDX["lam"]], P[:, IDX["b"]]
        bu = b if up is None else up
        a = pa["A"][:, i0].copy()
        star = lnR[:, 0] + a
        for j in range(1, m):
            a = np.clip(a + lam * lnR[:, j - 1], -b, bu)
            star = star + g[:, j]
            lnR[:, j] = star - a
    else:
        # baselines get their spread from the reconstruction up to t0 (in-sample), not from later years
        mean_path = np.median(pa["lnR"][:, :i0 + 1], axis=0)
        if method == "persistence":
            sig = max(np.std(np.diff(mean_path)), 0.005)
            steps = rng.normal(0, sig, (n, m))
            steps[:, 0] = 0
            lnR = lnR[:, :1] + np.cumsum(steps, axis=1)
        elif method == "balanced":
            s = max(np.std(mean_path), 0.01)
            lnR = rng.normal(0, s, (n, m))
            lnR[:, 0] = pa["lnR"][:, i0]
    full = np.concatenate([pa["lnR"][:, :i0], lnR], axis=1)  # known history before t0, forecast after
    return dict(P=P, lnR=full, lnS=np.cumsum(rates(P)["supply"], axis=1))


def score(fc: dict, obs: list[dict]) -> list[float]:
    """Log predictive density of each observation: log of the mean likelihood over forecast draws."""
    out = []
    for o in obs:
        ll = obs_loglik(o, predict(o, fc["lnR"], fc["lnS"], fc["P"]))
        mx = ll.max()
        out.append(float(mx + np.log(np.mean(np.exp(ll - mx)))))
    return out


def backtest(obs: list[dict], fits: dict | None = None, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    rows = []
    for t0 in ORIGINS:
        known = [o for o in obs if o["year_end"] <= t0 and o["available"] <= t0]  # published by t0
        later = [o for o in obs if t0 < o["year"] <= min(t0 + HORIZON, 2025)]
        post = fit(known, asym=True, seed=seed + t0, ensembles=2, keep=20000)
        post0 = fit(known, fixed={"lam": 0.0, "b": 0.0}, seed=seed + t0, ensembles=2, keep=20000)
        for method, p, rule in (("model", post, "longrun"), ("model_trend", post, "trend"), ("model_blend", post, "blend"),
                                ("noadj", post0, "longrun"), ("noadj_trend", post0, "trend"),
                                ("persistence", post, None), ("balanced", post, None)):
            kind = method.split("_")[0]
            fc = forecast_paths(p, t0, "model" if kind in ("model", "noadj") else kind, rng, rule=rule or "longrun")
            for o, s in zip(later, score(fc, later)):
                rows.append(dict(origin=t0, method=method, series=o["series"], year=o["year"], logscore=s))
        rows.append(dict(origin=t0, method="_fit", lam=_q(post["P"][:, IDX["lam"]]), b=_q(post["P"][:, IDX["b"]])))
    sc = [r for r in rows if r["method"] != "_fit"]
    methods = ("model", "model_trend", "model_blend", "noadj", "noadj_trend", "persistence", "balanced")
    summary = {m: float(np.mean([r["logscore"] for r in sc if r["method"] == m])) for m in methods}
    by_origin = {str(t0): {m: float(np.mean([r["logscore"] for r in sc if r["method"] == m and r["origin"] == t0]))
                           for m in methods} for t0 in ORIGINS}
    by_series = {s: {m: float(np.mean([r["logscore"] for r in sc if r["method"] == m and r["series"] == s])) for m in methods}
                 for s in sorted({r["series"] for r in sc})}
    n_obs = {str(t0): sum(1 for r in sc if r["origin"] == t0 and r["method"] == "model") for t0 in ORIGINS}
    n_known = {str(t0): sum(1 for o in obs if o["year_end"] <= t0 and o["available"] <= t0) for t0 in ORIGINS}
    unique_targets = len({(r["series"], r["year"]) for r in sc if r["method"] == "model"})
    # paired differences (same origin and target), the comparison the means summarize
    def paired(a, b):
        ka = {(r["origin"], r["series"], r["year"]): r["logscore"] for r in sc if r["method"] == a}
        kb = {(r["origin"], r["series"], r["year"]): r["logscore"] for r in sc if r["method"] == b}
        d = np.array([ka[k] - kb[k] for k in ka if k in kb])
        return dict(mean=float(d.mean()), share_better=float((d > 0).mean()), n=int(len(d)))
    pairs = {f"model_vs_{m}": paired("model", m) for m in ("noadj", "persistence", "balanced")}
    fits_ = {str(r["origin"]): {"lam": r["lam"], "b": r["b"]} for r in rows if r["method"] == "_fit"}
    return dict(summary=summary, by_origin=by_origin, by_series=by_series, n_obs=n_obs, n_known=n_known,
                unique_targets=unique_targets, paired=pairs, fits=fits_, horizon=HORIZON, origins=list(ORIGINS))


# ------------------------------------------------------------------------------------------------ main entry
def implied_points(post: dict, obs: list[dict]) -> list[dict]:
    """Each measurement converted to supply ÷ demand with the fitted measurement parameters (posterior medians), for charts.
    Conversion uncertainty is not shown."""
    P = post["P"]
    f = float(np.median(np.exp(P[:, IDX["log_f"]])))
    c = float(np.median(P[:, IDX["c_hire"]]))
    a = float(np.median(P[:, IDX["a_ads"]]))
    beta = float(np.median(np.exp(P[:, IDX["log_beta"]])))
    lnS = np.median(paths(P, post.get("b_up"))["lnS"], axis=0)
    x_of_theta = lambda lt: 2 * f * np.sinh(lt / 2)  # noqa: E731
    out = []
    for o in obs:
        s, y = o["series"], observed(o)
        year = o["year"]
        if s == "listings_per_seeker":
            x = x_of_theta(y)
            if o["kind"] == "min":
                year = (o["year"] + o["year_end"]) / 2
        elif s == "desired_workload":
            x = -y
        elif s == "job_ads":
            v = np.exp(y - a - (lnS[o["year"] - YH[0]] - lnS[1998 - YH[0]]))
            x = f * (v - 1 / v)
        elif s == "hires_per_graduate":
            x = x_of_theta((y - c) / MATCH_ELASTICITY)
        elif s == "relative_pay_growth":
            x, year = y / 100 / beta, o["year"] - 1
        out.append(dict(series=s, year=year, R=float(np.exp(-x)), raw=o["value"], kind=o["kind"], source=o["source"]))
    return out


def _corr(a, b):
    """Correlation, or None (JSON null) when one side is constant (e.g. the no-adjustment fit)."""
    return None if np.std(a) == 0 or np.std(b) == 0 else float(np.corrcoef(a, b)[0, 1])


def summarize(post: dict, obs: list[dict]) -> dict:
    P = post["P"]
    pa = paths(P, post.get("b_up"))
    R = np.exp(pa["lnR"])
    q = np.percentile(R, [10, 50, 90], axis=0)
    fit_rows = []
    for o in obs:
        pr = predict(o, pa["lnR"], pa["lnS"], P)
        fit_rows.append(dict(series=o["series"], year=o["year"], kind=o["kind"], observed=observed(o), sd=o["sd"],
                             pred=_q(pr), z=float((observed(o) - np.median(pr)) / o["sd"])))
    # how well the fit reproduces the point measurements (bounds are censored: checked separately)
    pts = [r for r in fit_rows if r["kind"] == "obs"]
    bnds = [r for r in fit_rows if r["kind"] != "obs"]
    ok_bound = sum(1 for r in bnds if (r["kind"] in ("upper", "min") and r["pred"]["p50"] <= r["observed"] + r["sd"])
                   or (r["kind"] == "lower" and r["pred"]["p50"] >= r["observed"] - r["sd"]))
    fit_check = dict(points=len(pts), within1=sum(abs(r["z"]) <= 1 for r in pts), within2=sum(abs(r["z"]) <= 2 for r in pts),
                     bounds=len(bnds), bounds_ok=ok_bound,
                     by_series={k: dict(n=sum(r["series"] == k for r in pts),
                                        within1=sum(r["series"] == k and abs(r["z"]) <= 1 for r in pts),
                                        within2=sum(r["series"] == k and abs(r["z"]) <= 2 for r in pts))
                                for k in sorted({r["series"] for r in pts})})
    r = pa["rates"]
    work_2022 = r["work"][:, 2026 - YH[0]] * 100
    out = dict(
        n=len(P), acc=post["acc"], rhat=post["rhat"], mcse=post.get("mcse", {}),
        ensembles=post.get("ensembles"), steps=post.get("steps"), burn=post.get("burn"),
        lam=_q(P[:, IDX["lam"]]), b=_q(P[:, IDX["b"]]), f=_q(np.exp(P[:, IDX["log_f"]])),
        beta=_q(np.exp(P[:, IDX["log_beta"]])), c_hire=_q(P[:, IDX["c_hire"]]),
        r1995=_q(P[:, IDX["r1995"]]), ratio2026=_q(R[:, -1]), adj2026=_q(pa["A"][:, -1]),
        work_2022_2026=_q(work_2022),
        corr={"lam_b": _corr(P[:, IDX["lam"]], P[:, IDX["b"]]),
              "lam_r2026": _corr(P[:, IDX["lam"]], R[:, -1]),
              "b_r2026": _corr(P[:, IDX["b"]], R[:, -1])},
        bands={"p10": q[0].tolist(), "p50": q[1].tolist(), "p90": q[2].tolist()},
        years=YH.tolist(), fit=fit_rows, fit_check=fit_check,
        b_bins=[dict(lo=lo, hi=hi, weight=float(((P[:, IDX["b"]] >= lo) & (P[:, IDX["b"]] < hi)).mean()), prior=(hi - lo) / 0.5)
                for lo, hi in ((0, .05), (.05, .1), (.1, .2), (.2, .3), (.3, .4), (.4, .5))],
        lam_bins=[dict(lo=lo, hi=hi, weight=float(((P[:, IDX["lam"]] >= lo) & (P[:, IDX["lam"]] < hi)).mean()), prior=(hi - lo) / 0.8)
                  for lo, hi in ((0, .1), (.1, .2), (.2, .4), (.4, .6), (.6, .8))],
    )
    if post.get("b_up") is not None:
        out["b_up"] = _q(post["b_up"])
        bu = post["b_up"]
        out["b_up_bins"] = [dict(lo=lo, hi=hi, weight=float(((bu >= lo) & (bu < hi)).mean()), prior=(hi - lo) / B_UP_MAX)
                            for lo, hi in ((0, .05), (.05, .1), (.1, .2), (.2, .3), (.3, B_UP_MAX))]
        out["share_limit_binds"] = {"up": float((np.abs(pa["A"] - bu[:, None]) < 1e-9).any(1).mean()),
                                    "down": float((np.abs(pa["A"] + P[:, IDX["b"]][:, None]) < 1e-9).any(1).mean())}
    out["points"] = implied_points(post, obs)
    out["drivers"] = {f"{k}_{a}_{b_}": dict(driver=k, years=(a, b_), lo=lo, hi=hi, post=_q(P[:, len(CORE) + j]))
                      for j, (k, a, b_, lo, hi) in enumerate(ERAS)}
    return out


SERIES_LABELS = {
    "listings_per_seeker": "Job listings per job seeker (ACR placement service)",
    "desired_workload": "Desired workload change (ACR surveys)",
    "job_ads": "Job advertisements in AJR and Radiology",
    "hires_per_graduate": "Hires per graduate (ACR workforce surveys)",
    "relative_pay_growth": "Pay growth relative to other physicians",
}


def run(backtest_too: bool = True) -> dict:
    """main: the fit the forecast uses (separate shortage- and surplus-side limits, surplus side capped at ln 1.5);
    sym: one limit for both sides; noadj: no market adjustment."""
    obs = load_indicators()
    post = fit(obs, asym=True)
    sym = fit(obs)
    post0 = fit(obs, fixed={"lam": 0.0, "b": 0.0})
    out = dict(main=summarize(post, obs), sym=summarize(sym, obs), noadj=summarize(post0, obs),
               n_obs=len(obs), series={k: dict(label=v, n=sum(o["series"] == k for o in obs),
                                               years=[min(o["year"] for o in obs if o["series"] == k),
                                                      max(o["year_end"] for o in obs if o["series"] == k)])
                                       for k, v in SERIES_LABELS.items()},
               b_up_max=B_UP_MAX, graduates=GRADUATES, match_elasticity=MATCH_ELASTICITY)
    # leave one series out: how much each kind of measurement drives the fitted market behaviour
    out["leave_one_out"] = {}
    for k in SERIES_LABELS:
        po = fit([o for o in obs if o["series"] != k], asym=True, ensembles=2)
        pa = paths(po["P"], po["b_up"])
        out["leave_one_out"][k] = dict(lam=_q(po["P"][:, IDX["lam"]]), b=_q(po["P"][:, IDX["b"]]), b_up=_q(po["b_up"]),
                                       ratio2026=_q(np.exp(pa["lnR"][:, -1])), rhat_max=max(po["rhat"].values()))
    if backtest_too:
        out["backtest"] = backtest(obs)
    return out
