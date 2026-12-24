# Radiology 2066: a probabilistic forecast of the U.S. radiologist workforce

**Will AI shrink the job market for radiologists?** This repository contains a Monte Carlo model of U.S.
diagnostic-radiology demand and supply from 2026 to 2066, an interactive website, and a long technical report with
AMA-style citations. It is written for anyone considering, training in, or practicing radiology.

* **Interactive site:** <https://ethanuser.github.io/radiology/>
* **Full report:** [`REPORT.md`](REPORT.md) (also rendered at <https://ethanuser.github.io/radiology/report.html>)
* **Model code:** [`model/`](model/), **results:** [`outputs/`](outputs/), **figures:** [`figures/`](figures/)

![Demand vs supply fan chart](figures/fig01_demand_supply.png)

## What the model does

Six components are modeled separately, each with explicit probability distributions, and propagated through 40,000
correlated Monte Carlo simulations (of which about half survive conditioning on events to date, such as an FDA-authorized autonomous read before
October 2026):

1. **Baseline imaging demand**: population growth and aging (Christensen et al, JACR 2025, adjusted to CBO 2026
   demographics), per-capita utilization trends, and growing work per exam.
2. **AI productivity**: a task-based model following Langlotz (2025) and Acemoglu & Restrepo. Interpretation,
   measurement/drafting, consultation, administration and procedural work each have their own AI ceiling, capability curve
   and adoption curve. AI also creates new oversight work.
3. **Jevons/rebound effects**: cheaper interpretation (price elasticity × professional-fee share), faster turnaround, scanner
   throughput and latent demand, new applications and screening, incidental follow-up and new radiologist tasks. These are
   offset by AI utilization management and scope shift, and capped by scanner/technologist capacity.
4. **Regulation and adoption**: for four tiers of exam difficulty, the chain technical capability → clinical validation → FDA
   authorization → liability/reimbursement acceptance → hospital adoption → labor substitution. A shortage speeds adoption.
5. **Radiologist supply**: a cohort model of the pooled radiologist workforce. Entrants are filled DR positions one for one, which
   respond to the market with a lag, plus integrated IR and nuclear-medicine positions; the 2023 age structure and exit hazard are
   fitted to measured headcount growth, exit rates and Christensen et al's projection (+25.7% by 2055 with flat residency).
6. **Market adjustment** (added in v1.6): when supply and demand drift apart, work shifts between radiologists and other
   clinicians, closing part of the gap each year up to a limit. Since v1.8 its
   speed and limits, today's balance and the pay response are fitted to 33 measurements of radiology's job market since 1995
   ([`data/market_indicators.csv`](data/market_indicators.csv)).

The inputs are correlated through three latent factors (AI progress, regulatory friction, appetite for imaging) and four
AI-progress regimes (stall / trend / fast / transformative, weighted 26/40/13/21 from the Longitudinal Expert AI Panel's
latest wave, [`data/ai_forecasts.csv`](data/ai_forecasts.csv)). Hospital adoption timing is fitted to four past imaging and
health-IT technologies ([`data/diffusion.csv`](data/diffusion.csv)). Every parameter is graded **A**nchored
(data plus judgment) or **S**ubjective; none is purely empirical. See [`model/params.py`](model/params.py) and [`outputs/parameters.md`](outputs/parameters.md).

**Data and validation.** [`data/`](data/) holds every measured series the model is fitted to, one row per number, with its source
and how it was read ([`data/README.md`](data/README.md)). [`model/market_fit.py`](model/market_fit.py) fits radiology's job market
from 1995 to 2026 to those measurements by MCMC, linking each to the unobserved imbalance with a stated equation (a Beveridge
curve for job listings per seeker, desired workload directly, a matching function for hires), and tests the model by refitting
at 2002, 2007, 2012 and 2016 and scoring its forecasts of later measurements against naive baselines (report §6.3).
[`model/calibrate.py`](model/calibrate.py) turns the fits into [`model/calibration.json`](model/calibration.json), which the
forecast reads. [`model/backtest.py`](model/backtest.py) scores a simplified
version of the method, run from 2016 base-year data published in 2017, against 2025 outcomes for software developers, interpreters and translators, and medical
transcriptionists (report §6.2); the BLS-plus-trend average beat it. [`model/labor.py`](model/labor.py) turns supply ÷ demand
into a pay and hiring readout calibrated on radiology's pay history (report §9.2). [`model/robustness.py`](model/robustness.py)
re-runs the forecast under alternative priors and model structures (report §8.4).

**Medicare claims check (v2.1).** [`model/claims.py`](model/claims.py) tests two of the inputs that matter most, imaging growth and the
market adjustment, against Medicare's procedure summaries for 2010–2025 ([`data/claims/`](data/claims/README.md)). They support the
growth assumption and suggest a slower market than the main fit. The main forecast is unchanged; the claims-based versions are reported
as alternatives (report §6.4).

## Headline results

<!-- RESULTS:START -->
| | 2030 | 2035 | 2045 | 2055 | 2066 |
|---|---|---|---|---|---|
| FTE demand, median (P10–P90), 2026 demand = 1 | 1.01 (0.93–1.07) | 1.00 (0.79–1.11) | 1.11 (0.71–1.27) | 1.17 (0.64–1.43) | 1.23 (0.64–1.63) |
| FTE supply, median, 2026 demand = 1 | 0.97 | 1.02 | 1.13 | 1.19 | 1.24 |
| Supply ÷ demand, median (2026 ≈ 0.94) | 0.96 | 1.02 | 1.02 | 1.03 | 1.02 |
| AI productivity, median | 1.06× | 1.21× | 1.36× | 1.43× | 1.50× |
| AI-first / autonomous share, median | 0% | 1% | 7% | 18% | 35% |
| P(demand < 2026), after the market adjustment | 43% | 48% | 26% | 26% | 26% |
| P(workload < 2026) before the market adjustment | 25% | 39% | 36% | 36% | 36% |
| P(demand < 50% of 2026) | 0% | <1% | 2% | 4% | 5% |
| **P(meaningful oversupply, S/D > 1.10)** | **4%** | **23%** | **28%** | **30%** | **30%** |
| P(meaningful oversupply), stall, trend and fast AI only | <1% | 5% | 12% | 15% | 17% |
| P(surplus of 10%+ before the market adjustment) | 4% | 25% | 40% | 45% | 47% |
| P(true Jevons paradox) | 12% | 2% | 4% | 4% | 3% |

*Numbers from the default run (`python run_model.py`, seed 20261007), regenerated by `tools/build_docs.py`.*

**In one paragraph:** these are shares of simulated futures under the model's assumptions, not measured odds. Today's shortage most likely eases into rough balance by the mid-2030s. Meaningful oversupply occurs in 23% of futures in 2035, 28% in 2045 and 30% in 2055. Most of it comes from one input: a transformative-AI branch weighted 21%, the probability a standing expert panel gives to rapid AI progress by 2030, in which 90% of futures are oversupplied in 2045, against 12% of the rest. A meaningful shortage is 10% likely in 2045. The market's response is fitted to 33 measurements of radiology's job market since 1995 (job listings per seeker, desired workload, job ads, hires and pay): refitted at four past dates, a market adjustment forecast later measurements better than accounting alone (log score −1.59 vs −2.08), but neither beat assuming a balanced market (−1.39). If the market absorbed shortages but not surpluses, the 2045 figure would be 46%. With the AI Futures Project's view of AI progress it is 59%, with mid-2025 superforecasters' 23%; across all tested alternatives 15% to 67% (report §4.6, §6.3, §8.4).
<!-- RESULTS:END -->

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt   # exact versions of the release (requirements.txt: minimums)
python -m model.calibrate    # only after changing data/: refit the market, adoption and AI-regime inputs (~2.5 min)
python -m model.claims       # only after changing data/claims/ or the market fit: refit the claims-based alternatives (~3 min)
python run_model.py          # simulation, sensitivity, robustness and backtests -> outputs/, figures/, docs/data/  (~20 min)
python tools/make_figures.py # redraw only the figures from the last run (seconds)
python -m pytest             # calibration, accounting-identity, copula and reference tests
python tools/build_docs.py   # regenerate REPORT.md, docs/report.html and the numbers in this README
```

To view the site locally: `python -m http.server --directory docs` and open <http://localhost:8000>.

## Repository layout

```
model/
  params.py        every uncertain input: distribution, evidence grade, sources, factor loadings
  sampling.py      structured Gaussian-copula Monte Carlo sampler
  simulate.py      demand, AI task model, regulatory pipeline, Jevons channels, supply cohorts
  analysis.py      summary tables, Jevons accounting, η² and tornado sensitivity, signposts
  history.py       growth drivers of radiology's job market 1995-2026 and the supply check
  market_fit.py    job market 1995-2026 fitted to measured indicators (MCMC); rolling-origin backtest
  diffusion.py     hospital adoption timing fitted to four past imaging and health-IT technologies
  calibrate.py     writes calibration.json (market posterior, adoption timing, AI-regime weights) from data/
  claims.py        Medicare claims check: imaging growth, work moving between specialties, room to absorb a surplus
  labor.py         pay and hiring readout, with the pay response from the market fit
  backtest.py      2016 → 2025 hindcast of the method for three other occupations vs BLS projections and trends
  plots.py         report figures (matplotlib)
  export_web.py    JSON for the website
  references.py    bibliography (AMA style) and what each source supports
  passages.json    deep links that open sources at the supporting sentence (tools/make_passages.py)
data/              measured inputs (CSV, one row per number, with sources) and their README
report/REPORT.src.md   report source with {{placeholders}} filled from model outputs
tools/build_claims.py  rebuilds data/claims/ from public CMS and AHRQ files (downloads about 19 GB)
tools/build_docs.py    builds REPORT.md + docs/report.html, numbers citations by first appearance
docs/              GitHub Pages site (D3; data in docs/data/)
outputs/           CSV/JSON results;  figures/  PNG figures;  tests/  pytest suite
```

## Caveats

This is a forecasting exercise, not career, financial or medical advice. Long-range probabilities are coarse, and many inputs
are explicit judgment calls (graded **S**). The model, code and prose were drafted with an AI assistant (Claude, Anthropic)
from the public sources cited in [`REPORT.md`](REPORT.md#references) and should be read critically. Corrections and
alternative parameter choices are welcome: change [`model/params.py`](model/params.py) and re-run.

Code: MIT License. Text and figures: CC BY 4.0.
