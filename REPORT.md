# Will AI Shrink the Radiology Job Market?
## A probabilistic forecast of the U.S. diagnostic-radiology workforce, 2026–2066

*For anyone considering, training in, or early in a career in diagnostic radiology. Version 2.1.0, December 2026.
Interactive version: <https://ethanuser.github.io/radiology/>. Code and data: this repository.*

> **How to read this document.** Every model result is produced by the Monte Carlo model in [`model/`](model/) and inserted by
> [`tools/build_docs.py`](tools/build_docs.py); re-running the model regenerates them. Figures quoted from the literature and the
> model's fixed constants are entered by hand from the cited sources. Superscript section marks
> (for example <sup>§4.3</sup>) link each claim to the method or evidence behind it, and numbered superscripts link to references.
> Each reference has ↩ links back to every place it is cited, and your browser's Back button returns you to where you were.
> The model and text were drafted with an AI assistant (Claude, Anthropic) from the cited sources, reviewed by two further AI systems
> (GPT 6.2 Astra, OpenAI; Gemini 4 Neon, Google; findings and responses in `audit/` and the version history), and should be read
> critically. This is a forecast, not career, financial or medical advice. The probabilities are conditional on the model's
> assumptions: read them as structured, model-based judgment (a scenario analysis with explicit weights), not as a calibrated
> statistical forecast. §8.4 shows how much they move under alternative assumptions and model structures.

---

## Summary

**Question.** Diagnostic radiology is the specialty most often named as a likely casualty of AI. For someone choosing the
specialty now, or already training in it, what will the market for radiologists' labor look like when they enter practice
and over the following decades? How much does AI change it?

**Approach.** We built a probabilistic model with five separately specified components: baseline imaging demand, task-level
AI productivity, the regulatory and adoption pipeline for autonomous AI, Jevons/rebound effects, and a cohort model of
radiologist supply with an endogenous residency response.<sup>[§4](#sec-model "Method / evidence for this claim")</sup> Its 66 uncertain inputs are drawn
from explicit probability distributions, correlated through three latent factors (AI progress, regulatory friction, appetite
for imaging), and propagated through 40,000 simulated futures, of which the 20,440 not already contradicted by
events are kept (§10).<sup>[§4.6](#sec-uncertainty "Method / evidence for this claim")</sup> Version 1.6 adds a market adjustment fitted to radiology's own job market since
1995. Version 1.8 fits the market's behavior to 33 measurements of that market (job listings per seeker,
radiologists' desired workload, job advertisements, hires and pay), times hospital adoption on four past imaging and health-IT
technologies, and takes the weights on AI-progress scenarios from a standing expert panel (§4.6, §4.7, §6.3).<sup>[§6.3](#sec-history "Method / evidence for this claim")</sup>
Each input is graded
**empirical** (E), **anchored** (A: an empirical anchor plus judgment) or **subjective** (S).<sup>[§5](#sec-params "Method / evidence for this claim")</sup>

**Headline results** (median with 10th–90th percentile range; indices relative to 2026):

| Metric | 2030 | 2035 | 2045 | 2055 | 2066 |
|---|---|---|---|---|---|
| **FTE demand** (2026 demand = 1): median (P10–P90) | 1.01 (0.93–1.07) | 1.00 (0.79–1.11) | 1.11 (0.71–1.27) | 1.17 (0.64–1.43) | 1.23 (0.64–1.63) |
|   FTE demand: P25–P75 | 0.97–1.04 | 0.93–1.06 | 0.99–1.18 | 0.99–1.29 | 0.98–1.42 |
| **FTE supply** (2026 demand = 1): median (P10–P90) | 0.97 (0.93–1.00) | 1.02 (0.97–1.05) | 1.13 (1.05–1.20) | 1.19 (1.00–1.34) | 1.24 (0.89–1.52) |
|   FTE supply: P25–P75 | 0.95–0.99 | 0.99–1.04 | 1.09–1.16 | 1.11–1.27 | 1.09–1.39 |
| **Supply ÷ demand** (2026 ≈ 0.94): median (P10–P90) | 0.96 (0.89–1.04) | 1.02 (0.91–1.27) | 1.02 (0.90–1.50) | 1.03 (0.90–1.57) | 1.02 (0.89–1.41) |
|   Supply ÷ demand: P25–P75 | 0.92–1.00 | 0.96–1.09 | 0.98–1.12 | 0.98–1.15 | 0.98–1.14 |
| **AI productivity** (work per radiologist-hour, 2026 = 1) | 1.06 (1.02–1.28) | 1.21 (1.08–1.99) | 1.36 (1.20–2.99) | 1.43 (1.26–3.96) | 1.50 (1.30–4.32) |
|   AI productivity: P25–P75 | 1.03–1.12 | 1.13–1.35 | 1.27–1.52 | 1.33–1.65 | 1.38–1.77 |
| **AI-first / autonomous share** of interpretive work | 0% (0%–1%) | 1% (0%–6%) | 7% (<1%–43%) | 18% (5%–88%) | 35% (10%–95%) |
|   AI-first share: P25–P75 | 0%–0% | 0%–4% | 4%–16% | 9%–40% | 17%–56% |
| P(demand < 2026 level), after the market adjustment | 43% | 48% | 26% | 26% | 26% |
|   P(workload < 2026 level) before the market adjustment | 25% | 39% | 36% | 36% | 36% |
| P(demand < 80% of 2026) | 1% | 10% | 14% | 16% | 17% |
| P(demand < 50% of 2026) | 0% | <1% | 2% | 4% | 5% |
| P(supply > demand) | 24% | 58% | 63% | 65% | 64% |
| **P(meaningful oversupply: S/D > 1.10)** | 4% | 23% | 28% | 30% | 30% |
|   P(meaningful oversupply), stall, trend and fast AI only | <1% | 5% | 12% | 15% | 17% |
|   P(surplus of 10%+ before the market adjustment) | 4% | 25% | 40% | 45% | 47% |
|   P(meaningful oversupply) if surpluses are not absorbed (§8.4) | 5% | 29% | 46% | 49% | 48% |
| P(severe oversupply: S/D > 1.25) | <1% | 11% | 17% | 19% | 17% |
| P(shortage worse than 10%: S/D < 0.90) | 13% | 8% | 10% | 10% | 11% |

*How to read the table.* **These are shares of simulated futures under this model's assumptions, not measured odds, and not
any one person's chance of unemployment.** Since v2.0 results come in two layers: the stall, trend and fast regimes
(79% of futures, renormalized), where the pipeline, fees and relative pay this model
holds as its setting stay coherent, and all futures including transformative AI, where they would not and other cognitive
specialties would be disrupted too. Two things drive them. First, the transformative-AI branch: it is
21% of futures (a 21% prior, the probability an expert panel gives
to rapid AI progress by 2030, less the futures already contradicted by events),
90% of them are oversupplied
in 2045 against 12% of the rest, so it supplies 66%
of the 2045 oversupply; holding the risks within and outside the branch fixed, the 2045 headline for a branch weight $w$ is
about 0.12 + 0.78$\,w$.
Second, the market adjustment: "FTE demand" is demand *after* it, so in a shortage it falls as work moves away from scarce
radiologists. That is why demand is below its 2026 level in 43% of futures in 2030, although
the underlying workload is below 2026 in only 25%; the first figure mostly records today's
shortage being relieved, not a shrinking job market. The pre-adjustment rows count workload and surpluses before the
adjustment. In 2030 the pre-adjustment surplus is slightly below the headline (3.5% vs 3.9%, both rounded to 4%) because by then the adjustment has shifted a median
3% of radiologist work away from radiologists, and that work has not yet returned.

**Key findings**

1. **Over the next decade today's shortage most likely eases into rough balance.** Radiologists who will practice in 2035
   have mostly already matched or started medical school, imaging keeps growing with an aging population, and the job market
   has historically corrected imbalances within a few years (§6.3). The median supply/demand ratio in 2035 is
   1.02 (below 1 means a shortage). Meaningful oversupply (more than 10% excess radiologist capacity) has
   probability 23% in 2035 and a meaningful shortage 8%; most of the
   oversupply risk sits in a "transformative AI" branch, weighted 21% from an expert panel's
   probability of rapid AI progress by 2030 (§4.6), and outside it the risk is
   5%. Much of the easing comes from the assumed market adjustment, which by 2030 has shifted a
   median 3% of radiologist work to other physicians (§4.7); the
   workforce projections that see a lasting shortage leave this out.<sup>[§7.2](#sec-balance "Method / evidence for this claim")</sup><sup>[§7.5](#sec-regimes "Method / evidence for this claim")</sup>
2. **Long-run risk is concentrated in very fast AI.** Median FTE demand rises +11% by 2045
   and +17% by 2055, because AI productivity absorbs much of the growth in imaging. Meaningful oversupply has
   probability 28% in 2045 and 30% in 2055; a slight surplus is common
   ($R>1$ in 63% of futures in 2045) because the market adjustment absorbs moderate
   imbalances. Those figures assume surpluses are absorbed the way the history fit suggests; if the market absorbed shortages
   but not surpluses, meaningful oversupply would be 46% in 2045 and
   49% in 2055. Before the market adjusts, a surplus of 10% or more arises in
   40% of futures in 2045. Outside the transformative branch, meaningful oversupply is 12% likely in 2045 and
   15% in 2055. With no further AI it would be 4% and
   8%; with assistive AI but no AI-first reading,
   22% and 18%.<sup>[§7.1](#sec-ds "Method / evidence for this claim")</sup>
3. **A collapse is a tail under these assumptions, not the central case.** Demand falls below half of today's level with probability
   2% in 2045 and 5% in 2066, almost entirely in
   transformative-AI worlds. Before the market adjustment pulls work back to radiologists, demand falls below half of today's in
   5% of all futures in 2045 and 8% in 2066
   (24% and 40% inside transformative AI,
   vs 9% and 23% after adjustment); AI oversight and new radiologist tasks
   also provide about 35% of remaining 2066 work in transformative futures (§7.5).<sup>[§7.5](#sec-regimes "Method / evidence for this claim")</sup>
4. **AI productivity is real but slow to be realized.** Median time saved per unit of imaging work is
   17% in 2035 and 30% in 2055. AI-first or autonomous
   reading reaches a median 7% of interpretive work by 2045. For each tier of exam
   difficulty, the chain from technical capability to clinical validation, FDA authorization, liability and payment
   acceptance, and hospital adoption takes one to two decades by assumption (the lag priors in §4.3, anchored on past
   diffusion); it is an input, not a finding.<sup>[§7.3](#sec-aiprod "Method / evidence for this claim")</sup><sup>[§4.3](#sec-pipeline "Method / evidence for this claim")</sup>
5. **A true Jevons paradox is unlikely under the main assumptions, but this depends on the demand channels assumed.**
   AI-induced demand (cheaper and faster reads, new applications, follow-up of AI-detected findings, scanner throughput, new
   radiologist tasks) offsets a median 49% of the labor AI saves by 2045 and exceeds it in only
   4% of simulated futures. If AI creates three times as many new imaging uses (and twice the new
   radiologist tasks) as assumed, that rises to
   29%.<sup>[§7.4](#sec-jevres "Method / evidence for this claim")</sup><sup>[§8.4](#sec-robust "Method / evidence for this claim")</sup>
6. **What drives the forecast:** the AI-progress regime, then per-person imaging growth, then the market adjustment and the
   size of assistive-AI time savings. Most of the spread comes from inputs graded subjective.<sup>[§8](#sec-sensitivity "Method / evidence for this claim")</sup>
7. **The model's signals of a surplus are pay and hiring; it does not model unemployment.** In a readout calibrated on radiology's pay history (§9.2), median pay relative to other physicians across all futures is
   0.85 times its 2026 level in 2045 (80%: 0.65–1.34), as
   today's shortage premium erodes, and a job market at least as weak as 2012–13 has probability
   39% in 2045. The pay response is estimated jointly with the market history from six
   single-years of pay data, all with imbalances of a few percent, so treat pay figures as rough. A severe surplus ($R>1.25$) lasting five or more years at some point before
   2066 occurs in 22% of futures
   (6% outside the transformative branch).<sup>[§9.2](#sec-margins "Method / evidence for this claim")</sup>
8. **Radiology's own history supports a market adjustment but shows the model's limits.** Fitted to
   33 measurements of the job market from 1995 to 2025, the model reproduces nearly all of them within their stated
   errors. Refitted at 2002, 2007, 2012 and 2016 on what was known then, the version with the market adjustment forecast the later
   measurements better than accounting alone under both demand rules compared (mean log score −1.59
   against −2.08 with long-run demand growth), but neither beat simply assuming a balanced market
   (−1.39): radiology's market has corrected itself more than the model can explain. History
   bounds the adjustment's limits only from below; the surplus-side limit is capped by the imaging non-radiologists read, which
   radiologists could take back. Removing the adjustment raises the 2045 oversupply probability to
   41%; absorbing shortages but not surpluses, to
   46%. For three other occupations a simple average of official
   projections and trends beat the full method.<sup>[§6.3](#sec-history "Method / evidence for this claim")</sup><sup>[§6.2](#sec-backtest "Method / evidence for this claim")</sup>
9. **The direction is robust; the exact numbers are not.** Under 9 alternative prior sets (two of them
   combinations) and 25 alternative model
   structures (including weaker or no market adjustment, reads with no radiologist, automation that does not follow a difficulty
   ladder, and little or no shortage today), the 2045 oversupply probability ranges from 18% to
   59% (main model 28%); changing the AI and imaging priors together
   widens this to 15%–67%. Combining high-efficiency assistive AI with no surplus
   absorption yields 54% in 2045
   (42% outside transformative AI). In all of the variants oversupply risk is
   lower in 2035 than later (before rounding; the wide-cap variant rounds to 23% in both 2035 and 2055). The largest single mover is the weight on transformative AI: with the AI Futures Project's view
   (about 60%) the 2045 figure is 59%, with mid-2025 superforecasters' (14%)
   23%; the website lets you set your own.<sup>[§8.4](#sec-robust "Method / evidence for this claim")</sup>

10. **Medicare claims support the growth assumption and suggest a slower market.** Public claims for 2010–2025, added in v2.1 as
   a check, show imaging work per person growing about as fast as the model assumes
   (1.5–1.6%/yr for all ages against 1.6%).
   Work moved between radiologists and other clinicians in the direction the model expects but by half as much or less. Refitting the
   market to the claims puts 2045 oversupply at
   32%–33% instead of
   28% (§6.4).

**By career stage** (details in §9<sup>[§9](#sec-careers "Method / evidence for this claim")</sup>):

| Where you are in fall 2026 | Typical first attending year* | P(meaningful oversupply) when you start | 10 years in | 20 years in | 30 years in (or 2066) | In at least one year from your start to 2066 | P(meaningful shortage) when you start |
|---|---|---|---|---|---|---|---|
| Pre-med (college junior) | 2038 | 8% / 26% | 13% / 29% | 16% / 31% | 17% / 30% (2066) | 24% / 39% | 11% / 9% |
| Medical student, year 1 | 2036 | 6% / 24% | 12% / 28% | 15% / 30% | 17% / 30% (2066) | 24% / 39% | 11% / 8% |
| Medical student, year 2 | 2035 | 5% / 23% | 12% / 28% | 15% / 30% | 17% / 30% (2065) | 24% / 39% | 11% / 8% |
| Medical student, year 3 | 2034 | 3% / 21% | 12% / 28% | 14% / 30% | 17% / 30% (2064) | 24% / 39% | 11% / 9% |
| Medical student, year 4 | 2033 | 2% / 19% | 11% / 28% | 14% / 30% | 17% / 31% (2063) | 24% / 39% | 12% / 9% |
| Intern (PGY-1) | 2032 | 1% / 15% | 11% / 27% | 14% / 29% | 17% / 31% (2062) | 24% / 39% | 12% / 10% |
| Radiology resident, R1 | 2031 | <1% / 9% | 10% / 27% | 13% / 29% | 16% / 31% (2061) | 24% / 39% | 14% / 11% |
| Radiology resident, R2 | 2030 | <1% / 4% | 10% / 27% | 13% / 29% | 16% / 31% (2060) | 24% / 39% | 15% / 13% |
| Radiology resident, R3 | 2029 | 0% / 1% | 9% / 26% | 13% / 29% | 16% / 31% (2059) | 24% / 39% | 16% / 15% |
| Radiology resident, R4 | 2028 | 0% / <1% | 8% / 26% | 13% / 29% | 16% / 31% (2058) | 24% / 39% | 15% / 14% |
| Fellow | 2027 | 0% / 0% | 8% / 25% | 12% / 28% | 15% / 31% (2057) | 24% / 39% | 11% / 11% |
| Practicing radiologist | 2026 | 0% / 0% | 6% / 24% | 12% / 28% | 15% / 30% (2056) | 24% / 39% | 8% / 8% |

\*Assumes a 1-year fellowship; subtract one year without it. Each cell is stall, trend and fast AI only / all futures.

---

<a name="sec-question"></a>
## 1. Question, scope and definitions

**Population.** U.S. radiologists: the pooled diagnostic, interventional and nuclear-medicine workforce that the supply
projection, the Medicare counts and the job-market data describe (§4.5). Supply is calibrated to the Harvey L. Neiman Health Policy Institute count of
37,482 radiologists enrolled to serve Medicare patients in 2023 <a name="c1-1"></a><sup>[1](#ref-1)</sup>, a broader definition than the AAMC's
28,618 "radiology and diagnostic radiology" physicians <a name="c2-1"></a><sup>[2](#ref-2)</sup>. All outputs are indices relative to 2026, so the
definitional difference matters mainly through the ratio of entrants to the existing stock.

**Career timelines.** The stage table above shows when people at each stage in 2026 would typically start independent
practice: a pre-med around 2038, a first-year medical student around 2035–2036, a current R1 around 2031. The forecast
reports calendar years. Read across to your own start year.

**Definitions.**

* **FTE demand $D(t)$**: radiologist full-time equivalents needed to perform the imaging work demanded of radiologists in year
  $t$, given the AI in use and after the market adjustment (§4.7), as an index with $D(2026)=1$. It includes work that is
  currently backlogged or outsourced.
* **FTE supply $S(t)$**: practicing radiologists × FTE per head, as an index with $S(2026)=1$.
* **Supply/demand ratio $R(t)$**, in absolute FTEs. Today's market is short: $R(2026)$ ≈ 0.94
  (80%: 0.90–0.97).<sup>[§4.1](#sec-baseline "Method / evidence for this claim")</sup>
  **Meaningful oversupply** is $R>1.10$, a convention for a clearly noticeable surplus. For scale, the market history fit
  (§6.3) puts the 2012–13 market, when new graduates struggled to find jobs <a name="c3-1"></a><a name="c4-1"></a><sup>[3](#ref-3),[4](#ref-4)</sup>, at about
  1.05, so meaningful oversupply is about twice that surplus. We also report $P(R>1)$.
  **Severe oversupply** is $R>1.25$.
* **AI productivity $P(t)$**: imaging work completed per radiologist-hour relative to 2026. Time saved is $1-1/P$.
* **AI-first/autonomous share**: share of interpretive work where AI is the primary reader and the radiologist audits,
  signs off or handles escalations.

---

<a name="sec-approach"></a>
## 2. Forecasting approach: outside view first

We follow practices that distinguish accurate forecasters in tournaments: decompose the question, start from base rates
(the "outside view"), state explicit probabilities with wide intervals, and name the observations that should move the
forecast <a name="c5-1"></a><a name="c6-1"></a><a name="c7-1"></a><a name="c8-1"></a><sup>[5](#ref-5)-[8](#ref-8)</sup>. Four reference classes anchor the priors.

1. **Confident predictions that AI would displace radiologists have so far failed.** In 2016 Geoffrey Hinton said that
   people "should stop training radiologists now" <a name="c9-1"></a><sup>[9](#ref-9)</sup>. A decade later, diagnostic-radiology programs offered a
   record 1,241 positions, 98% of them filled <a name="c10-1"></a><sup>[10](#ref-10)</sup>, and average radiology compensation rose 6.6% in the latest
   annual survey <a name="c11-1"></a><sup>[11](#ref-11)</sup>. The FDA lists more than 1,600 AI-enabled devices, about three-quarters in radiology
   <a name="c12-1"></a><sup>[12](#ref-12)</sup>, but claims data show clinical use concentrated in a handful of products <a name="c13-1"></a><sup>[13](#ref-13)</sup>. Langlotz's framing
   since 2019 has been that AI changes the work rather than replacing the worker <a name="c14-1"></a><a name="c15-1"></a><sup>[14](#ref-14),[15](#ref-15)</sup>.
2. **The radiology labor market cycles with supply and utilization shocks.** After the mid-1990s downturn, radiology trainee
   numbers fell to a nadir of 3,080 in 1997 and then rose 84% by 2011 <a name="c16-1"></a><sup>[16](#ref-16)</sup>. Positions kept expanding despite
   a softening job market, and the market was oversupplied by the mid-2010s <a name="c17-1"></a><sup>[17](#ref-17)</sup>. In the 2015 Match only 86%
   of advanced DR positions filled and U.S. graduates took 67% of matched positions <a name="c18-1"></a><sup>[18](#ref-18)</sup>. Students respond to market
   signals within a few years <a name="c19-1"></a><a name="c20-1"></a><sup>[19](#ref-19),[20](#ref-20)</sup>.
3. **Clinical technology diffuses only after payment and liability are resolved, and then it can diffuse quickly.**
   Mammography computer-aided detection (FDA 1998, Medicare payment 2002) was used for most U.S. screening mammograms within a
   few years, despite no measurable accuracy benefit <a name="c21-1"></a><sup>[21](#ref-21)</sup>. Hospital EHR adoption passed 50% about four years after
   the 2009 HITECH subsidies <a name="c22-1"></a><sup>[22](#ref-22)</sup>. Autonomous diabetic-retinopathy AI took three years from FDA
   authorization (2018) to a payable CPT code <a name="c23-1"></a><sup>[23](#ref-23)</sup>.
4. **Automation economics.** In the task framework, automation displaces labor from automated tasks, raises demand through
   productivity, and can reinstate labor through new tasks <a name="c24-1"></a><a name="c25-1"></a><sup>[24](#ref-24),[25](#ref-25)</sup>. Whether
   employment rises depends on demand elasticity, which was high early in industrialization and fell as demand saturated
   <a name="c26-1"></a><sup>[26](#ref-26)</sup>. Most of today's U.S. employment is in job specialties created after 1940 <a name="c27-1"></a><sup>[27](#ref-27)</sup>. Whether automation
   raises or lowers wages depends on whether it removes the expert or the inexpert parts of a job <a name="c28-1"></a><sup>[28](#ref-28)</sup>.
   The idea that efficiency can increase total use goes back to Jevons <a name="c29-1"></a><sup>[29](#ref-29)</sup>.

**AI-progress inputs.** METR's measured task horizons for frontier models doubled about every seven months from 2019 to 2024
<a name="c30-1"></a><sup>[30](#ref-30)</sup>, and faster after 2023 <a name="c31-1"></a><sup>[31](#ref-31)</sup>. AI 2027 sketches very rapid progress <a name="c32-1"></a><sup>[32](#ref-32)</sup>. A survey of 2,778 AI
researchers put even odds on machines outperforming humans at every task by 2047, but on full automation of occupations only
by 2116 <a name="c33-1"></a><sup>[33](#ref-33)</sup>. Expert and superforecaster panels assign far lower probabilities to near-term transformative AI than
industry leaders do <a name="c34-1"></a><a name="c35-1"></a><sup>[34](#ref-34),[35](#ref-35)</sup>. We use these sources only to weight four AI-progress regimes and to scale
when radiology capabilities arrive.<sup>[§4.6](#sec-uncertainty "Method / evidence for this claim")</sup> None of them is a forecast about medicine.

<a name="sec-approaches"></a>
### 2.1 Ways to forecast a job market, and why this one

There are several ways to answer "will there be jobs?", each with a track record.

| Approach | Strength | Weakness | Evidence on accuracy |
|---|---|---|---|
| Ask a domain expert or a famous thinker | Rich context, fast | Overconfident; experts rarely beat informed generalists on long-range questions | In 20 years of tracked political and economic forecasts, specialists did no better than generalists, and "hedgehogs" with one big idea did worst <a name="c36-1"></a><sup>[36](#ref-36)</sup>. Hinton's 2016 call on radiology <a name="c9-2"></a><sup>[9](#ref-9)</sup> |
| Aggregate many forecasters (superforecasters, prediction markets) | Best record on 1–2 year questions | Few long-horizon or niche questions; thin markets | Teams of trained forecasters beat individuals and intelligence analysts <a name="c5-2"></a><a name="c6-2"></a><sup>[5](#ref-5),[6](#ref-6)</sup>; markets aggregate dispersed information well <a name="c8-2"></a><a name="c37-1"></a><sup>[8](#ref-8),[37](#ref-37)</sup>. In a 2022 tournament, superforecasters and domain experts had nearly identical overall accuracy, and both underestimated AI benchmark progress, superforecasters more so (9.7% vs 24.6% average probability on what happened); the median of all forecasts beat individuals <a name="c38-1"></a><sup>[38](#ref-38)</sup> |
| Extend the trend / reference-class base rates | Simple, hard to beat over short horizons | Misses turning points | The "outside view" corrects planning optimism <a name="c7-2"></a><sup>[7](#ref-7)</sup>; simple statistical methods were competitive in the M4 competition <a name="c39-1"></a><sup>[39](#ref-39)</sup> |
| Official projections (BLS) | Careful, occupation-level, public | Assume slow technology change | BLS projected +14% for medical transcriptionists over 2006–16; employment fell 41% <a name="c40-1"></a><a name="c41-1"></a><sup>[40](#ref-40),[41](#ref-41)</sup> |
| Task-exposure indices | Rank which jobs are exposed | No timing, regulation or demand response | Frey & Osborne ranked transcription as highly automatable and software as not <a name="c42-1"></a><sup>[42](#ref-42)</sup>; LLM exposure estimates <a name="c43-1"></a><sup>[43](#ref-43)</sup> |
| Scenarios | Make tails concrete | No probabilities | AI 2027 <a name="c32-2"></a><sup>[32](#ref-32)</sup> |
| Structured probabilistic model (this report) | Decomposes the question into parts with evidence; keeps every assumption explicit; outputs probabilities that can be updated | Only as good as its subjective inputs; can create false precision | Combining forecasts usually beats choosing one <a name="c39-2"></a><a name="c44-1"></a><sup>[39](#ref-39),[44](#ref-44)</sup>; backtests in §6.2–6.3<sup>[§6.3](#sec-history "Method / evidence for this claim")</sup> |

We use the structured model as the main tool, but borrow from the others: base rates set the priors (§2), official
projections and trends enter the backtest baseline, radiology's own history calibrates the market adjustment (§6.3), AI
forecasts weight the regimes, and the signposts in §9.3 are designed for updating, as superforecasters do. No method has a good record at 20–40-year horizons, so the long-range probabilities
in this report should be read as structured judgment, not measurement.

---

<a name="sec-evidence"></a>
## 3. Recent evidence (2024–2026)

For a general overview of what AI can and cannot yet do compared with radiologists, see the review by Rajpurkar and
Lungren in the *New England Journal of Medicine* <a name="c45-1"></a><sup>[45](#ref-45)</sup> and Mousa's accessible essay on why AI has not replaced
radiologists <a name="c15-2"></a><sup>[15](#ref-15)</sup>. This section summarizes the empirical work most relevant to the model's least certain components. Full texts of RSNA and
open-access journals were reviewed. For some Elsevier journals (including JACR), figures come from abstracts because
full-text access was blocked for automated reading.

**3.1 How much time does AI save radiologists today?**

| Study | Setting and design | Measured effect on radiologist time or report quality |
|---|---|---|
| Huang et al, 2025 <a name="c46-1"></a><sup>[46](#ref-46)</sup> | 23,960 radiographs, live deployment, 12 hospitals (prospective cohort, not randomized) | 15.5% faster documentation; no statistically significant difference in peer-reviewed accuracy in the subset checked |
| Hong et al, 2025 <a name="c47-1"></a><sup>[47](#ref-47)</sup> | 758 chest radiographs, 5 readers, reader study | Reading time 34.2 s → 19.8 s (−42%) |
| Li et al, 2026 <a name="c48-1"></a><sup>[48](#ref-48)</sup> | LLM impressions trained on reports from 42 hospitals; blinded reader comparison | −0.46 min per report; AI impression rated at least as good as the original in 69% of comparisons |
| Liu et al, 2026 <a name="c49-1"></a><sup>[49](#ref-49)</sup> | 185,044 chest CT reports, 2 hospitals, retrospective | No sustained efficiency gain at one of two sites |
| Tanno et al, 2025 <a name="c50-1"></a><sup>[50](#ref-50)</sup> | AI chest-radiograph reports vs radiologists, rated by expert panels (quality, not time) | Outpatient cases: AI report preferred or equivalent in 77.7% (94% of normal cases); clinically significant errors only in the AI report in 22.8% of cases, only in the radiologist's in 14.0%, in both in 24.8% |
| Wenderott et al, 2024 <a name="c51-1"></a><sup>[51](#ref-51)</sup> | Meta-analysis of real-world AI deployments | 67% of studies reported time reductions; pooled effects not significant |
| Yu et al, 2024 <a name="c52-1"></a><sup>[52](#ref-52)</sup> | 140 radiologists, 15 chest-radiograph tasks | Effects of AI assistance highly heterogeneous; erroneous AI output hurt performance |
| Lauritzen et al, 2024 <a name="c53-1"></a><sup>[53](#ref-53)</sup> | Danish screening program before vs after AI | 33.5% fewer screening reads; higher cancer detection, lower recall |
| MASAI, 2023–2026 <a name="c54-1"></a><a name="c55-1"></a><a name="c56-1"></a><sup>[54](#ref-54)-[56](#ref-56)</sup> | 105,934 women, randomised | 44% lower screen-reading workload; 29% more cancers detected; interval cancers non-inferior (rate ratio 0.88) |

The screening savings come from replacing the second reader in European double reading, a substitution effect that does
not transfer to single-read U.S. practice; we use them only to size tier 1, not to set assistive ceilings. The evidence
supports large savings on drafting and in screening programs, modest and heterogeneous savings on
interpretation, and little measured effect at system scale so far.<sup>[§4.2](#sec-ai "Method / evidence for this claim")</sup>

**3.2 How much work could be read autonomously?** A commercial tool could autonomously report 28% of normal posteroanterior
chest radiographs (7.8% of all) with 99.1% sensitivity for abnormal films <a name="c57-1"></a><sup>[57](#ref-57)</sup>. With a tuned threshold, about 47%
of unremarkable films (roughly 17.5% of all chest radiographs) could be excluded at 99% sensitivity <a name="c58-1"></a><sup>[58](#ref-58)</sup>. An
autonomous normal-chest-radiograph product has held EU CE Class IIb marking since 2022 <a name="c59-1"></a><sup>[59](#ref-59)</sup>. In the U.S., no
autonomous radiology read is FDA-authorized as of October 2026 <a name="c12-2"></a><sup>[12](#ref-12)</sup>. Generative chest-radiograph drafting tools
received FDA Breakthrough designations in 2026, and a cleared breast-ultrasound tool generates reports under radiologist
control <a name="c60-1"></a><a name="c61-1"></a><sup>[60](#ref-60),[61](#ref-61)</sup>. FDA's AI lifecycle guidance remains a draft <a name="c62-1"></a><sup>[62](#ref-62)</sup>. Of FDA-authorized AI
devices, 43% had no published clinical validation and about 4% had randomized evidence <a name="c63-1"></a><sup>[63](#ref-63)</sup>. Liability rules
are unsettled <a name="c64-1"></a><sup>[64](#ref-64)</sup>, and mock jurors judge radiologists more harshly when they miss something AI flagged
<a name="c65-1"></a><sup>[65](#ref-65)</sup>.<sup>[§4.3](#sec-pipeline "Method / evidence for this claim")</sup>

**3.3 Adoption.** In 2020, 33.5% of surveyed U.S. radiologists used any AI <a name="c66-1"></a><sup>[66](#ref-66)</sup>. By 2025, 75% of UK radiology
departments used AI clinically, but the Royal College of Radiologists found no overall reduction in workload. The UK
consultant shortfall was 32% <a name="c67-1"></a><sup>[67](#ref-67)</sup>. In China, AI use was associated with *higher* burnout odds among radiologists with
high workloads <a name="c68-1"></a><sup>[68](#ref-68)</sup>.

**3.4 Workforce and demand.** Average exams read per radiologist-day were flat from 2018 to 2024 (+0.6%), but the busiest
quartile read 30.6% more <a name="c69-1"></a><sup>[69](#ref-69)</sup>. Practice turnover rose from 5.3% to 8.5% between 2013 and 2022 and followed a
U-shaped relationship with workload <a name="c70-1"></a><sup>[70](#ref-70)</sup>. Emergency-department CT per 100 Medicare beneficiaries nearly doubled
from 2013 to 2023 even as ED visits fell <a name="c71-1"></a><sup>[71](#ref-71)</sup>. A review of 2024 imaging research found that 49% of articles
with direct patient-care impact would increase radiologist workload and fewer than 1% would decrease it, in the judgment of
two radiologist reviewers; these are anticipated effects of published research, not measured effects of deployed tools. AI
studies had about 14 times higher odds of being judged to add work (odds ratio 14.3, 95% CI 4.2–48.2) <a name="c72-1"></a><sup>[72](#ref-72)</sup>.<sup>[§4.1](#sec-baseline "Method / evidence for this claim")</sup><sup>[§4.4](#sec-jevons "Method / evidence for this claim")</sup>

**3.5 Labor-market evidence from other occupations.** In payroll data, workers aged 22–25 in the most AI-exposed occupations
saw a 16% relative employment decline after 2022, while experienced workers did not. Firms adjusted headcount rather than
pay <a name="c73-1"></a><sup>[73](#ref-73)</sup>. Danish administrative data show near-zero effects of chatbots on earnings and hours, partly because AI
created new oversight tasks <a name="c74-1"></a><sup>[74](#ref-74)</sup>. Field experiments find meaningful productivity gains concentrated among less
experienced workers <a name="c75-1"></a><sup>[75](#ref-75)</sup>. Macro estimates of AI's productivity effect over a decade are modest
<a name="c76-1"></a><sup>[76](#ref-76)</sup>, and measured exposure is broad across occupations <a name="c43-2"></a><sup>[43](#ref-43)</sup>. These findings shape the model's
assumption that the first adjustment margin is new-graduate hiring rather than layoffs of incumbents.<sup>[§9.2](#sec-margins "Method / evidence for this claim")</sup>

---

<a name="sec-model"></a>
## 4. Model structure

```mermaid
flowchart TB
  subgraph Demand["1 · Baseline demand"]
    A1[Population & aging] --> B[(Baseline work B)]
    A2[Per-capita utilization] --> B
    A3[Work per exam] --> B
  end
  subgraph AI["2 · AI productivity"]
    C1[Interpretation / drafting / consultation / admin / procedures] --> T[(Time per unit work τ)]
    C6[AI oversight ↑] --> T
  end
  subgraph Reg["4 · Regulation & adoption"]
    R1[Capability] --> R2[Validation] --> R3[FDA] --> R4[Liability & payment] --> R5[Adoption]
  end
  R5 --> T
  subgraph Jev["3 · Jevons / rebound"]
    J1[Cheaper & faster reads, throughput, new uses, follow-up, new tasks] --> J[(Induced work J)]
    J6[Utilization management, scope shift] -.-> J
  end
  T --> J1
  B --> D([FTE demand D])
  J --> D
  T --> D
  subgraph Sup["5 · Supply"]
    S1[Residency positions] --> S2[Entrants +6 yrs] --> S[(FTE supply S)]
    S3[Attrition by career year] --> S
  end
  D --> RR{Supply ÷ demand}
  S --> RR
  RR -->|lagged signal| S1
  RR -->|shortage speeds adoption| R5
  RR -->|6 · market adjustment: work shifts to or from radiologists| D
```

<a name="sec-baseline"></a>
### 4.1 Baseline imaging demand (AI frozen at its 2026 level)

$$B(t)=\prod_{s=2027}^{t}\bigl(1+r_{\text{dem}}(s)\bigr)\bigl(1+r_{\text{util}}(s)\bigr)\bigl(1+r_{\text{cmplx}}(s)\bigr)\cdot\frac{1-a(t)}{1-a(2026)}$$

* **Demographics, $r_{\text{dem}}$.** Population growth and aging alone raise imaging 16.9%–26.9% from 2023 to 2055,
  depending on modality <a name="c77-1"></a><sup>[77](#ref-77)</sup>, under Census 2023 population forecasts. CBO's 2026 outlook has markedly lower
  population growth (349 million in 2026 to 364 million in 2056) <a name="c78-1"></a><sup>[78](#ref-78)</sup>, so we center demographic growth of radiologist
  work at 0.52%/yr (A), declining after 2045.
* **Per-capita utilization, $r_{\text{util}}$.** Age-specific CT use grew 3.7–5.2%/yr in 2013–2016 and MRI 1.3–2.2%/yr, while
  nuclear medicine declined <a name="c79-1"></a><sup>[79](#ref-79)</sup>. About 93 million CTs were performed in 2023 <a name="c80-1"></a><sup>[80](#ref-80)</sup>. ED CT per
  Medicare beneficiary nearly doubled from 2013 to 2023 <a name="c71-2"></a><sup>[71](#ref-71)</sup>. National 2018–22 claims data imply total utilization in
  2055 that is 16.9% to 26.9% above 2023 by modality from population growth and aging alone, and between 5.6% lower and 45.2%
  higher if each modality's recent per-person trend continues to 2030 (radiography and nuclear medicine falling, CT and MRI
  rising) <a name="c77-2"></a><sup>[77](#ref-77)</sup>. The Neiman Institute's 2026 update projects +17% (MRI) to +25% (CT) by 2055 and calls the
  shortage "fairly static" <a name="c81-1"></a><sup>[81](#ref-81)</sup>. We start the per-person trend at 1.2%/yr (σ 1.05) and let it converge to 0.2%/yr
  (σ 0.75) with an uncertain half-life. Demographics times per-person use then
  grows a median 40% from 2026 to 2055 (80%:
  6% to 88%). Each end of Christensen's
  trend range is a single modality (CT up, nuclear medicine down), so a work-weighted claims-based figure is lower than CT's;
  version 1.5 centered the trend at 0.6%/yr (σ 0.7) on that basis. The market history fit (§6.3) puts radiologist work per
  person in 2022–2026 at 1.6%/yr (80%: 0.7–2.6),
  about 1.2%/yr after removing complexity growth, but that estimate is barely narrower than the
  range it started from and shares sources with the claims-based view. The center, 1.2%/yr, between the two, is a judgment
  informed by both; the spreads are 1.5 times v1.5's. A check against Medicare claims and a household survey, made after the
  model was fixed, puts past growth at 1.5–1.6%/yr for all ages, against the
  1.6%/yr assumed here for use and work per exam together (§6.4). This remains the most
  consequential non-AI judgment (§8.1); the "imaging restraint" prior set in §8.4 is close to the claims-based trends and
  "imaging growth" to the history estimate. The input is graded subjective.
* **Work per exam, $r_{\text{cmplx}}$.** Images per cross-sectional study rose about tenfold at Mayo Clinic from 1999 to 2010
  <a name="c82-1"></a><sup>[82](#ref-82)</sup>. Work per exam grows far more slowly than image counts: 0.4%/yr, decaying with a 20-year half-life.
* **Alternative diagnostics, $a(t)$.** Blood-based tests, AI-ECG and similar tools displace up to 15% of imaging (mode 4%).
* **Today's gap.** No measured national figure exists. HRSA *projects* radiology at about 90% workforce
  adequacy in 2038, and the Neiman Institute describes the shortage as "fairly static" <a name="c81-2"></a><sup>[81](#ref-81)</sup>. Pay is rising and positions
  are expanding, but per-radiologist volumes are flat on average and the strain is uneven <a name="c69-2"></a><a name="c70-2"></a><sup>[69](#ref-69),[70](#ref-70)</sup>. In
  2022, 67% of radiologists said their practices were understaffed <a name="c83-1"></a><sup>[83](#ref-83)</sup>. Since v1.8, $R(2026)$ comes from the market
  history fit (§6.3), drawn jointly with the adjustment: 0.94 (80%:
  0.90–0.97). For the recent years that fit rests mainly on measured
  pay (radiologists' pay outgrew other physicians' by about 4 points a year in 2022–2025) and on the growth drivers, so it is
  model-dependent; it was 0.92 without the adjustment. Graded anchored.

<a name="sec-ai"></a>
### 4.2 AI productivity: a task-based model

Following Langlotz's task-based analysis <a name="c84-1"></a><sup>[84](#ref-84)</sup> and the Acemoglu–Restrepo framework, radiologists' 2026 working time
is drawn from a Dirichlet distribution centered on interpretation 42%, measurement and drafting 18%, clinical synthesis and
consultation 13%, administration 15% and procedures 12%. Langlotz allocates 66.7% of time to performing and interpreting
studies, 5.5% to protocoling and 11.8% to communication. A time-motion study found 36.4% pure interpretation <a name="c85-1"></a><sup>[85](#ref-85)</sup>.
For each task $k$, assistive AI saves

$$\sigma_k(t)=m_k\cdot \text{cap}_k(t)\cdot \text{adopt}(t)$$

where $m_k$ is the eventual ceiling (anchored on §3.1), $\text{cap}_k$ a logistic capability curve scaled by the
AI-progress multiplier $M$, and $\text{adopt}$ the effective clinical adoption, whose clock runs faster while demand exceeds
supply (new in v1.1). For the AI-first share $\alpha(t)$, a fraction $f_{\text{sub}}$ of interpretation and drafting time is
removed. Oversight work $o(t)$ grows with AI use <a name="c74-2"></a><sup>[74](#ref-74)</sup>. Time per unit of work relative to a no-AI world is

$$\tau(t)=s_I\bigl[(1-\alpha)(1-\sigma_I)+\alpha(1-f_{\text{sub}})\bigr]+s_D\bigl[(1-\alpha)(1-\sigma_D)+\alpha(1-f_{\text{sub}})\bigr]+\sum_{k\in\{C,A,P\}}s_k(1-\sigma_k)+o(t)$$

and AI productivity is $P(t)=\tau(2026)/\tau(t)$.

<a name="sec-pipeline"></a>
### 4.3 Regulation and adoption: from capability to labor substitution

Interpretive work is split into four autonomy tiers. Tier 1 is normal or negative radiographs and screening exams, ≈7% of
interpretive work after recalibration to the Danish evidence in §3.2. Tier 2 is all radiographs, screening mammography and
standardized follow-ups (≈17%). Tier 3 is complex diagnostic CT/MR/US/NM (≈47%). Tier 4 is the hardest residual work.
These tiers are this report's own construct, not a standard classification. The closest published framework, "levels of
autonomous radiology" <a name="c86-1"></a><sup>[86](#ref-86)</sup>, grades *how much* of a read AI performs (from assistance to fully autonomous
reporting); our tiers instead group *which exams* could plausibly become autonomous first, ordered by current evidence (normal
chest radiographs and screening exams first, §3.2). The ordering is an assumption, tested by the "tiers in any order" structure
in §8.4. AI-first reading of screening mammograms also needs a change to the Mammography Quality Standards Act rules on interpreting
physicians, not just an FDA device authorization, so the archived FDA prediction (§10.1) refers to chest radiographs only.

**Tier-1 timing (v2.0).** An autonomous normal-chest-radiograph product has held European marking since 2022 <a name="c59-2"></a><sup>[59](#ref-59)</sup>, yet
no autonomous radiology read is FDA-authorized four years later <a name="c12-3"></a><sup>[12](#ref-12)</sup>. v2.0 dates tier-1 capability to 2022–2023 and gives
the validation, FDA and payment lags heavier tails (lognormal spreads 0.6, 0.8 and 0.9; they were 0.4, 0.5 and 0.6), so that
conditioning on that non-event keeps 51% of the simulated futures. v1.9 dated capability to 2025 instead, so
that its thin-tailed lags fitted the facts. The lags also no longer load on the AI-progress factor: with that loading, the missing
U.S. authorization counted as evidence against fast general AI progress (it cut the transformative share of kept futures from about
20% to 12% once tier 1 was dated 2022), when it is evidence about regulatory friction. The transformative branch still shortens
institutional lags for tiers 2–4 structurally. Each tier passes, in sequence:

$$T^{\text{ready}}_j = T^{\text{cap}}_j + L^{\text{validation}}_j + L^{\text{FDA}}_j + L^{\text{liability/payment}}_j,\qquad
\alpha(t)=\sum_j w_j\,a^{\max}_j\,u\bigl(\tilde t_j(t)\bigr)$$

where $\tilde t_j$ is time since readiness on the shortage-accelerated adoption clock and $u$ is an S-shaped uptake curve that
is exactly zero until the tier is ready and reaches one half $h$ years later (a logistic curve rescaled to start from zero).
Through v1.6 a plain logistic was used, which is already above zero at readiness: at the median, 9% of a tier's eventual
uptake was in place on the day it became permitted, and a little before. Version 1.7 removes that leak; it lowers the AI-first
share of the early 2030s slightly and leaves the long run unchanged. Validation lags are anchored on
MASAI, which took about five years from randomization (April 2021) to its interval-cancer endpoint (January 2026)
<a name="c56-2"></a><sup>[56](#ref-56)</sup>, and on the scarcity of prospective validation <a name="c63-2"></a><sup>[63](#ref-63)</sup>. FDA lags are anchored on the absence of any
U.S. autonomous radiology authorization so far and on the IDx-DR precedent <a name="c12-4"></a><a name="c23-2"></a><sup>[12](#ref-12),[23](#ref-23)</sup>. Liability and
payment lags are anchored on CPT 92229 for autonomous retinal AI, CPT 75577 for AI coronary plaque analysis
<a name="c87-1"></a><sup>[87](#ref-87)</sup>, and liability research <a name="c64-2"></a><a name="c65-2"></a><sup>[64](#ref-64),[65](#ref-65)</sup>. All lags load on a common regulatory-friction factor.

**Hospital adoption after readiness is fitted to four precedents** (`model/diffusion.py`, `data/diffusion.csv`), each timed from
the date it was permitted and paid for, which is what "ready" means here:

| Technology | Permitted and paid for | Years to half of eventual uptake | Shape (width) | Eventual uptake | Sources |
|---|---|---|---|---|---|
| CAD for screening mammography | Medicare payment for CAD (April 2001) | 3.9 | 2.7 | 92% | <a name="c88-1"></a><a name="c89-1"></a><a name="c90-1"></a><a name="c91-1"></a><sup>[88](#ref-88)-[91](#ref-91)</sup> |
| Hospital electronic health records | HITECH Act subsidies (February 2009) | 3.8 | 1.2 | 93% | <a name="c92-1"></a><sup>[92](#ref-92)</sup> |
| Breast tomosynthesis | Category I CPT code and Medicare payment for screening tomosynthesis (January 2015) | 3.5 | 3.4 | 100% | <a name="c93-1"></a><a name="c94-1"></a><sup>[93](#ref-93),[94](#ref-94)</sup> |
| Digital mammography | Medicare payment codes for digital mammography (2002) | 7.1 | 1.6 | 99% | <a name="c95-1"></a><a name="c96-1"></a><a name="c97-1"></a><a name="c98-1"></a><sup>[95](#ref-95)-[98](#ref-98)</sup> |

The fitted lognormal across the four (median 4.4 years to half of eventual uptake, the geometric mean of the four; 80%:
2.7–7.0,
the spread across them widened for the small sample), replaces v1.7's judgment of 5.5 years. The two software precedents (CAD,
EHRs) and tomosynthesis took 3–4 years; digital mammography, which meant replacing film machines, took about 7. AI-first reading
is software, but unlike these it takes billable work away from the radiologists who would adopt it; that conflict is meant to be
resolved in the payment and liability stage, before this clock starts, and if it is not, adoption would be slower than fitted.

<a name="sec-jevons"></a>
### 4.4 Jevons and rebound effects

| Channel | Specification | Evidence |
|---|---|---|
| Cheaper interpretation (price) | $(1-\Delta p)^{\varepsilon}-1$; professional share ≈20%, pass-through ≈40%, elasticity ≈−0.2 | <a name="c99-1"></a><a name="c100-1"></a><a name="c101-1"></a><a name="c102-1"></a><sup>[99](#ref-99)-[102](#ref-102)</sup> |
| Faster turnaround & availability | access × time saved | <a name="c103-1"></a><sup>[103](#ref-103)</sup> |
| Scanner throughput / latent demand | latent demand (2–12%) released as AI-accelerated acquisition frees capacity | <a name="c104-1"></a><a name="c105-1"></a><sup>[104](#ref-104),[105](#ref-105)</sup> |
| New applications & screening | lognormal, median 18% of baseline work by 2066 × radiologist intensity 0.4–1.0 | <a name="c72-2"></a><a name="c87-2"></a><a name="c106-1"></a><a name="c107-1"></a><sup>[72](#ref-72),[87](#ref-87),[106](#ref-106),[107](#ref-107)</sup> |
| Incidental findings & follow-up | up to 8% at full AI-detection deployment | <a name="c55-2"></a><a name="c108-1"></a><sup>[55](#ref-55),[108](#ref-108)</sup> |
| New radiologist tasks (reinstatement) | up to 12% of baseline work in each year (it grows with baseline demand) | <a name="c25-2"></a><a name="c27-2"></a><sup>[25](#ref-25),[27](#ref-27)</sup> |
| AI utilization management (−) | up to 8% | <a name="c84-2"></a><a name="c109-1"></a><sup>[84](#ref-84),[109](#ref-109)</sup> |
| Scope shift to non-radiologists (−) | up to 10% | subjective |

Exam-generating channels pass through a smooth minimum with capacity: $G=G_{\text{pot}}(1+(G_{\text{pot}}/K)^4)^{-1/4}$. FTE
demand is

$$D(t)=B(t)\,\frac{1+J(t)}{1+J(2026)}\,\frac{\tau(t)}{\tau(2026)}+B(t)\bigl[N(t)-N(2026)\bigr]$$

Labor saved is $L=B(1-\tau/\tau_0)$, induced demand is $I=D-B\,\tau/\tau_0$, and the offset ratio is $I/L$. A *true Jevons
paradox* is $I>L$, equivalently $D>B$. The identity $D=B-L+I$ is unit-tested.

<a name="sec-supply"></a>
### 4.5 Radiologist supply

A cohort model tracks practicing radiologists by years in practice. The workforce is the one the supply projection, the Medicare
counts and the job-market data describe: diagnostic, interventional and nuclear-medicine radiologists together. Exit hazard rises to
retirement levels late in a career and is scaled by a multiplier, U(0.95, 1.25). With flat positions, multipliers of 1.0 and 1.2 reproduce the published
supply projections under blended 2014–23 attrition (+25.7% by 2055) and post-COVID attrition (+20.9%); the range is centered
between them, nearer the post-COVID case. Measured attrition rose from 1.1% (2014) to 2.0% (2019) and 2.5% (2022)
<a name="c1-2"></a><a name="c81-3"></a><sup>[1](#ref-1),[81](#ref-81)</sup>. Practice turnover has also roughly doubled <a name="c70-3"></a><sup>[70](#ref-70)</sup>.

**Age structure and exits (v2.0).** The 2023 age structure and the exit hazard are fitted jointly (`model/supply_fit.py`) to
measured headcount growth in 1995–2011 <a name="c16-2"></a><sup>[16](#ref-16)</sup> and 2010–2022 <a name="c110-1"></a><sup>[110](#ref-110)</sup>, measured exit rates in 2014, 2019 and
2022 <a name="c81-4"></a><sup>[81](#ref-81)</sup>, Christensen et al's career length (34.2–35.7 years) and their flat-positions projection (+25.7% by 2055), which
embeds their measured age distribution <a name="c1-3"></a><sup>[1](#ref-1)</sup>. Entry before 1995 may ramp up, since radiology grew rapidly from the
1960s; through v1.9 it was flat, and the model's own machinery then implied no headcount growth in 1995–2011 against a measured
+39% (§6.3).

**Entrants (v2.0).** New radiologists in year $t$ are the filled DR positions of the year $t-6$ Match, one for one, plus filled
integrated-IR and nuclear-medicine positions (228 in 2024, held at that level; they do not respond to the DR market), so the
two streams add up to Christensen et al's 1,378 filled positions in 2024. Integrated-IR positions continued growing after 2024 (reaching about 238 in the 2026 Match), so §8.4 adds an `ir_growth` sensitivity where IR and nuclear-medicine entrants step up and grow with the DR trend rather than staying flat. Through v1.9 DR positions were instead scaled by a fitted
factor of 1.20. That factor was close to the pooled-to-DR ratio of filled positions (1,378 / 1,150 = 1.20), so v1.9 behaved like
this pooled workforce, but it moved IR and NM positions in lockstep with DR and amplified every change in DR matches by 1.2. (The
v1.9 sensitivity with one entrant per DR position kept IR and NM radiologists in the stock while removing their entrants, so it was
not a consistent alternative.) Positions start at 1,241 <a name="c10-2"></a><sup>[10](#ref-10)</sup>,
follow a trend (1.5%/yr, σ 0.8, capped at 1.8× by GME funding; positions grew about 1.9%/yr in 2010–2025 <a name="c110-2"></a><sup>[110](#ref-110)</sup>), and
respond to a market signal $x=\ln(D/S)$ averaged over three years and observed with a 1–3-year lag, clipped to [−0.7, 0.4]:

$$\text{positions}^{*}=\text{trend}\cdot e^{\gamma' x},\quad \gamma'=\gamma \text{ if } x<0 \text{ (surplus) else } 0.3\gamma,\qquad \tilde p=\text{positions}_t(1+g),\quad \text{positions}_{t+1}=\tilde p+0.35(\text{positions}^{*}-\tilde p)$$

$$\text{fill}=\text{clip}\bigl(0.98\,e^{\kappa_f\min(x,0)}-\text{fear}\cdot\text{visibility}_{AI},\ 0.40,\ 0.99\bigr)$$

Programs cut positions faster in a surplus than they add them in a shortage (GME caps). The trend accrues only while the market
is not in surplus, so programs stop expanding during a glut; each year positions grow with that trend and then close 35% of the remaining gap to the market-adjusted target.

<a name="sec-uncertainty"></a>
### 4.6 Uncertainty, correlation, regimes and the shortage feedback

Inputs are drawn through a structured Gaussian copula with three factors: AI progress, regulatory friction and appetite for
imaging. This preserves every marginal while inducing the intended correlations, which are tested: faster AI means earlier
capability *and* higher task ceilings *and* more new applications *and* more throughput. The AI factor selects a regime:

| Regime | Weight | Timeline multiplier $M$ | Interpretation |
|---|---|---|---|
| Stall | 26% | 1.6–3.0 | radiology AI arrives 1.6–3× later than trend |
| Trend | 40% | lognormal, median 1 | current pace continues |
| Fast | 13% | 0.40–0.65 | roughly 2× faster |
| Transformative | 21% | 0.25–0.45 + lifted ceilings | AI eventually does nearly all radiologist cognitive work; institutional lags for tiers 2–4 shrink 40%; robotics still lags |

**Where the weights come from (since v1.8).** The Forecasting Research Institute's Longitudinal Expert AI Panel asks a standing
panel of computer scientists, industry researchers, economists and policy experts, alongside superforecasters, how likely slow,
moderate and rapid AI progress are by the end of 2030 <a name="c111-1"></a><sup>[111](#ref-111)</sup>. "Rapid" means AI better than any human software engineer,
compressing years of research into days and developing new cures: at least as capable as this model's transformative branch.
In the February–March 2026 wave, experts and superforecasters gave slow, moderate and rapid progress
26%, 53% and 21% on average
(`data/ai_forecasts.csv`). Slow maps to stall, rapid to transformative, and moderate is split 55:18 between trend and fast, the
ratio v1.7 used (a judgment; the panel does not split it). The weights were 15/55/18/12 by judgment through v1.7, so both tails
are now heavier. Two outside views bracket them in §8.4: the panel's superforecasters in mid-2025 (rapid 14%) and the AI Futures
Project, whose August 2026 model puts superhuman AI researchers at a median of late 2028 <a name="c112-1"></a><sup>[112](#ref-112)</sup>, about 60% by 2031.

**Shortage feedback (new in v1.1).** Version 1.0 assumed adoption speed was independent of the shortage. Now the model solves
in two passes. Pass 1 computes the shortage path $\ln(D/S)$. Pass 2 runs the assistive and autonomous adoption clocks faster
by $1+\kappa_a\max(0,\ln(D/S))$ with $\kappa_a\sim U(0,4)$ (subjective), so a 7% shortage speeds adoption by up to 28%. This is one
fixed-point iteration of the coupled system.

<a name="sec-market"></a>
### 4.7 Market adjustment (added in v1.6, fitted to measured data in v1.8)

Radiology's job market has repeatedly corrected shortages and surpluses within a few years, faster than the training pipeline
allows (§6.3). The model represents this with a bounded adjustment of the work that flows to radiologists. Each year a share
$\lambda$ of the remaining imbalance closes, until the cumulative shift reaches a limit: $b_{\text{down}}$ when work moves away
from radiologists in a shortage, $b_{\text{up}}$ when it moves to them in a surplus:

$$A(t)=\operatorname{clip}\bigl(A(t-1)+\lambda\ln R(t-1),\,-b_{\text{down}},\,b_{\text{up}}\bigr),\qquad D(t)=D^{*}(t)\,e^{A(t)-A(2026)}$$

where $D^{*}$ is demand from §4.1–4.4. $A$ counts from 1995, the start of the fitted history, and the forecast continues from
its fitted 2026 value, so demand in 2026 is as observed and the limits bound the total shift since 1995 (median 2026 state
+0.01: slightly more work with radiologists than in 1995, left over from the 2008–2015 surplus).
Because the adjustment multiplies demand by $e^{A}$, the limits are in log units: the median surplus-side limit of
0.22 lets radiologists' work rise by up to 24%, and the median shortage-side
limit of 0.25 lets it fall by up to 22%.

**What the adjustment is, and where it overlaps other channels (v2.0.1).** $A(t)$ is fitted to 1995–2025, when gains in work
per radiologist (PACS, voice recognition, teleradiology) enter the history as their own driver (§6.3), so $A$ is the residual
movement of work between radiologists and others, not faster adoption of labor-saving tools. AI enters the forecast through
separate channels: assistive time savings (§4.2), AI-supported reads shifting to non-radiologists, and new radiologist tasks
(§4.4). Arithmetically each enters demand once, $D = (W\,\tau/\tau_0 + B\,\Delta NT)\,e^{A-A(2026)}$, but conceptually two can overlap
with $A$. On the shortage side, a shortage also speeds AI adoption (§4.6); switching that off moves the 2045 oversupply
probability to 29% (main model 28%), which
bounds the overlap. On the surplus side, the historical ways radiologists absorbed a surplus, taking on new services and taking back
reads from other clinicians, are also what the forecast's new-task and new-use channels and the reverse of the scope shift
represent, so a surplus may be absorbed partly twice. The limits cap the combined effect but do not remove that overlap; the two
stricter surplus rules below bound it.

**Why the fitted surplus side stays in the main model.** One external review argued that today's referrers, who control imaging,
would rarely return work to radiologists in a surplus, so surplus absorption should be near zero by assumption. The surplus side is
what the 1995–2025 measurements estimate (§6.3), so v2.0 keeps the fit as the main model and reports two stricter rules next to every
headline: no work returns at all (46% oversupplied in 2045) and work returns
only up to 10% above today's level (31%).

**Where the numbers come from.** Each future draws one row of the posterior sample from the history fit (§6.3): the speed, both
limits, today's balance and today's adjustment state together, so their correlations are kept. History shows that the adjustment
exists and how fast it works (λ ≈ 0.14 per year, 80%: 0.04–0.29),
but it bounds the limits only from below, at about 0.1, because past imbalances rarely reached them: the surplus-side limit binds
at some point in only 8% of fitted histories. As a result, the posterior intervals in §6.3
for $b_{\text{down}}$ (`0.05–0.45`) essentially reproduce its Uniform(0, 0.5) prior and those
for $b_{\text{up}}$ (`0.07–0.37`) sit near its Uniform(0, 0.41) prior midpoint: data identify $\lambda$ and a ~0.10 floor, not the upper ceiling. Their upper ends come from physical
reasoning. In a surplus radiologists can take back at most the imaging that non-radiologists read. In Medicare, non-radiologists
performed 27% of noninvasive diagnostic imaging in 1993 and 33% in 1999, about half as much as radiologists <a name="c113-1"></a><sup>[113](#ref-113)</sup>, so
radiologists' work could rise by at most about 50% ($\ln 1.5=0.41$) even if every such study moved to them; that is the cap on
$b_{\text{up}}$. Notice, however, that non-radiologist Medicare imaging is heavily concentrated in specialty-owned modalities (echocardiography, OB/GYN ultrasound, bedside point-of-care ultrasound and office orthopedic radiography) that referrers are unlikely to surrender in a surplus; that is why `shortage_only` and `surplus_cap10` are reported alongside the main fit. The shortage-side cap of 0.5 is a judgment. In a shortage, other physicians take more of the work and
radiologists work faster, as in 1998–2005 <a name="c114-1"></a><a name="c115-1"></a><sup>[114](#ref-114),[115](#ref-115)</sup>; in a surplus the model assumes the reverse, and
the evidence for that side rests mostly on the 2013–2018 recovery.

**What the headline measures.** Beyond the limits, imbalances persist until residency positions and entry respond, so
supply ÷ demand after adjustment measures imbalance the market could not absorb. The headline table therefore also reports the
chance of a 10%+ gap before the adjustment, which is the work that would have to shift to radiologists, or AI uptake that would
have to slow, to avoid a surplus. The Jevons accounting (§4.4) refers to demand before adjustment ($D^{*}=B-L+I$). Structures in
§8.4 remove the adjustment, stop it absorbing surpluses, cap both limits at 0.15, set them at their caps, or restart it from zero
in 2026 (v1.7's design).

---

<a name="sec-params"></a>
## 5. Parameters and evidence

The model has 66 sampled parameters plus the task-share Dirichlet: 0 graded E,
34 graded A and 32 graded S. The empirical backbone sits mostly in **fixed calibration
targets**: the 2023 workforce, career length, attrition, the flat-residency supply projection, 2026 positions and fill rate,
and the demographic projection. The full table is in [Appendix A](#appendix-a). What is *not* well supported by data: the
speed of general AI progress, the ceilings on AI time savings for non-interpretive tasks, the size of AI-enabled new
applications, and regulatory and liability lags for autonomous reading. These are the parameters the sensitivity analysis
flags.<sup>[§8](#sec-sensitivity "Method / evidence for this claim")</sup>

---

<a name="sec-validation"></a>
## 6. Calibration and validation

### 6.1 Calibration checks

| Check | Model | Reference |
|---|---|---|
| Supply growth 2023→2055, flat residency (calibration target, matched by construction) | +26.1% | +25.7% <a name="c1-4"></a><sup>[1](#ref-1)</sup> |
| Supply growth 2023→2055, flat residency, attrition multiplier 1.2 (calibration end-point, not independent) | +22.4% | +20.9% with post-COVID attrition <a name="c81-5"></a><sup>[81](#ref-81)</sup> |
| Matched to the Neiman update: demographics-only demand, post-COVID attrition, flat positions, no AI, no market adjustment: supply ÷ demand (consistency check) | median 0.96 (2035), 0.99 (2045), 0.99 (2055) | shortage "fairly static" if no action is taken <a name="c81-6"></a><sup>[81](#ref-81)</sup> |
| Same, but with this model's per-person and complexity growth and blended attrition (accounting only) | median 0.87 (2035), 0.84 (2045), 0.81 (2055) | shortage "fairly static" if no action is taken <a name="c81-7"></a><sup>[81](#ref-81)</sup> |
| Mean career length | 34.8 years | 34.2–35.7 years |
| Aggregate attrition, 2023 | 2.4%/yr at multiplier 1.0 (the hazard fitted in §4.5) | 1.1% (2014) rising to 2.5% (2022) <a name="c81-8"></a><sup>[81](#ref-81)</sup> |
| Demographic growth of imaging work, 2026→2055 | 15.7% | +16.9% to +26.9% for 2023→2055 with higher Census population <a name="c77-3"></a><sup>[77](#ref-77)</sup> |
| Realized AI time savings by 2031 | median 7.8% (P90 29%) | Langlotz: 33% (14%–49%), an "upper end" potential if all applications are adopted <a name="c84-3"></a><sup>[84](#ref-84)</sup> |
| Demographics × per-person imaging use, 2026→2055 | median 40% (80%: 6% to 88%) | 2023→2055 across modalities: +16.9% to +26.9% (demographics only), −5.6% to +45.2% (recent trends to 2030) <a name="c77-4"></a><sup>[77](#ref-77)</sup>; +17% to +25% <a name="c81-9"></a><sup>[81](#ref-81)</sup> |
| Baseline radiologist work 2026→2055, no further AI | +43% median | Exam projections above plus work per exam (complexity); no direct benchmark |

Matched to the Neiman update's assumptions, the model gives a roughly static shortage, as they do. With this model's own
per-person and complexity growth, the no-AI shortage instead deepens slowly; the gap is entirely those demand assumptions.

The starting point is reconstructed from radiology's job-market history in §6.3, which replaces the rough back-cast of v1.5.

The near-term AI effect is below Langlotz's potential because the model adds documented diffusion, validation and payment
lags. It sits within the range of measured real-world effects in §3.1. Unit tests check the calibrations, the exact Jevons
identity, copula marginals and correlation signs, regime weights, the shortage feedback, the alternative structures, and that
every reference has a link (links were checked by hand, not by the tests).

<a name="sec-backtest"></a>
### 6.2 Backtest on other occupations: forecasting 2025 from a 2016 base

Calibration checks show that the model reproduces published projections; they do not show that the *method* forecasts well.
To test that, we set the clock back and forecast employment in 2025 from 2016 base-year data. 2016 is a
natural base: it is the year of Hinton's "stop training radiologists" remark and of large-scale neural machine translation.
The 2016 employment counts and the BLS 2016–26 projections were both published in October 2017, so this is a forecast made
with information available in late 2017, about eight years ahead; earlier versions wrongly described it as using only
information available in 2016.

**Protocol** (fixed before computing outcomes; code in `model/backtest.py`). The three occupations share one protocol, and the
per-occupation capability dates were judged in 2026, so hindsight may enter. The backtest replays a simplified version of the
method, with the same structure and AI-regime mixture but a generic task-exposure model, rather than the full radiology model.
Radiology itself is tested from several start years in §6.3, which replaces the single 2016 radiology hindcast of earlier
versions.

* *Baseline (non-AI) growth* is an equal-weight combination of the BLS 2016–26 projection and the prior decade's trend. Their
  disagreement sets the baseline uncertainty <a name="c44-2"></a><sup>[44](#ref-44)</sup>.
* *AI layer*, with the same structure as the main model: a share of work exposed to automation (mapped from Frey & Osborne's
  2013 automation probabilities <a name="c42-2"></a><sup>[42](#ref-42)</sup>, the standard estimate in 2016), a capability S-curve timed by the
  **same AI-regime mixture** as the main model, an adoption lag, and a demand rebound set by the occupation's demand elasticity
  (high for software, middle for translation, low for transcription).
* Employment data come from the BLS *Occupational Outlook Handbook* (2008, 2018 and 2026 editions) <a name="c40-2"></a><a name="c41-2"></a><a name="c116-1"></a><a name="c117-1"></a><a name="c118-1"></a><a name="c119-1"></a><a name="c120-1"></a><a name="c121-1"></a><a name="c122-1"></a><sup>[40](#ref-40),[41](#ref-41),[116](#ref-116)-[122](#ref-122)</sup>.

![Figure 13. Backtest: forecasts from 2016 base-year data (published in 2017) vs outcomes in 2025 for three automation-exposed occupations.](figures/fig13_backtest.svg)

| Occupation | Employment 2016 → 2025, actual | This method: median (80% interval) | BLS + trend combination, no AI layer | BLS projection (2016) | Prior trend | Inside 80% interval? | Frey & Osborne automation probability |
|---|---|---|---|---|---|---|---|
| Software developers | 1.37 | 1.32 (1.14–1.53) | 1.32 | 1.21 | 1.44 | yes | 0.09 |
| Interpreters & translators | 1.08 | 1.29 (1.00–1.65) | 1.36 | 1.16 | 1.58 | yes | 0.38 |
| Medical transcriptionists | 0.73 | 0.59 (0.38–0.89) | 0.78 | 0.97 | 0.62 | yes | 0.89 |

**Results.** All three occupations fell inside the method's 80% intervals (coverage 100%), which is weak
evidence: three independent, perfectly calibrated 80% intervals would all contain the outcome about half the time (0.8³ = 51%). The mean
absolute log error was 0.14 for the full method, 0.16 for BLS,
0.20 for trend extrapolation, and **0.11 for the BLS-plus-trend combination
alone**. On average forecast combination did the work. Per occupation, the AI layer helped for translators (log error
0.18 vs 0.22), tied for software developers,
and hurt badly for medical transcription, where it over-predicted the
decline in medical transcription (median 0.59 vs 0.73;
combination alone 0.78), plausibly because speech recognition moved much of the work to editing
drafts rather than eliminating it <a name="c41-3"></a><sup>[41](#ref-41)</sup>, a rebound the "low elasticity" class understated. Translation growth was
over-predicted by every method that used the strong prior trend.

**Limits.** Three cases cannot establish forecasting skill or calibration at a 40-year horizon. The 2016 inputs were selected
in 2026, and the capability timing for each occupation (for example, neural translation reaching production quality around
2022) is a judgment that may carry hindsight even though it was fixed before scoring. Wide intervals make coverage easy. What
the backtest does support is narrower: combining forecasts helps, and a generic AI-exposure layer can mislead. Forecasts
recorded before outcomes are known would make a stronger test; §10.1 begins that.

<a name="sec-history"></a>
### 6.3 Radiology's own history, 1995–2026

The occupation backtest asks whether the *method* forecasts employment; it cannot test this model's supply and demand
machinery. Radiology's own record can. Its job market went from surplus in the mid-1990s to a deep shortage around 2000, back to
balance by 2003–2005, to a surplus for new graduates in 2012–2013, and to today's shortage. Version 1.8 fits that history to the
numbers measured at the time, rather than to bands coded by judgment as in v1.6–v1.7, and tests the fitted model by forecasting
from four past start years. Code: `model/market_fit.py`; data: `data/market_indicators.csv`, where every row states its source
and how it was read.

**The measurements.** 33 numbers in five series, each linked to the unobserved imbalance
$x=\ln(\text{demand}\div\text{supply})$ by one equation with a stated error:

| Measurement | Years | Values | Linked to the imbalance x by | Error | Sources |
|---|---|---|---|---|---|
| Job listings per job seeker (ACR placement service) | 1995–2008 | 12 | ln(listings ÷ seekers) = 2 asinh(x ÷ 2f) | 0.25–0.30 in logs | <a name="c123-1"></a><a name="c124-1"></a><a name="c125-1"></a><a name="c126-1"></a><a name="c127-1"></a><a name="c128-1"></a><sup>[123](#ref-123)-[128](#ref-128)</sup> |
| Desired workload change (ACR surveys) | 2003–2007 | 2 | net desired change = ln(supply ÷ demand) | 1.2 points | <a name="c129-1"></a><a name="c130-1"></a><sup>[129](#ref-129),[130](#ref-130)</sup> |
| Job advertisements in AJR and Radiology | 1998–2002 | 5 | ln ads = a + ln V + ln workforce | 0.15 in logs | <a name="c125-2"></a><a name="c131-1"></a><a name="c132-1"></a><sup>[125](#ref-125),[131](#ref-131),[132](#ref-132)</sup> |
| Hires per graduate (ACR workforce surveys) | 2011–2018 | 8 | ln(hires ÷ 1,200) = c + 0.5 ln(V ÷ U) | 0.12–0.20 in logs | <a name="c3-2"></a><a name="c133-1"></a><a name="c134-1"></a><a name="c135-1"></a><a name="c136-1"></a><a name="c137-1"></a><sup>[3](#ref-3),[133](#ref-133)-[137](#ref-137)</sup> |
| Pay growth relative to other physicians | 2006–2025 | 6 | pay growth gap = β × x(previous year) | 2 points | <a name="c11-2"></a><a name="c138-1"></a><a name="c139-1"></a><a name="c140-1"></a><a name="c141-1"></a><a name="c142-1"></a><sup>[11](#ref-11),[138](#ref-138)-[142](#ref-142)</sup> |

* *Job listings per job seeker* at the ACR's placement service is a vacancy-to-seeker ratio. On a Beveridge curve, with vacancies
  $V$ and seekers $U$ as shares of the workforce, $V-U=x$ and $VU=f^2$ (constant matching efficiency), so
  $\ln(V/U)=2\,\text{asinh}(x/2f)$, where $f$ is the share of positions open (and of radiologists looking) when the market is
  balanced. The ratio tracked total jobs available (correlation 0.76) and radiologists' relative income in
  1990–1998 <a name="c143-1"></a><sup>[143](#ref-143)</sup>.
* *Desired workload*: ACR surveys asked how much more or less work radiologists wanted if their income moved in proportion. The
  answers, +0.1% in 2003 and +3% in 2007 <a name="c129-2"></a><a name="c130-2"></a><sup>[129](#ref-129),[130](#ref-130)</sup>, measure the imbalance directly in FTE units. They fix the
  scale of the other series, and with it $f$.
* *Job advertisements* in AJR and Radiology are proportional to vacancies. Only 1998–2002 are used: afterwards print advertising
  moved online and the academic share of advertisements rose, so the index drifts for reasons unrelated to the market.
* *Hires per graduate* from the ACR workforce surveys: a graduate's chance of finding a job rises with tightness with an
  elasticity of about 0.5, the standard estimate for matching functions <a name="c144-1"></a><sup>[144](#ref-144)</sup>.
* *Relative pay growth* in single years with a stated comparison group. The same response β drives the pay readout (§9.2).

*Drivers.* Supply ÷ demand follows the main model's accounting. It rises with growth in practicing radiologists and in the work
each can do, and falls with demographics and with radiologist work per person. Each era's growth rate starts from a range set
from published series and is estimated with everything else. Productivity is split at 2003/2004, where the sources measured it:
work per hour rose about 15% in 2000–2003 alone, which is how the 2000 shortage eased <a name="c115-2"></a><sup>[115](#ref-115)</sup>, and about 2.4%/yr
afterwards <a name="c145-1"></a><sup>[145](#ref-145)</sup>.

| Driver | Years | Range used (%/yr) | Fitted: median (80%) | Sources |
|---|---|---|---|---|
| Population and aging | 1995–1999 | 1.3 to 1.7 | 1.5 (1.4 to 1.7) | <a name="c77-5"></a><a name="c146-1"></a><sup>[77](#ref-77),[146](#ref-146)</sup> |
| Population and aging | 2000–2010 | 1.1 to 1.5 | 1.3 (1.1 to 1.5) | <a name="c77-6"></a><a name="c146-2"></a><sup>[77](#ref-77),[146](#ref-146)</sup> |
| Population and aging | 2011–2019 | 0.9 to 1.3 | 1.1 (1.0 to 1.3) | <a name="c77-7"></a><a name="c146-3"></a><sup>[77](#ref-77),[146](#ref-146)</sup> |
| Population and aging | 2020–2026 | 0.7 to 1.1 | 0.9 (0.7 to 1.1) | <a name="c77-8"></a><a name="c146-4"></a><sup>[77](#ref-77),[146](#ref-146)</sup> |
| Radiologist work per person | 1995–1999 | 2.5 to 6 | 5.7 (5.0 to 5.9) | <a name="c69-3"></a><a name="c77-9"></a><a name="c114-2"></a><a name="c145-2"></a><a name="c147-1"></a><a name="c148-1"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Radiologist work per person | 2000–2005 | 2.5 to 6.5 | 4.2 (3.3 to 5.1) | <a name="c69-4"></a><a name="c77-10"></a><a name="c114-3"></a><a name="c145-3"></a><a name="c147-2"></a><a name="c148-2"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Radiologist work per person | 2006–2008 | -0.5 to 2 | 1.1 (0.1 to 1.8) | <a name="c69-5"></a><a name="c77-11"></a><a name="c114-4"></a><a name="c145-4"></a><a name="c147-3"></a><a name="c148-3"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Radiologist work per person | 2009–2014 | -3 to 0 | -0.4 (-1.3 to -0.1) | <a name="c69-6"></a><a name="c77-12"></a><a name="c114-5"></a><a name="c145-5"></a><a name="c147-4"></a><a name="c148-4"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Radiologist work per person | 2015–2019 | 0 to 2.5 | 1.4 (0.6 to 2.2) | <a name="c69-7"></a><a name="c77-13"></a><a name="c114-6"></a><a name="c145-6"></a><a name="c147-5"></a><a name="c148-5"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Radiologist work per person | 2020–2021 | -1 to 1 | 0.3 (-0.6 to 0.9) | <a name="c69-8"></a><a name="c77-14"></a><a name="c114-7"></a><a name="c145-7"></a><a name="c147-6"></a><a name="c148-6"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Radiologist work per person | 2022–2026 | 0.5 to 3 | 1.6 (0.7 to 2.6) | <a name="c69-9"></a><a name="c77-15"></a><a name="c114-8"></a><a name="c145-8"></a><a name="c147-7"></a><a name="c148-7"></a><sup>[69](#ref-69),[77](#ref-77),[114](#ref-114),[145](#ref-145),[147](#ref-147),[148](#ref-148)</sup> |
| Work capacity per radiologist | 1995–1999 | 1 to 3.5 | 1.4 (1.1 to 2.1) | <a name="c69-10"></a><a name="c115-3"></a><a name="c145-9"></a><sup>[69](#ref-69),[115](#ref-115),[145](#ref-145)</sup> |
| Work capacity per radiologist | 2000–2003 | 3.5 to 6 | 4.2 (3.6 to 5.1) | <a name="c69-11"></a><a name="c115-4"></a><a name="c145-10"></a><sup>[69](#ref-69),[115](#ref-115),[145](#ref-145)</sup> |
| Work capacity per radiologist | 2004–2008 | 1.5 to 3.5 | 2.8 (2.1 to 3.3) | <a name="c69-12"></a><a name="c115-5"></a><a name="c145-11"></a><sup>[69](#ref-69),[115](#ref-115),[145](#ref-145)</sup> |
| Work capacity per radiologist | 2009–2017 | 0 to 2 | 0.4 (0.1 to 1.1) | <a name="c69-13"></a><a name="c115-6"></a><a name="c145-12"></a><sup>[69](#ref-69),[115](#ref-115),[145](#ref-145)</sup> |
| Work capacity per radiologist | 2018–2026 | -0.5 to 1 | 0.0 (-0.4 to 0.7) | <a name="c69-14"></a><a name="c115-7"></a><a name="c145-13"></a><sup>[69](#ref-69),[115](#ref-115),[145](#ref-145)</sup> |
| Practicing radiologists (FTE) | 1995–2010 | 1.5 to 2.4 | 1.8 (1.6 to 2.2) | <a name="c1-5"></a><a name="c16-3"></a><a name="c110-3"></a><sup>[1](#ref-1),[16](#ref-16),[110](#ref-110)</sup> |
| Practicing radiologists (FTE) | 2011–2022 | 0.5 to 1.5 | 0.8 (0.5 to 1.2) | <a name="c1-6"></a><a name="c16-4"></a><a name="c110-4"></a><sup>[1](#ref-1),[16](#ref-16),[110](#ref-110)</sup> |
| Practicing radiologists (FTE) | 2023–2026 | 0.6 to 1.5 | 1.1 (0.7 to 1.4) | <a name="c1-7"></a><a name="c16-5"></a><a name="c110-5"></a><sup>[1](#ref-1),[16](#ref-16),[110](#ref-110)</sup> |

**Fit.** Ensemble Markov chain Monte Carlo <a name="c149-1"></a><sup>[149](#ref-149)</sup> over 27 unknowns: the 1995 balance, the adjustment speed and
both limits, $f$, two measurement intercepts, β and 19 driver rates. The sampler mixes slowly (acceptance about
8%), so 4 independently started ensembles of 120 walkers each run
50,000 steps and discard the first 20,000. Convergence is checked by rank-normalized split
$\hat R$ across the ensembles for every quantity the forecast draws, including the surplus-side limit and today's balance and
adjustment state: at most 1.002 (1.01 is the usual threshold). The Monte Carlo error of
each posterior median, from the spread of the ensembles' medians, is at most 0.005.
(Releases before this one used a few thousand steps and a diagnostic that compared walkers within one ensemble; longer runs
moved the posterior median speed from about 0.23 to 0.14.)

| Quantity | Prior | Fitted: median (80%) | One limit for both sides | No adjustment |
|---|---|---|---|---|
| Adjustment speed λ (share of a gap closed per year) | 0–0.8 | 0.14 (0.04–0.29) | 0.14 (0.04–0.27) | 0 |
| Shortage-side limit (log) | 0–0.5 | 0.25 (0.05–0.45) | 0.27 (0.08–0.45) | 0 |
| Surplus-side limit (log) | 0–0.41 | 0.22 (0.07–0.37) | (same as above) | 0 |
| Balanced vacancy rate f | lognormal, median 0.05 | 6.6% (5.2%–8.3%) | 6.6% (5.2%–8.3%) | 5.8% (4.6%–7.1%) |
| Pay response β | lognormal, median 1 | 0.92 (0.62–1.35) | 0.94 (0.62–1.37) | 0.85 (0.58–1.26) |
| Supply ÷ demand, 2026 | (derived) | 0.94 (0.90–0.97) | 0.94 (0.90–0.97) | 0.92 (0.88–0.96) |
| Cumulative adjustment since 1995, in 2026 (log) | (derived) | 0.01 (−0.02–0.06) | 0.01 (−0.01–0.07) | 0 |
| Work per person, 2022–2026 (%/yr) | 0.5–3.0 | 1.6 (0.7–2.6) | 1.6 (0.7–2.6) | 1.4 (0.7–2.5) |

![Figure 15. Supply ÷ demand, 1995–2026, fitted to measured indicators (median and 80% range), with and without the market adjustment. Markers convert each measurement to supply ÷ demand with the fitted measurement equations.](figures/fig15_history.svg)

* **The fit reproduces most measurements within their stated errors.** Of 30 point
  measurements, 18 lie within one standard error of the fit and 27
  within two; 3 of 3 bounds are respected to within one
  standard error. The misses are in the speed of the 1998–2000 swing: job advertisements
  (0 of 5 within one
  standard error) and listings per seeker in 2000, because growth rates held constant within eras cannot turn as sharply as the
  market did.
* **The scale is pinned by the workload surveys.** At balance about 7% of positions are open and as
  many radiologists are looking. On that scale the fitted shortage in 2000 was about
  4% and the 1995 surplus about 12% (medians).
* **The adjustment is not identified by the in-sample fit alone.** With no adjustment, the fitted history matches the data almost
  as well, because the driver rates absorb the difference, and above roughly 0.10 the posteriors of both $b_{\text{down}}$ and $b_{\text{up}}$ essentially reflect their uniform priors (§4.7). The case for the adjustment comes from forecasting (below).
* **Today's balance:** 0.94 (80%: 0.90–0.97),
  resting for the recent years mainly on measured pay and on work per person growing about
  1.6%/yr in 2022–2026.

**Forecasting from past start years.** From 2002, 2007, 2012 and 2016 the whole model is refitted on the measurements that had
been *published* by then (each measurement is dated by the earliest source reporting it, so, for example, a 2005 paper's statement
about the 1997 market is not used from 2002), and the method's rules forecast what came next: growth in work per person and in
capacity per radiologist projected from the past, demographics and headcount from their fitted rates over the five years before the
start year (what a forecaster could have projected), and the adjustment continued. The driver ranges themselves come from series
published later, a remaining source of hindsight. The fits use 3, 18, 22 and 27 measurements from the four start years, and the
scores cover 22 distinct later measurements. Three demand rules are tried, because
v1.6 found that extrapolating recent trends was the main failure: the last five years' trend (v1.6's rule), the average since
1995, and halfway between. Each later measurement within 16 years is scored by its log predictive density (higher is better).
Two naive forecasts use the same measurement equations: persistence (supply ÷ demand drifts from its last state at the
historical rate) and always balanced (near 1, with the historical spread). Numbers of scored measurements are in parentheses.

| Forecasting rule | All | From 2002 (19) | From 2007 (12) | From 2012 (10) | From 2016 (5) |
|---|---|---|---|---|---|
| Accounting + adjustment, recent trend in demand (v1.6 rule) | **−1.68** | −1.30 | −1.60 | −2.44 | −1.81 |
| Accounting + adjustment, halfway between recent and long-run demand growth | **−1.57** | −1.32 | −1.50 | −2.04 | −1.79 |
| Accounting + adjustment, long-run demand growth | **−1.59** | −1.67 | −1.50 | −1.52 | −1.67 |
| Accounting only, recent trend | **−2.20** | −2.06 | −1.80 | −3.06 | −1.97 |
| Accounting only, long-run | **−2.08** | −2.59 | −1.56 | −1.87 | −1.85 |
| Persistence: no change from the last state, drifting at the historical rate | **−1.46** | −1.22 | −1.29 | −1.90 | −1.93 |
| Always balanced: supply ÷ demand near 1 with the historical spread | **−1.39** | −1.22 | −1.23 | −1.68 | −1.84 |

![Figure 16. Mean log score of later measurements for forecasts made from each start year (dots) and on average (bars).](figures/fig16_past_forecasts.svg)

1. **The market adjustment helps.** Under every demand rule it beats accounting alone: by 0.5
   per measurement on average, in 85% of paired comparisons, and from
   every start year.
2. **On average nothing structural beats the naive forecasts, but the average leans on 2002.** Averaged over start years,
   assuming a balanced market scores best and persistence second. The 2002 refit could use only 3
   measurements published by then and is scored on 19 later ones, the most of any start year; from
   2012 and 2016
   the model with the adjustment beat both naive forecasts. Radiology's market has corrected itself more than accounting plus a
   fitted adjustment can explain, at least early in the record. The model's characteristic failure is
   a projected imbalance that persists: from 2012 the trend rule carried the post-2008 decline in imaging per person forward and
   forecast a growing surplus, when the market recovered.
3. **The demand rule matters as much as the adjustment, and none wins everywhere.** The long-run average did best from 2012 and
   2016 and worst from 2002, just after the boom years. The three rules were compared after v1.6's failure was known, so this
   comparison is not blind.

The naive forecasts can say nothing about AI, a shock larger than anything in this history, which is why the structural model is
needed. But for imbalances of historical size the market has been more self-correcting than the model, so the oversupply
probabilities outside the transformative branch may be too high rather than too low.

**Supply check.** The cohort machinery against measured supply history: v1.9's (flat entry before 1995, fixed hazard) and v2.0's,
fitted to these rows (§4.5):

| Check | Measured | v1.9 machinery (flat entry before 1995) | v2.0 (fitted; used by the forecast) |
|---|---|---|---|
| Practicing radiologists, 1995→2011 | +39% <a name="c16-6"></a><sup>[16](#ref-16)</sup> | about unchanged (0%) | +41% |
| Practicing radiologists, 2010→2022 | +12% <a name="c110-6"></a><sup>[110](#ref-110)</sup> | +8% | +20% |
| Share of radiologists leaving practice, 2014 | 1.1% <a name="c81-10"></a><sup>[81](#ref-81)</sup> | 2.8% | 2.0% |
| Share of radiologists leaving practice, 2019 | 2.0% <a name="c81-11"></a><sup>[81](#ref-81)</sup> | 2.8% | 2.3% |
| Share of radiologists leaving practice, 2022 | 2.5% <a name="c81-12"></a><sup>[81](#ref-81)</sup> | 2.7% | 2.4% |
| Mean career length (years) | 34.2–35.7 <a name="c1-8"></a><sup>[1](#ref-1)</sup> | 34.1 | 34.8 |
| Flat positions after 2024: radiologists in 2055 vs 2023 | +26% <a name="c1-9"></a><sup>[1](#ref-1)</sup> | +24% (with 1.20 entrants per DR position) | +26% |

The fit cannot meet every row: the 1995–2011 count comes from the Area Health Resources Files and the later counts and exit rates from
Medicare enrollment, and no single entry history and hazard reproduce both the +39% of 1995–2011 and the +12% of 2010–2022. It
balances them, matches the flat-positions projection, and replaces a machinery that implied no growth at all before 2011.

**What the history sets in the forecast:** the adjustment's speed and limits, today's balance and today's adjustment state (§4.7),
drawn jointly; and the pay response (§9.2). Per-person imaging growth (§4.1) remains a judgment informed by it.

**Limits.** 33 numbers from five instruments with different coverage, most of them from one professional society.
The measurement equations are standard but simplified: the placement service at one annual meeting stands in for the national
vacancy-to-seeker ratio, and the hires series has its own intercept. The driver ranges were set in 2026 with the outcomes known.
The adjustment's limits were learned from imbalances of about ±15%, so applying them to AI-driven shifts several times larger is
an extrapolation, which is why the physical cap and the alternative structures in §8.4 matter.

### 6.4 Check against Medicare claims, 2010–2025

The two inputs above that matter most outside AI, imaging growth and the market's ability to absorb a surplus, rested on judgment
and on a 1990s study. Public claims now allow a direct check. We used Medicare's yearly procedure summaries, which total every
Part B fee-for-service imaging claim from 2010 to 2025 <a name="c150-1"></a><sup>[150](#ref-150)</sup> (about 231 million rows, read in full), valued each year's reads at 2025 work RVUs, and divided by enrollment <a name="c151-1"></a><sup>[151](#ref-151)</sup>. The
main model is unchanged by this section; the claims enter as alternatives in §8.4.

![Figure 18. (A) Radiologist work per Medicare fee-for-service beneficiary at fixed 2025 work RVUs, by modality. *All imaging is also adjusted for the changing ages of beneficiaries. (B) Cumulative shift of imaging work toward radiologists: measured in claims with the mix of exams held fixed (bar: by exam code to by modality), and in the fitted market history before and after adding the claims (median, 80% range).](figures/fig18_claims.svg)

**Imaging growth: the assumed rate holds up.** Radiologists' imaging work per beneficiary grew
2.5%/yr from 2013 to 2025 after adjusting for age, at the same pace before 2019
(2.5%) and after (2.5%), led by CT
(4.4%), mammography (4.8%, largely tomosynthesis) and MRI
(3.5%); radiography fell 2.1% a year. Medicare Advantage
enrollees' imaging grew at least as fast in 2019–2023 (CT 4.3% against
3.3%) <a name="c152-1"></a><sup>[152](#ref-152)</sup>, so healthier people leaving fee-for-service does not explain the rise.
This does not support the view that imaging use is declining <a name="c153-1"></a><sup>[153](#ref-153)</sup>, at least for work done by radiologists in Medicare.

Medicare covers about 40% of outpatient imaging work, and use grew more slowly under 65. The Medical
Expenditure Panel Survey <a name="c154-1"></a><sup>[154](#ref-154)</sup> covers all ages, but its 2018 redesign makes its trend ambiguous: imaging work per person grew
2.1%/yr read as one series and not at all with a break in 2018. Claims settle which reading is closer. The mix of the two that
reproduces the claims trend for people 65 and over (weight 0.68 on one series) gives
1.5%/yr for all ages, and subtracting the survey's gap between older and younger people from the claims
gives 1.6%/yr (sampling error about 0.2 points; the redesign matters more).
The model starts at 1.6%/yr: 1.2 for use and 0.4 for work per exam. That center was a judgment; it
now has independent support for the past decade. How long growth lasts remains a judgment, so the input stays graded subjective. The most
recent years were faster (4.1%/yr in Medicare in 2022–2025), partly a rebound.

**The market adjustment: right direction, smaller size.** The model says work moves toward radiologists when they are plentiful and
away when they are scarce. With the mix of exams held fixed, radiologists' share of Medicare imaging work rose
1.3–2.7% in the soft market of 2010–2018 and fell
0.5–0.9% in 2018–2025. The signs are as predicted. The
fitted history implied larger moves: +4.0% and
−2.7%. Claims see only one payer and one margin (which specialty reads, not hours,
deferred exams or locum use), so we do not expect equality. Adding the measured shifts to the fit with a standard error of
2 points lowers the adjustment speed from 0.14 to
0.07 a year: about half as fast.

**Room to absorb a surplus: a third, and half of it is cardiac.** The limit in §4.7 used 1993 and 1999 study counts, about half of
radiologists' volume. In 2025 other clinicians' reads were 33% of radiologists' total work, and nearly half of
that was echocardiography, which radiologists are not trained to take over. Without heart ultrasound and nuclear imaging the room is
15%. The physical cap barely matters (28% oversupplied in 2045,
against 28%), because most futures' fitted limits are already below it; the narrower one gives
30%. Who reads depends on setting: ordering providers read 43.6% of
office imaging in 2022, but only 5–6% of CT and MRI <a name="c155-1"></a><sup>[155](#ref-155)</sup>.

**What it does to the forecast.** Refitting speed alone raises 2045 oversupply to 33%
(17% without transformative AI). Refitting speed and recent imaging growth together,
with the measured cap, gives 32%
(16%): faster past growth implies a deeper shortage today (supply ÷ demand
0.89 instead of 0.94), which offsets part of the slower adjustment.
Both sit inside the range of §8.4, a few points above the main model.

This pulls against §6.3, where the market corrected itself faster than the model predicted. Both can hold if much of the correction runs
through margins that claims cannot see, such as hours, pace, hiring and deferred exams. We cannot tell which matters more for a large
AI-driven surplus, so the main fit stays as it was and the claims version is reported beside it.

**Two further checks.** *Today's shortage:* mean time from Medicare exam to interpretation doubled from 2014 to 2023 (+113%; CT +318%), mostly in
2022–2023 <a name="c156-1"></a><sup>[156](#ref-156)</sup>, and kept rising in 2024 <a name="c157-1"></a><sup>[157](#ref-157)</sup>. The model uses neither series, and both agree with the shortage it infers from pay.
*Adoption of paid AI:* the closest precedent for a paid autonomous read is retinal screening AI, with its own billing code since 2021. Medicare
paid for only 7,495 such reads under fee-for-service in 2025. AI blood-flow estimates, which are paid on top of a physician's read, reached
18% of coronary CT angiograms in 2025, the second year of its permanent code. Our four adoption precedents (§4.3) may
therefore be fast for autonomous reading; halving the speed gives 27% in 2045.

**Limits of the check.** Medicare is one payer; the survey excludes hospital stays; the bridge between them is approximate; work RVUs
measure standard effort, not images per study; and the size of the error allowed on the measured shift is a judgment.

---

<a name="sec-results"></a>
## 7. Results

<a name="sec-ds"></a>
### 7.1 Demand and supply

![Figure 1. Radiologist FTE demand (after the market adjustment) and supply, both in units of 2026 demand, median with 50% and 80% intervals. Supply starts below 1 because 2026 is a shortage; where the lines cross, supply equals demand.](figures/fig01_demand_supply.svg)

Against 2026, median FTE demand is about unchanged (0%) in 2035, +11% in 2045 and
+23% in 2066. This is demand after the market adjustment, which pulls it toward supply, so the two
medians in Figure 1 converge partly by construction; before the adjustment the median workload is
+4% in 2035 and +10% in 2045 (80%:
−40% to +46%). Baseline workload rises +31% by 2045 without further
AI.<sup>[§7.7](#sec-baseres "Method / evidence for this claim")</sup> Supply is the most predictable part for about a decade, because those cohorts are already in training
(completion, retirement and hours remain uncertain): relative to 2026 supply, the median index is 1.08 in 2035
(≈41,519 radiologists) and 1.20 in 2045.<sup>[§4.5](#sec-supply "Method / evidence for this claim")</sup>

<a name="sec-balance"></a>
### 7.2 The supply/demand balance

![Figure 2. Supply ÷ demand. Below 1 is a shortage; above 1.10 meaningful oversupply.](figures/fig02_ratio.svg)

![Figure 4. Probability of adverse outcomes over time.](figures/fig04_probabilities.svg)

Year by year, the median ratio shows the shortage easing by 2030 and the market staying close to balance afterward (median ratio
1.02 in 2035 and 1.02 in 2045), because the market adjustment absorbs moderate
imbalances. The tails remain: the probability of meaningful oversupply rises from 4% (2030) to
23% (2035), 28% (2045) and 30% (2055), and a
shortage worse than 10% has probability 10% in 2045. The market adjustment uses most of its limit in
those tails: its median is 0% in 2045 (80%: -14% to 21%
of demand).

<a name="sec-aiprod"></a>
### 7.3 AI productivity and autonomy

![Figure 3. AI productivity multiplier and AI-first/autonomous share.](figures/fig03_ai.svg)

![Figure 10. The regulatory pipeline by autonomy tier. Adoption dates are on the unaccelerated clock: a shortage speeds adoption in the simulation, so in shortage futures 50% adoption comes somewhat earlier than shown.](figures/fig10_pipeline.svg)

| Tier | Capable | Validated | FDA-authorized | Paid & liability-accepted | 50% of eventual adoption |
|---|---|---|---|---|---|
| Tier 1 — normal radiographs & negative screens | 2023 (2022–2023) | 2026 (2024–2029) | 2029 (2027–2033) | 2033 (2029–2044) | 2038 (2033–2049) |
| Tier 2 — other radiographs, screening mammography, standardized follow-up | 2030 (2027–2040) | 2035 (2030–2045) | 2038 (2032–2050) | 2044 (2035–2061) | 2049 (2038–2067) |
| Tier 3 — most CT, MRI, US & NM | 2038 (2030–2062) | 2044 (2034–2068) | 2050 (2037–2075) | 2059 (2042–2090) | 2064 (2045–2096) |
| Tier 4 — hardest remaining work | 2049 (2034–2091) | 2057 (2038–2099) | 2064 (2043–2107) | 2077 (2049–2125) | 2081 (2052–2131) |

Tier 1 is typically payable in the early 2030s, but tier 3 (complex cross-sectional work, where most radiologist time goes)
only in the 2050s. The upper tail of productivity (P90 2.99× in 2045) comes from the
transformative branch.<sup>[§7.5](#sec-regimes "Method / evidence for this claim")</sup>

<a name="sec-jevres"></a>
### 7.4 Jevons accounting: does AI-induced demand offset AI productivity?

![Figure 5. Labor saved versus AI-induced demand by channel (left) and the offset ratio (right).](figures/fig05_jevons.svg)

| | 2030 | 2035 | 2045 | 2055 | 2066 |
|---|---|---|---|---|---|
| Labor saved by AI productivity (mean, share of 2026 FTE) | 0.090 | 0.260 | 0.438 | 0.555 | 0.668 |
| ↳ induced: Cheaper interpretation (price) | +0.004 | +0.008 | +0.011 | +0.013 | +0.014 |
| ↳ induced: Faster turnaround & availability | +0.009 | +0.019 | +0.028 | +0.032 | +0.038 |
| ↳ induced: Scanner throughput / latent demand | +0.014 | +0.026 | +0.038 | +0.043 | +0.048 |
| ↳ induced: New applications & screening | +0.024 | +0.044 | +0.072 | +0.090 | +0.107 |
| ↳ induced: Incidental findings & follow-up | +0.005 | +0.013 | +0.021 | +0.025 | +0.027 |
| ↳ induced: New radiologist tasks | +0.004 | +0.017 | +0.056 | +0.074 | +0.083 |
| ↳ induced: Utilization management (AI) | −0.011 | −0.021 | −0.024 | −0.024 | −0.025 |
| ↳ induced: Scope shift to non-radiologists | −0.002 | −0.006 | −0.019 | −0.031 | −0.040 |
| **Net AI-induced demand (mean)** | 0.046 | 0.100 | 0.184 | 0.223 | 0.253 |
| Offset ratio, induced ÷ saved: median (P10–P90) | 0.47 (0.03–1.06) | 0.39 (0.15–0.74) | 0.49 (0.17–0.85) | 0.48 (0.15–0.83) | 0.44 (0.15–0.77) |
| Ratio of means | 0.51 | 0.38 | 0.42 | 0.40 | 0.38 |
| **P(true Jevons paradox: induced > saved)** | 11.7% | 2.5% | 4.4% | 4.0% | 2.8% |

* Induced demand offsets a median 39% (2035), 49% (2045) and 44% (2066) of the
  labor AI saves. A true Jevons paradox occurs in 2.5% of worlds in 2035 and
  4.0% in 2055. Early on (2030) it is more common (12%) because throughput
  gains can arrive before reading-time savings.
* Cheaper interpretation is the weakest channel. The professional fee is about 10%–30% of an exam's all-in price
  <a name="c99-2"></a><sup>[99](#ref-99)</sup>, and demand is price-inelastic (≈−0.2) <a name="c100-2"></a><a name="c101-2"></a><sup>[100](#ref-100),[101](#ref-101)</sup>, so halving interpretation cost adds
  roughly 1%–2% more exams.
* The large channels are new applications, new radiologist tasks, throughput/latent demand and faster turnaround: the
  "reinstatement" and "new work" mechanisms <a name="c25-3"></a><a name="c27-3"></a><sup>[25](#ref-25),[27](#ref-27)</sup>. Recent literature suggests AI tends to
  *add* radiologist work <a name="c72-3"></a><sup>[72](#ref-72)</sup>. Capacity limits remove on average 12% of potential
  induced exams in 2045.
* In Bessen's terms <a name="c26-2"></a><sup>[26](#ref-26)</sup>, radiologist demand behaves like a mature, fairly inelastic market.

<a name="sec-regimes"></a>
### 7.5 AI-progress regimes

![Figure 11. Median demand by AI-progress regime.](figures/fig11_regimes.svg)

Figure 11 compares median FTE demand across the four regimes against overall supply.

| AI regime | Weight | Timeline multiplier M | Median demand 2035 / 2045 / 2055 | AI productivity 2045 | AI-first share 2045 | P(oversupply) 2035 / 2045 / 2055 |
|---|---|---|---|---|---|---|
| Stall | 26% | 1.6–3.0 | 1.04 / 1.14 / 1.24 | 1.22× | 5% | 2% / 12% / 13% |
| Trend | 40% | ≈0.65–1.6 (median 1) | 1.02 / 1.14 / 1.22 | 1.35× | 7% | 6% / 12% / 14% |
| Fast | 13% | 0.40–0.65 | 1.01 / 1.12 / 1.19 | 1.41× | 9% | 9% / 13% / 19% |
| Transformative | 21% | 0.25–0.45 + ceilings lifted | 0.80 / 0.72 / 0.65 | 2.96× | 40% | 92% / 90% / 89% |

Excluding the transformative branch, the 2045 oversupply probability is 12%, and the
probability that 2045 demand is below 80% of today's is <1%. Inside the transformative branch,
structural demand before the market adjustment falls below half of today's level in 24% of futures
in 2045 and 40% in 2066, compared with 9% and
23% after the adjustment returns work to radiologists (median +19% in 2055).
Two residual terms also cushion the floor: AI oversight and new radiologist tasks together account for 35%
of remaining 2066 demand in transformative futures (`tai_no_surplus` in §8.4 tests switching off surplus return inside this branch).

<a name="sec-tasks"></a>
### 7.6 How the job changes

![Figure 8. Task composition of radiologist working time (mean across worlds).](figures/fig08_composition.svg)

Figure 8 shows how mean radiologist working time shifts across tasks from 2026 to 2066. By 2045, interpretation and drafting fall from 60% to 46% of the workday, while consultation, procedures, AI oversight and new tasks expand to make up the rest—an implication of the task ceilings in §4.2 rather than an independent finding.

| Task | 2026 | 2035 | 2045 | 2055 | 2066 |
|---|---|---|---|---|---|
| Interpretation / reporting | 42% | 41% | 36% | 32% | 29% |
| Measurement & report drafting | 18% | 12% | 10% | 9% | 8% |
| Clinical synthesis & consultation | 13% | 13% | 14% | 14% | 15% |
| Administrative (protocoling, QA) | 15% | 13% | 12% | 13% | 13% |
| Physical / procedural | 12% | 16% | 16% | 17% | 17% |
| AI oversight (new task) | <1% | 4% | 6% | 8% | 9% |
| Other new radiologist tasks | 0% | 2% | 6% | 8% | 8% |

<a name="sec-baseres"></a>
### 7.7 Baseline demand without further AI

![Figure 9. Baseline radiologist workload with AI frozen at 2026 levels.](figures/fig09_baseline.svg)

Without further AI, workload would grow a median +17% by 2035 and
+43% by 2055 (P10–P90: +5% to
+97%). That growth is one reason the median market stays near balance: AI in the median world
mostly absorbs growth that would otherwise deepen the shortage. It is also the most consequential non-AI input (§8.1).

---

<a name="sec-sensitivity"></a>
## 8. Sensitivity analysis

<a name="sec-tornado"></a>
### 8.1 Which assumptions move the forecast?

Each assumption group is pinned at its 10th and then its 90th percentile while all other inputs keep their distributions
(the main run's 40,000 draws, common random numbers, so the reference row is the headline). The percentile is that of
the group as a whole among futures consistent with events: a group is placed at the setting its members typically take where a
combined index of the group sits at that percentile (v2.0.1). Pinning each member at its own percentile instead can describe a
combination events have already ruled out: with the three regulatory lags each at their 10th percentile, an autonomous read
clears the FDA before late 2026 in almost every future, so in v2.0 only 26 of 16,000 survived and that row was noise. Every row now
keeps at least 51% of the draws. A group's tail is still a tail: for future imaging utilization, the 10th- and 90th-percentile settings move
all three of its inputs together, so the milder prior sets in §8.4 are a better guide to its plausible effect. Bold rows are six commonly debated
assumptions.

![Figure 6. Tornado: median FTE demand in 2045.](figures/fig06_tornado.svg)

![Figure 6b. Tornado: probability of meaningful oversupply in 2045.](figures/fig06b_tornado_oversupply.svg)

| Assumption group (10th → 90th percentile) | Median demand 2035 | Median demand 2045 | Median demand 2055 | P(oversupply) 2035 | P(oversupply) 2045 | P(oversupply) 2055 |
|---|---|---|---|---|---|---|
| AI capability speed | 1.04 → 0.78 | 1.14 → 0.68 | 1.23 → 0.61 | 2% → 95% | 11% → 94% | 14% → 92% |
| **Future imaging utilization** | 0.95 → 1.07 | 1.01 → 1.22 | 1.02 → 1.36 | 30% → 17% | 51% → 16% | 57% → 15% |
| Today's shortage (2026 S/D) | 0.97 → 1.03 | 1.07 → 1.13 | 1.14 → 1.20 | 22% → 25% | 26% → 30% | 29% → 31% |
| Assistive-AI time savings | 1.02 → 0.99 | 1.12 → 1.09 | 1.19 → 1.14 | 21% → 26% | 26% → 31% | 29% → 33% |
| **Regulatory delay** | 1.00 → 1.01 | 1.09 → 1.12 | 1.15 → 1.19 | 25% → 22% | 32% → 24% | 34% → 27% |
| **New imaging applications** | 0.99 → 1.02 | 1.09 → 1.12 | 1.16 → 1.19 | 25% → 21% | 30% → 25% | 32% → 28% |
| Residency slot growth | 1.00 → 1.00 | 1.10 → 1.12 | 1.15 → 1.21 | 23% → 23% | 26% → 30% | 27% → 35% |
| Demographics | 1.00 → 1.01 | 1.10 → 1.11 | 1.16 → 1.19 | 24% → 22% | 30% → 26% | 32% → 28% |
| **Scanner throughput & capacity** | 1.00 → 1.01 | 1.10 → 1.11 | 1.17 → 1.18 | 25% → 22% | 30% → 27% | 31% → 30% |
| Attrition | 1.01 → 1.00 | 1.11 → 1.10 | 1.18 → 1.17 | 24% → 23% | 29% → 28% | 31% → 30% |
| **AI-first / autonomous adoption** | 1.01 → 1.00 | 1.11 → 1.10 | 1.18 → 1.16 | 23% → 23% | 27% → 29% | 29% → 32% |
| Price elasticity & pass-through | 1.00 → 1.01 | 1.10 → 1.11 | 1.17 → 1.18 | 24% → 22% | 29% → 27% | 31% → 30% |
| Market adjustment | 1.00 → 1.00 | 1.10 → 1.11 | 1.16 → 1.18 | 24% → 23% | 34% → 24% | 38% → 24% |
| Shortage-driven AI adoption | 1.01 → 1.00 | 1.10 → 1.11 | 1.17 → 1.17 | 23% → 23% | 29% → 28% | 30% → 30% |
| **Residency adjustment** | 1.00 → 1.00 | 1.11 → 1.10 | 1.18 → 1.17 | 23% → 23% | 29% → 27% | 32% → 28% |
| *All assumptions at their sampled distributions (reference)* | 1.00 | 1.11 | 1.17 | 23% | 28% | 30% |

* **Future imaging utilization** is the most important named assumption. It moves the 2045 oversupply probability from
  51% to 16%.
* **AI capability speed** is the largest single driver, mostly through whether a world falls in the transformative branch.
* **AI-first adoption** and **regulatory delay** matter mainly after 2040.
* **New applications** and **scanner throughput** shift median 2045 demand by about
  3 and 1
  points of the 2026 level between their low and high settings (the market adjustment absorbs most of what they add).
* **Market adjustment** (fitted to data since v1.8; low and high settings draw posterior rows from the 5th–15th and 85th–95th percentiles of the surplus-side limit, so the other market quantities keep their distribution given that limit) moves the 2045 oversupply probability from 34%
  (slow adjustment, low limit) to 24% (fast, high limit) but barely changes median
  demand: it trims the tails.
* **Residency adjustment** barely matters before 2045. New entrants are about 3.6% of the
  workforce a year and training takes six years, so the pipeline corrects slowly.

<a name="sec-eta"></a>
### 8.2 Variance-based sensitivity

The correlation ratio $\eta^2=\operatorname{Var}(E[Y\mid X])/\operatorname{Var}(Y)$ estimates first-order variance shares.
With correlated inputs it includes effects carried by correlated parameters.

![Figure 7. η² for the top parameters.](figures/fig07_eta2.svg)

| Rank | Parameter | Evidence | η² demand 2035 | η² demand 2045 | η² demand 2055 | η² S/D 2045 | Spearman ρ (demand 2045) |
|---|---|---|---|---|---|---|---|
| 1 | AI progress speed (timeline multiplier M, incl. regime) (`ai_u`) | S | 0.53 | 0.52 | 0.53 | 0.49 | +0.48 |
| 2 | Per-capita (age/sex-adjusted) utilization growth, 2026 (`util_g0`) | S | 0.15 | 0.14 | 0.16 | 0.14 | +0.51 |
| 3 | Long-run per-capita utilization growth (asymptote) (`util_ginf`) | S | 0.07 | 0.10 | 0.15 | 0.11 | +0.43 |
| 4 | Max time saved on interpretation by assistive AI (radiologist still reads) (`m_interp`) | A | 0.09 | 0.07 | 0.07 | 0.06 | -0.26 |
| 5 | Max time saved on administrative work (protocoling, QA, scheduling) (`m_admin`) | A | 0.07 | 0.06 | 0.06 | 0.05 | -0.22 |
| 6 | Max time saved on measurement & report drafting (`m_draft`) | A | 0.07 | 0.06 | 0.06 | 0.05 | -0.22 |
| 7 | Max time saved on clinical synthesis/consultation/communication (`m_consult`) | A | 0.06 | 0.05 | 0.06 | 0.05 | -0.20 |
| 8 | AI-driven acquisition throughput gain at maturity (faster scans, auto-positioning) (`thru_H`) | A | 0.05 | 0.05 | 0.06 | 0.05 | -0.19 |
| 9 | Eventual uptake of tier-2 autonomy (`amax2`) | S | 0.05 | 0.05 | 0.05 | 0.05 | -0.19 |
| 10 | Max time saved on physical/procedural work (`m_proc`) | S | 0.05 | 0.05 | 0.05 | 0.04 | -0.18 |

Excluding the transformative branch, per-capita utilization dominates:

| Rank | Parameter | Evidence | η² demand 2035 | η² demand 2045 | η² demand 2055 | η² S/D 2045 | Spearman ρ (demand 2045) |
|---|---|---|---|---|---|---|---|
| 1 | Per-capita (age/sex-adjusted) utilization growth, 2026 (`util_g0`) | S | 0.52 | 0.50 | 0.50 | 0.46 | +0.72 |
| 2 | Long-run per-capita utilization growth (asymptote) (`util_ginf`) | S | 0.26 | 0.37 | 0.46 | 0.36 | +0.62 |
| 3 | Growth in radiologist work per exam (complexity, images/study), 2026 (`cmplx_g0`) | A | 0.11 | 0.12 | 0.12 | 0.11 | +0.34 |
| 4 | AI-enabled utilization management (order decision support, payer AI prior auth) (`um_max`) | A | 0.10 | 0.09 | 0.09 | 0.08 | -0.29 |
| 5 | New AI-enabled imaging applications by 2066 (share of baseline work, before capacity limits) (`new_max`) | S | 0.05 | 0.07 | 0.06 | 0.07 | +0.26 |
| 6 | Max time saved on interpretation by assistive AI (radiologist still reads) (`m_interp`) | A | 0.04 | 0.02 | 0.02 | 0.01 | -0.13 |
| 7 | Supply ÷ demand for radiologist FTEs in 2026 (from the market fit) (`ratio0`) | A | 0.03 | 0.02 | 0.01 | 0.01 | +0.18 |
| 8 | Shortage-side adjustment limit (from the market fit) (`adj_max`) | A | 0.01 | 0.02 | 0.01 | 0.02 | -0.07 |

<a name="sec-evshare"></a>
### 8.3 How much of the uncertainty is subjective?

![Figure 12. Reduction in the 80% interval if each evidence class were known exactly.](figures/fig12_evidence.svg)

Pinning all 32 subjective parameters at their medians narrows the 80% interval for 2045 demand by
80% and for the 2045 supply/demand ratio by 87%.
Pinning the anchored parameters widens it by 2%. No sampled input is graded purely empirical
(the empirical anchors enter as fixed calibration targets without propagated uncertainty), so most of the spread (pinning the subjective
inputs narrows the demand interval by 69%–80%) comes from purely subjective inputs and nearly all of it
involves judgment. The attribution is not additive.
Pinning the anchored inputs changes the 2045 supply ÷ demand interval by 9%
(wider; widening is possible because the attribution is not additive), although two measurable quantities,
today's per-person imaging growth and today's shortage, are large drivers of the oversupply probability and worth measuring
better. Note that this attribution measures the width of the demand interval, not the oversupply probability. What would
also sharpen it is information about AI, regulation and
future imaging use, which is why §9.3 is framed around signposts.

<a name="sec-robust"></a>
### 8.4 Beyond parameter uncertainty: alternative priors and model structures

A Monte Carlo simulation propagates uncertainty *within* a model. More simulations reduce numerical noise, but they cannot
correct errors shared by every simulated future, and possibilities the equations exclude contribute nothing. We therefore
separate three kinds of uncertainty:

1. **Numerical (Monte Carlo) error.** With 20,440 futures, the standard error of a probability near 30% is about
   0.3 percentage points, and re-running with other random seeds moves the headline
   probabilities by about half a point. Small next to the differences between assumptions below.
2. **Parameter uncertainty.** The distributions in Appendix A; everything in §7 reflects it.
3. **Choice of priors and of model structure.** Tested here.

**Alternative prior sets.** The same simulated futures are importance-reweighted so that the most consequential subjective
inputs follow different, separately motivated priors (effective sample sizes stay above 5,942). *Superforecasters,
mid-2025:* the panel's superforecasters in its first wave, the most skeptical recent group forecast (slow 37%, moderate 49%,
rapid 14%), mapped to the regimes as in §4.6 <a name="c34-2"></a><sup>[34](#ref-34)</sup>. *AI Futures Project:* transformative AI 60% likely, from that group's
August 2026 model, which puts superhuman AI researchers at a median of late 2028 and 90% by 2037 <a name="c32-3"></a><a name="c112-2"></a><sup>[32](#ref-32),[112](#ref-112)</sup>; the
split of the other 40% (5/25/10) is a judgment. *Imaging restraint:* per-capita imaging growth centered on 0.4%/yr, close to claims-based trends, plus Medicare cost
pressure and appropriateness rules <a name="c109-2"></a><sup>[109](#ref-109)</sup> (v1.5 used 0.6%/yr). *Imaging growth:* centered on 1.8%/yr, what the history
reconstruction implies for 2022–2026 and near recent CT growth <a name="c71-3"></a><a name="c80-2"></a><sup>[71](#ref-71),[80](#ref-80)</sup>.
*Medicare's imaging trend continues:* centered on 2.1%/yr, which with work per exam matches the 2.5%/yr that claims show for
Medicare beneficiaries (§6.4).
*Residency growth slows:* positions grow only about 0.5%/yr as GME caps bind. *Residency growth continues:* positions grow
1.9%/yr, the 2010–2025 pace <a name="c110-7"></a><sup>[110](#ref-110)</sup> (both exact reweights, since that
input has no factor loadings). Two *corner* sets change both AI and imaging priors at once (superforecasters with imaging growth; the AI Futures Project with imaging restraint), because
single changes understate how far the answer can move when assumptions err in the same direction.

**Alternative model structures.** The main model fixes several things by construction, so 25 alternatives are
re-simulated from the same draws:

* *No radiologist on AI-first reads:* in every tier, AI-first reads need no radiologist time at all (no audit or sign-off),
  rather than about a fifth of the usual time (2% in the transformative branch).
* *Tiers automated in any order:* capability dates are assigned to tiers at random in each future and regulatory lags are
  equal across tiers, so AI may master some complex CT tasks before simpler radiographs.
* *3× unforeseen new demand:* three times the new AI-enabled applications and twice the new radiologist tasks, standing in
  for channels such as image-derived biomarkers that are hard to forecast from current utilization.
* *Stronger payer pushback:* twice the AI-enabled utilization management and scope shift to other clinicians.
* *New uses not capped by scanners:* new AI-enabled uses (such as opportunistic screening of existing CTs) bypass the scanner and
  technologist capacity cap.
* *High-efficiency assistive AI without transformative AI:* in the fast regime and the upper half of trend, radiologist-in-the-loop
  drafting and triage cleared as assistive devices push the interpretation and drafting ceilings to 55% and 80%, with no autonomous
  label: 14% / 18% /
  17% oversupplied in 2035 / 2045 / 2055 without the transformative branch
  (main model 5% / 12% / 15%), and
  30% / 33% /
  32% across all futures.
* *High-efficiency assistive AI + surpluses not absorbed* (two-change combination, excluded from single-change bounds): combines `hi_assist` with `shortage_only`, testing corporate AI drafting deployments when clinical turf does not return to radiologists:
  23% / 42% /
  40% outside the transformative branch and
  38% / 54% /
  52% across all futures.
* *No surplus return in transformative AI:* inside the transformative branch, surpluses are not absorbed (work never returns to radiologists when AI automates cognitive work; other regimes unchanged):
  2045 oversupply 30% and P(demand < 50%) 5% in 2045 (9% in 2055).
* *Scope shift with assistive AI (earlier):* reads shift to non-radiologists (point-of-care ultrasound, AI-assisted primary/emergency reads) on the assistive-adoption clock (`adopt_mid + 4`) rather than waiting for tier-2 autonomous readiness:
  29% in 2045.
* *Integrated IR and NM positions keep growing:* steps IR and nuclear-medicine entrants to 248 in 2026 and grows them at the DR slot-growth rate rather than holding them flat at 228:
  30% in 2045.
* *Surplus absorption capped at 10%:* in a surplus, work returns to radiologists only up to 10% above today's level of their
  work, a bound one external review proposed for backfill without reclaiming work from other specialties:
  31% in 2045.
* *Checks from Medicare claims* (§6.4): surplus absorption capped at all the imaging other clinicians read in 2025
  (28% in 2045), or at the non-cardiac part of it
  (30%); the market's speed refitted to the measured shift of work between specialties
  (33%); speed and recent imaging growth both refitted, with the measured cap
  (32%).
* *AI-first reading spreads half as fast* as the four technologies its timing comes from, once cleared and paid for:
  27% in 2045.
* *No shortage-driven AI speed-up:* a shortage no longer speeds AI adoption, so the market adjustment is the only response to one
  (the overlap check in §4.7): 29% in 2045.
* *Market fitted without the hires series:* the market speed, limits and today's balance refitted without the hires-per-graduate
  series, the weakest proxy (§10): 30% in 2045.
* *No shortage today:* supply ÷ demand in 2026 drawn from 0.95–1.03 instead of the fitted 0.90–0.97 (80%), since the fit
  nearly rules out a balanced market today.
* *No market adjustment:* shortages and surpluses persist until residency positions and entry respond, as in version 1.5, with
  today's balance still from the fit with the adjustment on. The history test disfavors this structure (§6.3), but it shows how
  much the adjustment matters: the 2045 oversupply probability is
  41% instead of 28%, and a meaningful shortage
  27% instead of 10%.
* *Surpluses not absorbed:* the market closes shortages as fitted but work does not flow back to radiologists in a surplus.
  2045 oversupply 46%, 2055 49%.
* *Adjustment limits at most 0.15,* about the largest imbalance measured since 1995: 31% in 2045.
* *Adjustment limits at their caps:* every imaging study non-radiologists read could move to radiologists in a surplus (0.41),
  and 0.5 on the shortage side: 24% in 2045.
* *Adjustment starts from zero in 2026,* as in v1.7, rather than its fitted 2026 state: 28% in 2045.
* *Transformative boost waits for regulation:* in the main model, the transformative regime raises assistive time-saving
  ceilings (interpretation up to 70%, drafting up to 90%) without passing the validation, FDA and payment pipeline that gates
  AI-first reading. That boost drives much of the transformative branch's near-certain oversupply in 2035. In this variant the
  extra savings count as de facto autonomy and phase in only as the tier-3 pipeline clears and hospitals adopt; the 2035
  headline falls from
  23% to 7%.

**Counterfactuals: how much of the risk comes from AI?** Two further runs are not alternatives but decompositions: *no further
AI in radiology* (radiology AI frozen at its 2026 level; alternative diagnostics such as AI-ECG still displace some imaging, so
this is not a world without AI anywhere) and *assistive AI only* (no AI-first reading). Without further AI, meaningful oversupply has
probability 0.2% in 2035, 4% in
2045 and 8% in 2055. In this world today's shortage mostly deepens (a meaningful
shortage in 21% of futures in 2045, despite the market adjustment); oversupply arises
only where per-person imaging grows slowly. With assistive AI only it is 22%,
22% and 18%.
So nearly all of the oversupply risk comes from AI: assistive AI drives it before 2045 (mostly in the transformative regime),
and AI-first reading adds the rest after 2045; without further AI only
26% of the 2055 risk would remain.

![Figure 14. P(meaningful oversupply) in 2035, 2045 and 2055 under alternative prior sets and model structures.](figures/fig14_robustness.svg)

| Prior set or structure | P(oversupply) 2035 | P(oversupply) 2045 | P(oversupply) 2055 | P(Jevons) 2045 | Median demand 2045 |
|---|---|---|---|---|---|
| Prior: This site's assumptions | 23% | 28% | 30% | 4% | 1.11 |
| Prior: Superforecasters, mid-2025 | 16% | 23% | 25% | 5% | 1.12 |
| Prior: AI Futures Project | 57% | 59% | 60% | 3% | 0.92 |
| Prior: Imaging restraint | 28% | 38% | 41% | 4% | 1.05 |
| Prior: Imaging growth | 19% | 21% | 22% | 5% | 1.15 |
| Prior: Medicare's imaging trend continues | 18% | 18% | 20% | 6% | 1.17 |
| Prior: Residency growth slows | 23% | 27% | 28% | 5% | 1.09 |
| Prior: Residency growth continues | 23% | 28% | 31% | 4% | 1.11 |
| Prior: Lowest-risk combination: superforecasters + imaging growth | 13% | 15% | 17% | 5% | 1.16 |
| Prior: Highest-risk combination: AI Futures Project + imaging restraint | 63% | 67% | 69% | 2% | 0.81 |
| Structure: No radiologist on AI-first reads | 23% | 30% | 34% | 4% | 1.10 |
| Structure: Tiers automated in any order | 18% | 25% | 28% | 4% | 1.11 |
| Structure: Much more new imaging | 20% | 21% | 24% | 29% | 1.14 |
| Structure: Stronger payer pushback | 26% | 32% | 34% | 2% | 1.09 |
| Structure: New uses not capped by scanners | 20% | 26% | 29% | 9% | 1.11 |
| Structure: Transformative boost waits for regulation | 7% | 23% | 30% | 5% | 1.12 |
| Structure: No market adjustment | 25% | 41% | 47% | 4% | 1.10 |
| Structure: Surpluses not absorbed | 29% | 46% | 49% | 4% | 1.05 |
| Structure: Surplus absorption capped at 10% | 23% | 31% | 36% | 4% | 1.10 |
| Structure: No shortage-driven AI speed-up | 22% | 29% | 31% | 5% | 1.10 |
| Structure: High-efficiency assistive AI, no transformative AI needed | 30% | 33% | 32% | 2% | 1.09 |
| Structure: High-efficiency assistive AI + surpluses not absorbed | 38% | 54% | 52% | 2% | 1.00 |
| Structure: No surplus return in transformative AI | 24% | 30% | 32% | 4% | 1.10 |
| Structure: Scope shift with assistive AI (earlier) | 24% | 29% | 29% | 3% | 1.10 |
| Structure: Integrated IR and NM positions keep growing | 23% | 30% | 34% | 4% | 1.11 |
| Structure: Adjustment limits at most 0.15 | 23% | 31% | 34% | 4% | 1.10 |
| Structure: Adjustment limits at their physical caps | 23% | 24% | 23% | 4% | 1.11 |
| Structure: Adjustment starts from zero in 2026 | 23% | 28% | 29% | 4% | 1.11 |
| Structure: Surplus absorption capped at imaging others read today | 23% | 28% | 30% | 4% | 1.11 |
| Structure: Only non-cardiac imaging can return | 23% | 30% | 33% | 4% | 1.10 |
| Structure: AI-first reading spreads half as fast | 22% | 27% | 29% | 5% | 1.11 |
| Structure: Market fitted without the hires series | 24% | 30% | 31% | 4% | 1.10 |
| Structure: Market speed refitted to Medicare claims | 25% | 33% | 34% | 4% | 1.10 |
| Structure: Market speed and imaging growth refitted to Medicare claims | 22% | 32% | 35% | 4% | 1.06 |
| Structure: Little or no shortage today | 26% | 30% | 31% | 4% | 1.14 |
| **Range across rows** | **7%–63%** | **15%–67%** | **17%–69%** | **2%–29%** | |
| Counterfactual: Assistive AI only | 22% | 22% | 18% | 7% | 1.12 |
| Counterfactual: No further radiology AI | <1% | 4% | 8% | 0% | 1.18 |

The qualitative conclusions survive: in all of the variants oversupply risk is lower in 2035 than in
2045–2055 (before rounding; the wide-cap variant rounds to 23% in both 2035 and 2055), and regulation and adoption lags matter. The quantitative ones do not: the 2045 oversupply probability spans
18%–59% across single changes and
15%–67% including the corners. The largest single movers are the AI-progress
priors and the market adjustment: removing it, or letting it absorb shortages but not surpluses, roughly doubles the 2045 figure,
more than any other structural change. The Jevons result is also fragile: with three times the new demand, a true Jevons paradox occurs in
29% of futures in 2045. These bands are sensitivity ranges, not
confidence intervals. They cover a chosen set of alternatives, not the full space of plausible structures (for example, a
transformative-AI future that also creates large imaging-derived services needing little scanner time). The market adjustment, today's balance and the pay response are fitted to the measured history (§6.3), hospital adoption
timing to four precedents (§4.3) and the regime weights to an expert panel (§4.6); other structures, such as a full
wage-and-hours labor market or regional markets, remain untested.

**Method check on the reweighting.** Importance reweighting changes one input's marginal, but because inputs share latent
factors it also shifts the correlated inputs. As a cross-check, the two imaging-growth sets were re-simulated with only that
input's marginal changed and the copula unchanged: 2045 oversupply is 34%
(restraint) and 22% (growth), against
38% and 21% reweighted. The
reweighted values are somewhat more extreme, as expected, but tell the same story. One structural feature deserves note: in the transformative branch, extra exams are capped by scanner and
technologist capacity while radiologist time per study falls by about 70% by 2045, so oversupply there is near-certain
and no Jevons outcome appears in the simulated sample (it is not strictly impossible: the new-use and throughput priors have no upper bound). The 2035 headline is therefore close to the transformative weight plus the
non-transformative risk (5%); the market adjustment absorbs only part of the transformative surplus. Similarly, the collapse tail (demand below half of
today's) comes almost entirely from that branch: outside the transformative branch, task ceilings keep 2045 demand
above 80% of today's in nearly every future. Finally, the capacity cap also limits new uses that need no extra scanner time
(such as opportunistic screening of existing CTs); exempting that channel raises P(Jevons, 2045) to
9% and lowers P(oversupply, 2045) to
26%.

---

### 8.5 What changed from v1.9 to v2.0

Each v2.0 change applied one at a time, in order, to the same simulated draws (`model/bridge.py`; consecutive rows differ by one
change). The supply changes are structural repairs that barely move the forecast. Dating tier-1 capability to 2022 cuts the share of
futures consistent with events by half; on its own it would also cut the transformative share, because the regulatory lags then
loaded on AI progress, and the last step removes that link. Changes that only add reporting (the two result layers, the fee
readout, new sensitivities) do not move these numbers.

| Step | Futures kept | Transformative share | P(oversupply) 2035 | 2045 | 2055 | Stall–fast only: 2035 | 2045 | 2055 | Median demand 2045 |
|---|---|---|---|---|---|---|---|---|---|
| v1.9 | 93% | 20% | 23% | 30% | 32% | 5% | 14% | 17% | 1.10 |
| + separate DR and IR/NM entrant streams (no 1.20 factor) | 93% | 20% | 23% | 29% | 31% | 5% | 13% | 16% | 1.09 |
| + age structure and exit hazard fitted to supply history | 93% | 20% | 23% | 30% | 32% | 5% | 14% | 17% | 1.10 |
| + tier-1 capability dated 2022-2023 (was 2025) | 46% | 12% | 16% | 23% | 25% | 5% | 13% | 15% | 1.12 |
| + heavier-tailed validation, FDA and payment lags | 50% | 12% | 16% | 22% | 24% | 5% | 12% | 15% | 1.12 |
| + regulatory lags not tied to AI progress (= v2.0) | 51% | 21% | 23% | 28% | 30% | 5% | 12% | 15% | 1.11 |

<a name="sec-careers"></a>
## 9. What this means at different career stages

### 9.1 When you enter practice, and after

| Where you are in fall 2026 | Typical first attending year* | P(meaningful oversupply) when you start | 10 years in | 20 years in | 30 years in (or 2066) | In at least one year from your start to 2066 | P(meaningful shortage) when you start |
|---|---|---|---|---|---|---|---|
| Pre-med (college junior) | 2038 | 8% / 26% | 13% / 29% | 16% / 31% | 17% / 30% (2066) | 24% / 39% | 11% / 9% |
| Medical student, year 1 | 2036 | 6% / 24% | 12% / 28% | 15% / 30% | 17% / 30% (2066) | 24% / 39% | 11% / 8% |
| Medical student, year 2 | 2035 | 5% / 23% | 12% / 28% | 15% / 30% | 17% / 30% (2065) | 24% / 39% | 11% / 8% |
| Medical student, year 3 | 2034 | 3% / 21% | 12% / 28% | 14% / 30% | 17% / 30% (2064) | 24% / 39% | 11% / 9% |
| Medical student, year 4 | 2033 | 2% / 19% | 11% / 28% | 14% / 30% | 17% / 31% (2063) | 24% / 39% | 12% / 9% |
| Intern (PGY-1) | 2032 | 1% / 15% | 11% / 27% | 14% / 29% | 17% / 31% (2062) | 24% / 39% | 12% / 10% |
| Radiology resident, R1 | 2031 | <1% / 9% | 10% / 27% | 13% / 29% | 16% / 31% (2061) | 24% / 39% | 14% / 11% |
| Radiology resident, R2 | 2030 | <1% / 4% | 10% / 27% | 13% / 29% | 16% / 31% (2060) | 24% / 39% | 15% / 13% |
| Radiology resident, R3 | 2029 | 0% / 1% | 9% / 26% | 13% / 29% | 16% / 31% (2059) | 24% / 39% | 16% / 15% |
| Radiology resident, R4 | 2028 | 0% / <1% | 8% / 26% | 13% / 29% | 16% / 31% (2058) | 24% / 39% | 15% / 14% |
| Fellow | 2027 | 0% / 0% | 8% / 25% | 12% / 28% | 15% / 31% (2057) | 24% / 39% | 11% / 11% |
| Practicing radiologist | 2026 | 0% / 0% | 6% / 24% | 12% / 28% | 15% / 30% (2056) | 24% / 39% | 8% / 8% |

\*Assumes a 1-year fellowship. Each cell is stall, trend and fast AI only / all futures. "Oversupply" means more than 10% excess
radiologist capacity nationally (a convention; §1).

* **Trainees finishing in the next five years** (current residents and fellows) enter a market that is most likely still
  slightly short. The probability of meaningful oversupply is <1% / 4% in 2030.<sup>[§7.2](#sec-balance "Method / evidence for this claim")</sup>
* **Medical students and pre-meds** enter in the mid-to-late 2030s, most likely into a roughly balanced market. Meaningful
  oversupply over a career comes mostly from very fast AI; the extreme outcomes (demand halving, demand falling faster than
  retirements, a severe surplus lasting years) are almost entirely transformative. The model does not allocate jobs among
  people, so it cannot say who would bear a surplus.<sup>[§7.5](#sec-regimes "Method / evidence for this claim")</sup>
* **Over a whole career the chance of meeting a surplus is higher than at any one date.** The table's last column counts
  futures with at least one year of meaningful oversupply between starting practice and 2066: about
  24% / 39% for today's first-year medical students,
  against 12% / 28% at the ten-year mark. Where it happens it is long (about 23 years on average), because most of
  these futures are transformative ones in which the surplus persists.
* **Everyone** should expect the job to change more than headcounts do: drafting, measurement and protocoling shrink, while
  consultation, procedures and AI oversight grow.<sup>[§7.6](#sec-tasks "Method / evidence for this claim")</sup>

<a name="sec-margins"></a>
### 9.2 How a shortage or surplus would be felt: pay and hiring

The model forecasts supply ÷ demand after the market adjustment. A separate readout (`model/labor.py`) translates it into two
things radiologists would notice. It is calibrated on radiology's own history, but it is not a labor-market model: pay does not
feed back into supply or demand.

* **Pay relative to other physicians.** Radiologists' pay rose faster than other physicians' while they were scarce (+4.7%
  against +1.7% for specialists in 2006, about 5% a year over 2001–2006) and fell behind while they were plentiful (−1.6% against
  +4% to +6% for other specialties in 2010; +1.6% against +5.9% for medical specialties in 2014) <a name="c138-2"></a><a name="c141-2"></a><a name="c142-2"></a><sup>[138](#ref-138),[141](#ref-141),[142](#ref-142)</sup>, and outgrew all physicians' by about 4 points a year in 2022, 2024 and 2025 <a name="c11-3"></a><a name="c139-2"></a><a name="c140-2"></a><sup>[11](#ref-11),[139](#ref-139),[140](#ref-140)</sup>. In the 1990s, job ads had tracked radiologists' income relative to all physicians <a name="c158-1"></a><sup>[158](#ref-158)</sup>. A rate model,
  $d\ln(\text{relative pay})/dt=-\beta\ln R$, is estimated jointly with the market history (§6.3), where these six single-year
  differences are among the measurements, each with a 2-point error for sampling and the changing comparison group:
  β ≈ 0.92 (80%: 0.62–1.35), drawn from a lognormal with those percentiles. Through
  v1.7 pay was grouped into eras coded by hand and fitted after the market; using the reported years directly removes the
  recoding the v1.6 check depended on, but pay now helps estimate the market it reads out, so there is no separate pay test.
  A pay index of 0.87 means pay relative to other physicians 13% below its 2026 ratio, not a 13% cut in salary.
  The years behind it had imbalances of only a few percent, so the yearly response is clipped: imbalances beyond ±5% are
  treated as ±5%, although the 40-year horizon and the AI setting remain extrapolations (with ±10%, the 2045 80% range would be 0.48–1.66
  instead of 0.65–1.34). Each year relative pay also closes 5%–20% of
  its gap to a normal level, between today's and about 15% below it (before the 2022–2025 premium); fees, hours and entry
  respond to pay, and without this drift a long surplus would cut pay without limit. Both are judgments.
* **The job market for new graduates**, compared with 2012–13. That was the last surplus: hiring was flat at about the number of
  graduates, with deficits for new graduates <a name="c3-3"></a><a name="c4-2"></a><sup>[3](#ref-3),[4](#ref-4)</sup>. The market history fit puts it at supply ÷ demand
  ≈1.05, so "meaningful oversupply" (1.10) is about twice that surplus.

| | 2030 | 2035 | 2045 | 2055 |
|---|---|---|---|---|
| Radiologist pay ÷ other physicians' pay, 2026 = 1: median (80%) | 1.10 (1.01–1.20) | 1.04 (0.82–1.30) | 0.85 (0.65–1.34) | 0.81 (0.59–1.34) |
| P(relative pay at least 10% below 2026) | <1% | 25% | 56% | 61% |
| P(relative pay at least 10% above 2026) | 51% | 40% | 27% | 23% |
| P(job market at least as weak as 2012–13, supply ÷ demand ≥ 1.05) | 9% | 35% | 39% | 40% |
| P(meaningful oversupply, > 1.10) | 4% | 23% | 28% | 30% |

![Figure 17. Radiologist pay relative to other physicians, 2026 = 1 (left; median, 50% and 80% ranges), and the chance of a job market at least as weak as 2012–13 or of meaningful oversupply (right).](figures/fig17_pay_hiring.svg)

Median relative pay rises while today's shortage lasts and then eases below its 2026 level as the shortage premium erodes,
and the range widens: by 2045 the 80% range runs from 0.65 to 1.34 times the
2026 level, with the deep falls in the transformative branch. In order of likelihood, AI risk would show up as:

1. **Task composition** (near-certain). See §7.6.
2. **Workload intensity** while short. In shortage worlds, productivity gains become more studies per hour rather than shorter
   days, consistent with rising volumes for the busiest radiologists <a name="c69-15"></a><sup>[69](#ref-69)</sup>.
3. **Slower pay growth relative to other physicians** once supply exceeds demand, as in 2007–2014.
4. **Fewer openings for new graduates**, as in the mid-1990s and 2012–2015 <a name="c4-3"></a><a name="c16-7"></a><sup>[4](#ref-4),[16](#ref-16)</sup>. In other
   AI-exposed occupations, early-career employment fell first while experienced workers were unaffected <a name="c73-2"></a><sup>[73](#ref-73)</sup>.
5. **Pressure on practicing radiologists.** Demand falls faster than attrition in some five-year window after 2035 in
   13% of worlds, nearly all of them transformative. Because new
   graduates keep entering, a severe surplus ($R>1.25$) lasts five or more years in
   22% of worlds (6%
   outside the transformative branch). As illustrative arithmetic, a 15% surplus could be absorbed entirely by about
   13% fewer hours each, or by halving new-graduate entry for about
   7 years (entrants are about 3.6% of the
   workforce a year), or by lower pay, most likely in some uneven mix.

**Who keeps AI's time savings?** This is a question of fee policy, analyzed below as a static pass-through readout without
feedback into supply or demand. If fees per exam stay fixed, a
radiologist whose time per exam falls by 26% (the 2045 median) can read
36% more per hour, which raises earnings per hour by the same amount if the work is
there. If fees fall in proportion, as when Medicare revalues codes whose work has shrunk, earnings per hour do not rise, and the
gain goes to payers. Competition among radiologists in a surplus pushes the same way. If AI automates mostly the routine parts of
the job, the remaining work becomes more expert, which tends to support pay but reduce headcount <a name="c28-2"></a><sup>[28](#ref-28)</sup>.

**Fee revaluation readout (v2.0.1).** Medicare already revalues work: its 2026 fee schedule cut work RVUs and the matching
physician time by 2.5% for services not billed by time, an "efficiency adjustment" that falls heavily on imaging <a name="c87-3"></a><sup>[87](#ref-87)</sup>,
and the 2027 final rule (November 2026) kept that adjustment in force <a name="c159-1"></a><sup>[159](#ref-159)</sup> while the conversion factor for
clinicians outside qualifying APMs fell 2.31% as the temporary 2026 increase expired <a name="c160-1"></a><sup>[160](#ref-160)</sup>. The readout makes the
arithmetic explicit for three shares of AI's time savings recaptured through fee cuts: no new uncertain inputs, no feedback into
supply or demand, and no use of the relative-pay readout above, which already responds to supply ÷ demand. With $P$ the work per
radiologist-hour relative to 2026, the fee per unit of work is $1-\pi(1-1/P)$ for a pass-through share $\pi$; holding income
constant takes 1 / fee times the 2026 daily volume and 1 / (fee × $P$) times the 2026 hours; and revenue per radiologist at 2026
hours is fee × $P$ × min(1, $R_{2026}/R$) (corrected in v2.0.2): at 2026 hours a radiologist can complete $P$ times the 2026
work, and a surplus caps that at the work available. In a market as tight as 2026's, fixed fees therefore earn $P$ and full
pass-through earns exactly the 2026 revenue.
Medians, stall–fast futures / all futures:

| Share of AI time savings recaptured by fee cuts | Year | Fee per unit of work | Studies per day for constant income | Hours per day for those studies | Revenue per radiologist at 2026 hours (capped by available work) |
|---|---|---|---|---|---|
| 0% (fees fixed) | 2035 | 1.00 / 1.00 | 1.00 / 1.00 | 0.85 / 0.83 | 1.11 / 1.14 |
| 0% (fees fixed) | 2045 | 1.00 / 1.00 | 1.00 / 1.00 | 0.76 / 0.74 | 1.23 / 1.27 |
| 50% | 2035 | 0.93 / 0.91 | 1.08 / 1.10 | 0.92 / 0.90 | 1.03 / 1.04 |
| 50% | 2045 | 0.88 / 0.87 | 1.14 / 1.15 | 0.86 / 0.85 | 1.08 / 1.10 |
| 100% (fees fall with time saved) | 2035 | 0.85 / 0.83 | 1.17 / 1.21 | 1.00 / 1.00 | 0.95 / 0.93 |
| 100% (fees fall with time saved) | 2045 | 0.76 / 0.74 | 1.32 / 1.36 | 1.00 / 1.00 | 0.94 / 0.92 |

With fees fixed, AI lets radiologists read the same volume in 0.76 /
0.74 of their 2026 hours by 2045; with full pass-through, hours stay where they are and
the same income needs 1.32 / 1.36
times the 2026 daily volume, the workload-intensity margin that fee policy, not headcount, would move first. Revenue per
radiologist at 2026 hours in 2045 is 1.23 / 1.27 of its 2026 level with fixed fees and
0.94 / 0.92 with full pass-through: who captures AI's time savings matters more to earnings than the surplus cap,
which binds only where supply outruns demand. The readout splits savings strictly between radiologists and payers; in practice, AI vendor software fees (per-study SaaS or separate Medicare SaaS payments) and corporate or private-equity consolidation represent a third claim that can compress radiologist net income before headcount or Medicare fees change.

<a name="sec-signposts"></a>
### 9.3 What would make the forecast more optimistic or pessimistic

| If we observe… | Share of simulated worlds | P(oversupply) 2035 | P(oversupply) 2045 | P(oversupply) 2055 | Median demand 2045 |
|---|---|---|---|---|---|
| All simulated futures | 100% | 23% | 28% | 30% | 1.11 |
| AI saves >15% of radiologist time by 2031 | 24% | 80% | 78% | 78% | 0.77 |
| AI saves <5% of radiologist time by 2031 | 30% | 2% | 12% | 14% | 1.14 |
| AI-first reading exceeds 5% of interpretive work by 2033 | 5% | 56% | 60% | 60% | 0.83 |
| AI-first reads paid for through tier 2 (all radiographs & screening) before 2035 | 10% | 79% | 83% | 80% | 0.69 |
| AI-first reads not paid for through tier 2 until after 2045 | 48% | 7% | 13% | 14% | 1.14 |
| Per-person imaging growth in the top third (≥1.7%/yr in 2026) | 33% | 18% | 17% | 17% | 1.19 |
| Per-person imaging growth in the bottom third (≤0.8%/yr in 2026) | 33% | 31% | 44% | 47% | 1.03 |
| Many new AI-enabled imaging uses (top third)† | 33% | 35% | 37% | 38% | 1.10 |
| Few new AI-enabled imaging uses (bottom third)† | 33% | 13% | 23% | 25% | 1.10 |
| Transformative-AI regime | 21% | 92% | 90% | 89% | 0.72 |
| Any regime except transformative AI | 79% | 5% | 12% | 15% | 1.14 |

†Futures with many new AI uses are mostly fast-AI futures, where AI also saves more time, so they show *more* oversupply despite the extra imaging; these are signals, not levers.

* **Pessimistic signals:** prospective multi-site evidence of ≥15% real-world time savings from generative reporting by about
  2030; FDA authorization of autonomous reads for any U.S. exam class <a name="c12-5"></a><sup>[12](#ref-12)</sup>; payment for AI-only reads or liability
  safe harbors <a name="c64-3"></a><sup>[64](#ref-64)</sup>; per-capita imaging flattening under payer cost pressure (Medicare's Hospital Insurance trust fund, which pays hospitals
  under Part A, is projected to be depleted in 2033 <a name="c109-3"></a><sup>[109](#ref-109)</sup>; physician and outpatient imaging is paid under Part B,
  which has no such date, so this is a sign of budget pressure, not a scheduled cut); DR positions passing about 1,400 a year; frontier AI reliably completing multi-day clinical reasoning
  tasks <a name="c31-2"></a><sup>[31](#ref-31)</sup>; further Medicare efficiency adjustments or RVU revaluations aimed at high-volume CT and MR codes, which
  recapture AI's time savings before headcount moves <a name="c87-4"></a><sup>[87](#ref-87)</sup>; multi-site real-world drafting time savings of 15% or more
  for CT under assistive (radiologist-in-the-loop) clearance, which needs no autonomous FDA label.
* **Optimistic signals:** real-world AI time savings staying in single digits <a name="c49-2"></a><a name="c51-2"></a><sup>[49](#ref-49),[51](#ref-51)</sup>; autonomous
  products stalling at FDA, liability or payment; continued strong CT growth <a name="c71-4"></a><sup>[71](#ref-71)</sup>; screening and opportunistic
  imaging scaling with radiologists in the loop <a name="c106-2"></a><a name="c107-2"></a><sup>[106](#ref-106),[107](#ref-107)</sup>; AI creating paid radiologist-led services.

---

<a name="sec-limits"></a>
## 10. Limitations

* **National aggregate.** The model has no geography, subspecialty mix, practice type or teleradiology. The shortage is local
  and uneven <a name="c69-16"></a><a name="c81-13"></a><sup>[69](#ref-69),[81](#ref-81)</sup>.
* **Supply is a pooled workforce.** Stock, entrants and the supply projection describe diagnostic, interventional and
  nuclear-medicine radiologists together, while the pipeline response is modeled for DR positions only; IR and NM positions are held
  at their 2024 level (relaxed in the `ir_growth` sensitivity, §8.4). The model also omits the ABR Alternate Pathway for international medical graduates, which can add experienced radiologists on a faster clock than domestic residencies. The fitted age structure balances supply-history sources that disagree (§6.3). A DR-only model would need
  DR-only counts of stock, exits and demand, which the sources do not publish.
* **The hiring series is a weak proxy.** The ACR surveys' hires include radiologists moving between jobs as well as new
  graduates' first jobs, and some years' values are hiring plans rather than realized hires. Refitting the market without that series gives a 2045 oversupply
  probability of 30% (§8.4); the shift in each fitted quantity when any one
  series is left out is in `outputs/market_fit.json` (leave_one_out).
* **The transformative branch is our mapping, not the panel's forecast.** The panel gave probabilities for general AI
  scenarios; turning its rapid-progress scenario into a radiology branch with lifted task ceilings, high eventual AI-first
  uptake and shorter institutional lags is our judgment, and that branch supplies
  66% of 2045 oversupply. Holding the within-branch risks fixed, the 2045
  oversupply probability for a branch weight $w$ is about
  0.119 + 0.778$\,w$.
* **Pay is a readout, not an equilibrium.** $R$ drives a pay index calibrated on history (§9.2), but pay does not feed back into
  supply or demand, and hours are not modeled separately. Fee policy (who keeps AI's time savings) is analyzed as a static
  pass-through readout (§9.2), without behavioral feedback into supply or demand.
* **The headline depends on surpluses being absorbed.** The market adjustment's speed and limit are bounded by history only from
  below (§4.7, §6.3), so the posteriors of $b_{\text{down}}$ and $b_{\text{up}}$ largely reflect their uniform priors above roughly 0.1. The surplus-side limit's upper end comes from a physical cap, and that side rests mostly on one
  transition (2013–2018), even though modern non-radiologist Medicare imaging is concentrated in specialty-owned modalities (echocardiography, OB/GYN ultrasound, bedside POCUS, office MSK) unlikely to return to radiologists (in 2025 the non-cardiac part was 15% of radiologists' work, and the measured shift between specialties since 2010 was about half the fitted one or less, §6.4). Moreover, assistive AI could accelerate scope shift to non-radiologists before autonomous readiness (`early_scope_shift` in §8.4). If surpluses are not absorbed, the 2045 oversupply probability is
  46% instead of 28% (§8.4). Applying limits learned from
  imbalances of about ±15% to AI-driven shifts several times larger is an extrapolation.
* **Baseline capacity and software-vendor fee capture are unmodeled.** Scanner and technologist capacity caps AI-induced exam growth (`G_pot` in §4.4) but does not cap baseline per-capita utilization growth (`B(t)`). And the fee readout (§9.2) splits time savings solely between radiologists and payers, omitting AI vendor SaaS fees and practice-level margin capture.
* **Pay rests on few, mild imbalances.** The pay response is estimated from six single years with imbalances of a few percent,
  is capped beyond ±5%, and depends on two judgments (the drift speed and the normal level).
* **The starting point is inferred, not measured.** The 2026 ratio (median 0.94) comes from the
  market history fit (§6.3), which for recent years rests mainly on measured pay and on the growth drivers. A milder starting shortage (0.97) raises the 2045 oversupply probability
  from about 28% to 30%.
* **Regulatory timing and conditioning.** Tier-1 capability is dated 2022–2023, matching the European evidence; for that to be
  consistent with no U.S. autonomous authorization by late 2026, the validation, FDA and payment lags need heavier tails than v1.9
  assumed, and conditioning keeps 51% of the simulated futures. The archived FDA and payment predictions (§10.1)
  test those tails. All results drop the futures already contradicted by events (an FDA-authorized autonomous radiology read before
  late October 2026, year 2026.8 in the model); the effective transformative-AI weight is 21%.
* **Partial equilibrium inside the transformative branch.** Residency pipelines, Medicare fees and pay relative to other
  physicians are the setting of this model; in a world of very rapid general AI progress they are unlikely to stay as they are,
  and other cognitive specialties would be disrupted at the same time. Results are therefore also reported without that branch.
* **Structure is only partly tested.** §8.4 tests 25 alternative structures; others are untested.
* **The shortage feedback is a one-step approximation** of a coupled system, with a subjective strength.
* **The regimes are coarse.** The transformative branch is a stylization of a world far stranger than any parameter change
  can capture.
* **Subjective parameters dominate the spread** (§8.3).
* **Data definitions differ** (Medicare-enrolled radiologists vs AAMC counts; exams vs RVUs).
* **Limited validation.** The history test (§6.3) rests on 33 measurements and four start years; the occupation
  backtest (§6.2) on three cases over nine years, applying today's AI-regime weights to a 2016 information set. Averaged over start
  years the structural forecasts lost to assuming a balanced market, winning only from
  2012 and 2016. The forecast runs 40 years; prospectively recorded forecasts (§10.1) would be stronger evidence.
* **Sharp swings are underfitted.** Growth rates held constant within eras cannot turn as fast as the 1998–2000 market did, so
  the model may understate how quickly imbalances open; the main forecast puts a shortage worse than 10% at
  8% in 2035.
* **The AI-regime weights rest on one panel.** The panel's rapid-progress scenario is broader than radiology, and splitting its
  moderate scenario between trend and fast is a judgment.
* **Recent sources.** Several key sources are preprints, conference results or trade-press summaries. Some JACR figures come
  from abstracts.

**Priorities for further work**, in order: (1) extend the measured job-market series (hours, vacancies and hiring by year, and the claims
series of §6.4 to other payers and to before 2010), which would sharpen the adjustment and today's balance; (2) elicit the AI and
imaging-growth priors from outside forecasters with a prespecified procedure; (3) score the archived predictions below as they
resolve; (4) model subspecialty and regional markets, where on-site work cannot move.

<a name="sec-tracking"></a>
### 10.1 Prospective tracking

Each release archives near-term, checkable predictions in `outputs/predictions/` so the forecast can be scored later. The
tables below are rendered from the archive file for release 2026-11-v2.0, and a unit test fails if the
model changes without a new release. Earlier releases' files are kept unchanged for scoring; drafts labelled v1.4 were revised
before publication and are kept for transparency.
Like every result in this report, they are conditioned on what is already known
(no FDA-authorized autonomous radiology read before October 2026), state how they will be resolved, and will be scored by Brier score for yes/no events; for positions, whether the outcome falls in the 80% interval and its percentile rank. This release's are:

| Check | Event | Resolution | Model's forecast |
|---|---|---|---|
| By 31 Dec 2029 | FDA authorizes a device that finalizes some normal chest radiographs without radiologist review | FDA device database (510(k)/De Novo/PMA) decision summary states autonomous reporting without radiologist review | 69% chance |
| By 31 Dec 2032 | Medicare pays separately for such autonomous reads | A national Medicare payment rate (physician fee schedule or OPPS) for autonomous AI interpretation, not contractor pricing | 47% chance |
| 2030 Match | Diagnostic-radiology residency positions offered in the Main Match (2026: 1,241) | NRMP Main Residency Match Results and Data, Table 2, positions offered: Radiology-Diagnostic PGY-1 plus PGY-2 plus Radiology-Nuclear Medicine (156 + 1,083 + 2 = 1,241 in 2026); reserved (R) positions and positions filled after the Match are not counted | 1,335 (80% range 1,280–1,392) |

<a name="sec-repro"></a>
## 11. Reproducibility

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run_model.py          # 40,000 simulations + sensitivity; writes outputs/, figures/, docs/data/
python -m pytest             # calibration, accounting, copula, feedback and reference tests
python tools/build_docs.py   # regenerates REPORT.md and docs/report.html
```

**Version history.** v1.0 (October 2026): initial model. v1.1 (October 2026): 2024–2026 evidence review (§3); tier-1/2
autonomy shares recalibrated to autonomous chest-radiograph and mammography evidence; per-capita utilization raised to
1.2%/yr; shortage-driven adoption feedback; AMA-standardized references with links and back-links; neutral career-stage
framing. v1.2 (October 2026): 2016→2025 backtest against BLS projections and trends for radiology, software developers,
translators and medical transcriptionists (§6.2); comparison of forecasting approaches (§2.1); supply shown in units of 2026
demand; axis titles on all figures; citation pop-overs with source passages on the website. v1.3 (October 2026): per-person
imaging growth recentered from 1.2% to 0.6%/yr after benchmarking against national claims-based projections (§4.1, §6.1);
alternative prior sets, corner combinations and alternative model structures (§8.4); three kinds of uncertainty separated;
backtest compared with forecast combination alone (§6.2); sustained-surplus metric; today's shortage regraded subjective;
oversupply threshold described as a convention. v1.4 (October 2026): counterfactuals without further radiology AI and with assistive AI only; no-shortage-today and
uncapped-new-uses structures; re-simulation check of the reweighting; attrition range centered nearer post-COVID levels;
imaging-growth center 0.6%/yr; tiers described as this report's construct; illustrative surplus arithmetic; archived
checkable predictions (§10.1). Also in v1.4: residency growth recentered to 1.5%/yr (2010–2025 pace ≈1.9%/yr); a variant that gates the
transformative assistive boost through the regulatory pipeline; predictions conditioned on known events with resolution
criteria; like-for-like shortage and oversupply comparisons; rough back-cast of the starting point. v1.5 (October 2026): all
results conditioned on events so far; residency trend paused during a surplus; predictions archived once per release. v1.6
(October 2026): radiology history test, 1995–2026, with a time split between fitting and held-out episodes (§6.3), replacing
the single 2016 radiology hindcast; market adjustment fitted to that history (§4.7); per-person imaging growth recentered to
1.2%/yr with 1.5-times wider spreads; today's balance reconstructed (0.88–0.99); pay and hiring readout (§9.2); corrected the
source cited for the 6.6% pay rise. v1.7 (November 2026): corrections after an audit of code and sources. *Model:* AI-first
reading can no longer begin before a tier is validated, FDA-authorized and paid for (§4.3); the 2026 fill rate is 98.0%
(1,216 of 1,241), not the 97.6% that also counted interventional radiology; the pay response is drawn from a distribution
that matches the history fit instead of a uniform between its 10th and 90th percentiles (§9.2). *Reporting:* market
adjustment given as ordinary percentages, with its log-unit limit explained (§4.7); workload before the adjustment reported
beside demand after it; career-long chance of a surplus added (§9.1); the share of oversupply that comes from the
transformative branch stated with the headline. *Sources:* the occupation backtest uses data published in October 2017, not
2016 (§6.2); the Tanno, Huang, Li and Kwee findings restated as the papers report them (§3); the 2033 depletion date is
Medicare Part A's (§9.3); the residency prediction's resolution rule names the NRMP table rows (§10.1). No headline
probability moved by more than one percentage point; v1.6's archived predictions are kept unchanged. v1.8 (November 2026):
inputs fitted to data (`data/`, `model/calibrate.py`). *Market history:* the eight judgment-coded episodes replaced by
33 measurements linked to the imbalance by stated equations, fitted by MCMC; separate shortage- and surplus-side
limits, the surplus side capped by the imaging non-radiologists read; productivity era split at 2003/2004 where measured; speed,
limits, today's balance and adjustment state drawn jointly; pay response estimated in the same fit; rolling-origin backtest with
refits (§6.3, §4.7, §9.2). *Adoption:* half-time fitted to four precedents, 4.4 years instead of 5.5 (§4.3). *AI regimes:*
weights from the Longitudinal Expert AI Panel, 26/40/13/21 instead of 15/55/18/12 (§4.6); prior sets for mid-2025
superforecasters and the AI Futures Project. Together these raise the 2045 oversupply probability from 17% to 27%, mostly
through the regime weights. v1.9 (November 2026): fixes from an external review (GPT 6.2 Astra; `audit/`). The market fit now runs
4 independently started ensembles with a 20,000-step burn-in and checks convergence across them
(the earlier fit had not converged: the median adjustment speed fell from about 0.23 to 0.14); the
rolling-origin backtest uses only measurements published by each start year and projects demographics and headcount from trailing
rates; "surpluses not absorbed" now returns no work at all to radiologists; the market tornado averages over a band of posterior
rows; new sensitivities for the entrants-per-position factor and for the hiring series; wording on new-task units, the
capacity cap, pay and hiring, and the AI-regime mapping. Together these raise the 2045 oversupply probability from 27% to
30%, through the slower fitted adjustment. v2.0 (November 2026): structural fixes from a second review (Gemini Neon), each
tested before adoption (§8.5): supply as two entrant streams with no scaling factor and an age structure fitted to supply history
(§4.5, §6.3); tier-1 capability dated 2022–2023 with heavier-tailed regulatory lags that no longer load on AI progress (§4.3);
results in two layers, without and with the transformative branch; a fee-revaluation readout (§9.2); stricter surplus rules and an
overlap check as named sensitivities (§4.7, §8.4); sensitivity pins set among futures consistent with events; 40,000 futures drawn.
The 2045 oversupply probability is 28% (12% without the transformative branch). v2.0.1 (November 2026): cleanup from a
third review (Gemini Neon), with the main simulation and its archived predictions unchanged: the tornado pins each assumption group
at a setting that occurs among futures consistent with events, on the main run's draws (§8.1; the regulatory-delay row had kept 26
of 16,000 futures in its fast tail); a high-efficiency assistive-AI structure without transformative AI (§8.4); the fee readout as
a pure decomposition with revenue capped by available work, no longer multiplied by the relative-pay index (§9.2); career stages in
both layers (§9.1); one version constant for every document; consistent rounding of regime weights; and wording fixes (population,
the §4.7 overlap discussion, fee policy, the AI-use disclosure). v2.0.2 (November 2026): the fee readout's revenue at 2026
hours is fee × $P$ × min(1, $R_{2026}/R$); v2.0.1 had omitted $P$ from the work cap, which understated revenue in every
pass-through case (§9.2). Also: the 2027 fee schedule's continued efficiency adjustment, a §8.1 wording fix and a wider
margin on Figure 11. The main simulation and its archived predictions are unchanged. v2.0.3 (December 2026): four new sensitivity structures (`hi_assist_shortage_only`, `tai_no_surplus`, `early_scope_shift`, `ir_growth`); career-length midpoint alignment (§6.1); explicit disclosure of prior dominance above 0.1 on market-adjustment limits and specialty-owned non-radiologist imaging (§4.7, §6.3, §10), the transformative-AI demand floor (§7.5), ABR international-graduate pathways and AI vendor fee capture (§9.2, §10); LaTeX table-layout, figure-citation and bibliography punctuation fixes; and interactive-website synchronization to v2.0.3. The main simulation and its archived predictions (`2026-11-v2.0`) remain unchanged. v2.1.0 (December 2026): a check against Medicare claims for 2010–2025 and the MEPS household survey (§6.4, Figure 18; `model/claims.py`, `tools/build_claims.py`, `data/claims/`); one new prior set and five new sensitivity structures (`return_measured`, `return_noncardiac`, `slow_uptake`, `claims_speed`, `claims_market`); and a rebuilt website. The main simulation and its archived predictions remain unchanged.


<a name="references"></a>

## References

*AMA Manual of Style, 11th edition. ↩ links return to each place a source is cited.*

1. <a name="ref-1"></a>Christensen EW, Parikh JR, Drake AR, Rubin EM, Rula EY. Projected US radiologist supply, 2025 to 2055. *J Am Coll Radiol*. 2025;22(2):161-169. doi:[10.1016/j.jacr.2024.10.019](https://doi.org/10.1016/j.jacr.2024.10.019) [↩a](#c1-1) [↩b](#c1-2) [↩c](#c1-3) [↩d](#c1-4) [↩e](#c1-5) [↩f](#c1-6) [↩g](#c1-7) [↩h](#c1-8) [↩i](#c1-9) [↩j](#c1-10) [↩k](#c1-11)
2. <a name="ref-2"></a>Association of American Medical Colleges. Active physicians in the largest specialties, 2024. *AAMC Physician Specialty Data Report*. Accessed October 7, 2026. [https://www.aamc.org/data-reports/workforce/data/active-physicians-largest-specialties-2024](https://www.aamc.org/data-reports/workforce/data/active-physicians-largest-specialties-2024) [↩](#c2-1)
3. <a name="ref-3"></a>Bluth EI, Truong H, Bansal S. The 2014 ACR Commission on Human Resources workforce survey. *J Am Coll Radiol*. 2014;11(10):948-952. doi:[10.1016/j.jacr.2014.06.003](https://doi.org/10.1016/j.jacr.2014.06.003) [↩a](#c3-1) [↩b](#c3-2) [↩c](#c3-3)
4. <a name="ref-4"></a>Pfeifer CM. Radiology resident supply and demand: a regional perspective. *J Am Coll Radiol*. 2017;14(9):1161-1168. doi:[10.1016/j.jacr.2017.05.016](https://doi.org/10.1016/j.jacr.2017.05.016) [↩a](#c4-1) [↩b](#c4-2) [↩c](#c4-3)
5. <a name="ref-5"></a>Tetlock PE, Gardner D. *Superforecasting: The Art and Science of Prediction*. Crown; 2015. Accessed October 7, 2026. [https://www.penguinrandomhouse.com/books/227815/superforecasting-by-philip-e-tetlock-and-dan-gardner/](https://www.penguinrandomhouse.com/books/227815/superforecasting-by-philip-e-tetlock-and-dan-gardner/) [↩a](#c5-1) [↩b](#c5-2)
6. <a name="ref-6"></a>Mellers B, Ungar L, Baron J, et al. Psychological strategies for winning a geopolitical forecasting tournament. *Psychol Sci*. 2014;25(5):1106-1115. doi:[10.1177/0956797614524255](https://doi.org/10.1177/0956797614524255) [↩a](#c6-1) [↩b](#c6-2)
7. <a name="ref-7"></a>Kahneman D, Lovallo D. Timid choices and bold forecasts: a cognitive perspective on risk taking. *Manage Sci*. 1993;39(1):17-31. doi:[10.1287/mnsc.39.1.17](https://doi.org/10.1287/mnsc.39.1.17) [↩a](#c7-1) [↩b](#c7-2)
8. <a name="ref-8"></a>Metaculus. Track record. *Metaculus*. Accessed October 7, 2026. [https://www.metaculus.com/questions/track-record/](https://www.metaculus.com/questions/track-record/) [↩a](#c8-1) [↩b](#c8-2)
9. <a name="ref-9"></a>Hinton G. Geoff Hinton: on radiology. Presented at: Machine Learning and the Market for Intelligence; 2016; Toronto, Ontario, Canada. *Creative Destruction Lab YouTube channel*. Published November 24, 2016. Accessed October 7, 2026. [https://www.youtube.com/watch?v=2HMPRXstSvQ](https://www.youtube.com/watch?v=2HMPRXstSvQ) [↩a](#c9-1) [↩b](#c9-2)
10. <a name="ref-10"></a>Match Day 2026: radiology programs offer more positions than ever, but applicant pool declines. *Radiology Business*. Published March 20, 2026. Accessed October 7, 2026. [https://radiologybusiness.com/topics/healthcare-management/healthcare-staffing/match-day-2026-radiology-programs-offer-more-positions-ever-applicant-pool-declines](https://radiologybusiness.com/topics/healthcare-management/healthcare-staffing/match-day-2026-radiology-programs-offer-more-positions-ever-applicant-pool-declines) [↩a](#c10-1) [↩b](#c10-2) [↩c](#c10-3) [↩d](#c10-4)
11. <a name="ref-11"></a>Interventional radiology tops compensation growth in 2025. *AuntMinnie*. Published August 25, 2026. Accessed October 7, 2026. [https://www.auntminnie.com/home/news/15833258/interventional-radiology-tops-compensation-growth-in-2025](https://www.auntminnie.com/home/news/15833258/interventional-radiology-tops-compensation-growth-in-2025) [↩a](#c11-1) [↩b](#c11-2) [↩c](#c11-3) [↩d](#c11-4)
12. <a name="ref-12"></a>US Food and Drug Administration. Artificial intelligence-enabled medical devices. *FDA*. Updated September 2026. Accessed October 7, 2026. [https://www.fda.gov/medical-devices/digital-health-center-excellence/artificial-intelligence-enabled-medical-devices](https://www.fda.gov/medical-devices/digital-health-center-excellence/artificial-intelligence-enabled-medical-devices) [↩a](#c12-1) [↩b](#c12-2) [↩c](#c12-3) [↩d](#c12-4) [↩e](#c12-5) [↩f](#c12-6) [↩g](#c12-7)
13. <a name="ref-13"></a>Wu K, Wu E, Theodorou B, et al. Characterizing the clinical adoption of medical AI devices through U.S. insurance claims. *NEJM AI*. 2024;1(1). doi:[10.1056/AIoa2300030](https://doi.org/10.1056/AIoa2300030) [↩a](#c13-1) [↩b](#c13-2)
14. <a name="ref-14"></a>Langlotz CP. Will artificial intelligence replace radiologists? *Radiol Artif Intell*. 2019;1(3):e190058. doi:[10.1148/ryai.2019190058](https://doi.org/10.1148/ryai.2019190058) [↩](#c14-1)
15. <a name="ref-15"></a>Mousa D. AI isn't replacing radiologists. *Works in Progress*. Published September 2025. Accessed October 7, 2026. [https://www.worksinprogress.news/p/why-ai-isnt-replacing-radiologists](https://www.worksinprogress.news/p/why-ai-isnt-replacing-radiologists) [↩a](#c15-1) [↩b](#c15-2)
16. <a name="ref-16"></a>Rosenkrantz AB, Hughes DR, Duszak R Jr. The U.S. radiologist workforce: an analysis of temporal and geographic variation by using large national datasets. *Radiology*. 2016;279(1):175-184. doi:[10.1148/radiol.2015150921](https://doi.org/10.1148/radiol.2015150921) [↩a](#c16-1) [↩b](#c16-2) [↩c](#c16-3) [↩d](#c16-4) [↩e](#c16-5) [↩f](#c16-6) [↩g](#c16-7) [↩h](#c16-8)
17. <a name="ref-17"></a>Sharafinski ME Jr, Nussbaum D, Jha S. Supply/demand in radiology: a historical perspective and comparison to other labor markets. *Acad Radiol*. 2016;23(2):245-251. doi:[10.1016/j.acra.2015.10.009](https://doi.org/10.1016/j.acra.2015.10.009) [↩a](#c17-1) [↩b](#c17-2) [↩c](#c17-3) [↩d](#c17-4)
18. <a name="ref-18"></a>Shi J. May the Match be ever in your favor. *Diagnostic Imaging*. Published May 7, 2015. Accessed October 7, 2026. [https://www.diagnosticimaging.com/view/may-match-be-ever-your-favor](https://www.diagnosticimaging.com/view/may-match-be-ever-your-favor) [↩a](#c18-1) [↩b](#c18-2)
19. <a name="ref-19"></a>Nicholson S. Physician specialty choice under uncertainty. *J Labor Econ*. 2002;20(4):816-847. doi:[10.1086/342039](https://doi.org/10.1086/342039) [↩a](#c19-1) [↩b](#c19-2)
20. <a name="ref-20"></a>Reeder K, Lee H. Impact of artificial intelligence on US medical students' choice of radiology. *Clin Imaging*. 2022;81:67-71. doi:[10.1016/j.clinimag.2021.09.018](https://doi.org/10.1016/j.clinimag.2021.09.018) [↩a](#c20-1) [↩b](#c20-2)
21. <a name="ref-21"></a>Lehman CD, Wellman RD, Buist DSM, Kerlikowske K, Tosteson ANA, Miglioretti DL; Breast Cancer Surveillance Consortium. Diagnostic accuracy of digital screening mammography with and without computer-aided detection. *JAMA Intern Med*. 2015;175(11):1828-1837. doi:[10.1001/jamainternmed.2015.5231](https://doi.org/10.1001/jamainternmed.2015.5231) [↩a](#c21-1) [↩b](#c21-2) [↩c](#c21-3)
22. <a name="ref-22"></a>Adler-Milstein J, Jha AK. HITECH Act drove large gains in hospital electronic health record adoption. *Health Aff (Millwood)*. 2017;36(8):1416-1422. doi:[10.1377/hlthaff.2016.1651](https://doi.org/10.1377/hlthaff.2016.1651) [↩](#c22-1)
23. <a name="ref-23"></a>Abràmoff MD, Lavin PT, Birch M, Shah N, Folk JC. Pivotal trial of an autonomous AI-based diagnostic system for detection of diabetic retinopathy in primary care offices. *NPJ Digit Med*. 2018;1:39. doi:[10.1038/s41746-018-0040-6](https://doi.org/10.1038/s41746-018-0040-6) [↩a](#c23-1) [↩b](#c23-2) [↩c](#c23-3) [↩d](#c23-4)
24. <a name="ref-24"></a>Acemoglu D, Restrepo P. The race between man and machine: implications of technology for growth, factor shares, and employment. *Am Econ Rev*. 2018;108(6):1488-1542. doi:[10.1257/aer.20160696](https://doi.org/10.1257/aer.20160696) [↩](#c24-1)
25. <a name="ref-25"></a>Acemoglu D, Restrepo P. Automation and new tasks: how technology displaces and reinstates labor. *J Econ Perspect*. 2019;33(2):3-30. doi:[10.1257/jep.33.2.3](https://doi.org/10.1257/jep.33.2.3) [↩a](#c25-1) [↩b](#c25-2) [↩c](#c25-3) [↩d](#c25-4) [↩e](#c25-5)
26. <a name="ref-26"></a>Bessen J. Automation and jobs: when technology boosts employment. *Econ Policy*. 2019;34(100):589-626. doi:[10.1093/epolic/eiaa001](https://doi.org/10.1093/epolic/eiaa001) [↩a](#c26-1) [↩b](#c26-2)
27. <a name="ref-27"></a>Autor D, Chin C, Salomons A, Seegmiller B. New frontiers: the origins and content of new work, 1940-2018. *Q J Econ*. 2024;139(3):1399-1465. doi:[10.1093/qje/qjae008](https://doi.org/10.1093/qje/qjae008) [↩a](#c27-1) [↩b](#c27-2) [↩c](#c27-3) [↩d](#c27-4)
28. <a name="ref-28"></a>Autor D, Thompson N. Expertise. *J Eur Econ Assoc*. 2025;23(4):1203-1271. doi:[10.1093/jeea/jvaf023](https://doi.org/10.1093/jeea/jvaf023) [↩a](#c28-1) [↩b](#c28-2)
29. <a name="ref-29"></a>Jevons WS. *The Coal Question: An Inquiry Concerning the Progress of the Nation, and the Probable Exhaustion of Our Coal-Mines*. Macmillan and Co; 1865. Accessed October 7, 2026. [https://archive.org/details/coalquestionani00jevogoog](https://archive.org/details/coalquestionani00jevogoog) [↩](#c29-1)
30. <a name="ref-30"></a>Kwa T, West B, Becker J, et al. Measuring AI ability to complete long tasks. *arXiv*. Preprint posted online March 18, 2025. doi:[10.48550/arXiv.2503.14499](https://doi.org/10.48550/arXiv.2503.14499) [↩a](#c30-1) [↩b](#c30-2)
31. <a name="ref-31"></a>METR. Time horizon 1.1 and the limitations of time-horizon measurements. *METR Notes*. Published January 22, 2026. Accessed October 7, 2026. [https://metr.org/notes/2026-01-22-time-horizon-limitations/](https://metr.org/notes/2026-01-22-time-horizon-limitations/) [↩a](#c31-1) [↩b](#c31-2) [↩c](#c31-3)
32. <a name="ref-32"></a>Kokotajlo D, Alexander S, Larsen T, Lifland E, Dean R. AI 2027. *AI Futures Project*. Published April 3, 2025. Accessed October 7, 2026. [https://ai-2027.com](https://ai-2027.com) [↩a](#c32-1) [↩b](#c32-2) [↩c](#c32-3) [↩d](#c32-4)
33. <a name="ref-33"></a>Grace K, Sandkühler JF, Stewart H, et al. Thousands of AI authors on the future of AI. *J Artif Intell Res*. 2025;84. doi:[10.1613/jair.1.19087](https://doi.org/10.1613/jair.1.19087) [↩a](#c33-1) [↩b](#c33-2)
34. <a name="ref-34"></a>Forecasting Research Institute. Introducing LEAP: the Longitudinal Expert AI Panel. *Forecasting Research Institute Substack*. Published November 2025. Accessed October 7, 2026. [https://forecastingresearch.substack.com/p/introducing-leap](https://forecastingresearch.substack.com/p/introducing-leap) [↩a](#c34-1) [↩b](#c34-2) [↩c](#c34-3)
35. <a name="ref-35"></a>Karger E, Rosenberg J, Jacobs Z, et al. Forecasting existential risk: evidence from a long-run forecasting tournament. Forecasting Research Institute Working Paper 1. Forecasting Research Institute; 2023. Accessed October 7, 2026. [https://forecastingresearch.org/xpt](https://forecastingresearch.org/xpt) [↩a](#c35-1) [↩b](#c35-2)
36. <a name="ref-36"></a>Tetlock PE. *Expert Political Judgment: How Good Is It? How Can We Know?*. Princeton University Press; 2005. doi:[10.1515/9781400830312](https://doi.org/10.1515/9781400830312) [↩](#c36-1)
37. <a name="ref-37"></a>Arrow KJ, Forsythe R, Gorham M, et al. The promise of prediction markets. *Science*. 2008;320(5878):877-878. doi:[10.1126/science.1157679](https://doi.org/10.1126/science.1157679) [↩](#c37-1)
38. <a name="ref-38"></a>Forecasting Research Institute. What did forecasters get right and wrong in the largest existential risk forecasting tournament? *Forecasting Research Institute Substack*. Published 2025. Accessed October 7, 2026. [https://forecastingresearch.substack.com/p/what-did-forecasters-get-right-and](https://forecastingresearch.substack.com/p/what-did-forecasters-get-right-and) [↩](#c38-1)
39. <a name="ref-39"></a>Makridakis S, Spiliotis E, Assimakopoulos V. The M4 Competition: 100,000 time series and 61 forecasting methods. *Int J Forecast*. 2020;36(1):54-74. doi:[10.1016/j.ijforecast.2019.04.014](https://doi.org/10.1016/j.ijforecast.2019.04.014) [↩a](#c39-1) [↩b](#c39-2)
40. <a name="ref-40"></a>US Bureau of Labor Statistics. Medical transcriptionists. *Occupational Outlook Handbook, 2008-09 Edition (archived May 11, 2008)*. Accessed October 7, 2026. [http://web.archive.org/web/20080511153519/http://www.bls.gov/oco/ocos271.htm](http://web.archive.org/web/20080511153519/http://www.bls.gov/oco/ocos271.htm) [↩a](#c40-1) [↩b](#c40-2)
41. <a name="ref-41"></a>US Bureau of Labor Statistics. Medical transcriptionists (2016-26 projections). *Occupational Outlook Handbook, 2018-19 Edition (archived June 2018)*. Accessed October 7, 2026. [http://web.archive.org/web/20180615000000/https://www.bls.gov/ooh/healthcare/medical-transcriptionists.htm](http://web.archive.org/web/20180615000000/https://www.bls.gov/ooh/healthcare/medical-transcriptionists.htm) [↩a](#c41-1) [↩b](#c41-2) [↩c](#c41-3)
42. <a name="ref-42"></a>Frey CB, Osborne MA. The future of employment: how susceptible are jobs to computerisation? Working paper. Oxford Martin School, University of Oxford; September 17, 2013. Accessed October 7, 2026. [https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf](https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf) [↩a](#c42-1) [↩b](#c42-2)
43. <a name="ref-43"></a>Eloundou T, Manning S, Mishkin P, Rock D. GPTs are GPTs: labor market impact potential of LLMs. *Science*. 2024;384(6702):1306-1308. doi:[10.1126/science.adj0998](https://doi.org/10.1126/science.adj0998) [↩a](#c43-1) [↩b](#c43-2)
44. <a name="ref-44"></a>Clemen RT. Combining forecasts: a review and annotated bibliography. *Int J Forecast*. 1989;5(4):559-583. doi:[10.1016/0169-2070(89)90012-5](https://doi.org/10.1016/0169-2070(89)90012-5) [↩a](#c44-1) [↩b](#c44-2)
45. <a name="ref-45"></a>Rajpurkar P, Lungren MP. The current and future state of AI interpretation of medical images. *N Engl J Med*. 2023;388(21):1981-1990. doi:[10.1056/NEJMra2301725](https://doi.org/10.1056/NEJMra2301725) [↩a](#c45-1) [↩b](#c45-2)
46. <a name="ref-46"></a>Huang J, Wittbrodt MT, Teague CN, et al. Efficiency and quality of generative AI-assisted radiograph reporting. *JAMA Netw Open*. 2025;8(6):e2513921. doi:[10.1001/jamanetworkopen.2025.13921](https://doi.org/10.1001/jamanetworkopen.2025.13921) [↩a](#c46-1) [↩b](#c46-2) [↩c](#c46-3)
47. <a name="ref-47"></a>Hong EK, Roh B, Park B, et al. Value of using a generative AI model in chest radiography reporting: a reader study. *Radiology*. 2025;314(3):e241646. doi:[10.1148/radiol.241646](https://doi.org/10.1148/radiol.241646) [↩a](#c47-1) [↩b](#c47-2) [↩c](#c47-3) [↩d](#c47-4)
48. <a name="ref-48"></a>Li M, Wang Y, Miao Z, et al. Fine-tuned large language model for automated radiology impression generation: a multicenter evaluation. *Radiol Artif Intell*. 2026;8(3):e250714. doi:[10.1148/ryai.250714](https://doi.org/10.1148/ryai.250714) [↩a](#c48-1) [↩b](#c48-2)
49. <a name="ref-49"></a>Liu W, Wu Y, Yu W, Bittle MJ, Zheng Z, Kharrazi H. Measuring the impact of AI on report-drafting efficiency in chest computed tomography interpretation: retrospective analysis. *J Med Internet Res*. 2026;28:e77967. doi:[10.2196/77967](https://doi.org/10.2196/77967) [↩a](#c49-1) [↩b](#c49-2) [↩c](#c49-3)
50. <a name="ref-50"></a>Tanno R, Barrett DGT, Sellergren A, et al. Collaboration between clinicians and vision-language models in radiology report generation. *Nat Med*. 2025;31(2):599-608. doi:[10.1038/s41591-024-03302-1](https://doi.org/10.1038/s41591-024-03302-1) [↩a](#c50-1) [↩b](#c50-2) [↩c](#c50-3)
51. <a name="ref-51"></a>Wenderott K, Krups J, Zaruchas F, Weigl M. Effects of artificial intelligence implementation on efficiency in medical imaging-a systematic literature review and meta-analysis. *NPJ Digit Med*. 2024;7(1):265. doi:[10.1038/s41746-024-01248-9](https://doi.org/10.1038/s41746-024-01248-9) [↩a](#c51-1) [↩b](#c51-2) [↩c](#c51-3)
52. <a name="ref-52"></a>Yu F, Moehring A, Banerjee O, Salz T, Agarwal N, Rajpurkar P. Heterogeneity and predictors of the effects of AI assistance on radiologists. *Nat Med*. 2024;30(3):837-849. doi:[10.1038/s41591-024-02850-w](https://doi.org/10.1038/s41591-024-02850-w) [↩a](#c52-1) [↩b](#c52-2) [↩c](#c52-3)
53. <a name="ref-53"></a>Lauritzen AD, Lillholm M, Lynge E, Nielsen M, Karssemeijer N, Vejborg I. Early indicators of the impact of using AI in mammography screening for breast cancer. *Radiology*. 2024;311(3):e232479. doi:[10.1148/radiol.232479](https://doi.org/10.1148/radiol.232479) [↩a](#c53-1) [↩b](#c53-2)
54. <a name="ref-54"></a>Lång K, Josefsson V, Larsson AM, et al. Artificial intelligence-supported screen reading versus standard double reading in the Mammography Screening with Artificial Intelligence trial (MASAI): a clinical safety analysis of a randomised, controlled, non-inferiority, single-blinded, screening accuracy study. *Lancet Oncol*. 2023;24(8):936-944. doi:[10.1016/S1470-2045(23)00298-X](https://doi.org/10.1016/S1470-2045(23)00298-X) [↩a](#c54-1) [↩b](#c54-2)
55. <a name="ref-55"></a>Hernström V, Josefsson V, Sartor H, et al. Screening performance and characteristics of breast cancer detected in the Mammography Screening with Artificial Intelligence trial (MASAI): a randomised, controlled, parallel-group, non-inferiority, single-blinded, screening accuracy study. *Lancet Digit Health*. 2025;7(3):e175-e183. doi:[10.1016/S2589-7500(24)00267-X](https://doi.org/10.1016/S2589-7500(24)00267-X) [↩a](#c55-1) [↩b](#c55-2) [↩c](#c55-3) [↩d](#c55-4)
56. <a name="ref-56"></a>Gommers J, Hernström V, Josefsson V, et al. Interval cancer, sensitivity, and specificity comparing AI-supported mammography screening with standard double reading without AI in the MASAI study: a randomised, controlled, non-inferiority, single-blinded, population-based, screening-accuracy trial. *Lancet*. 2026;407(10527):505-514. doi:[10.1016/S0140-6736(25)02464-X](https://doi.org/10.1016/S0140-6736(25)02464-X) [↩a](#c56-1) [↩b](#c56-2) [↩c](#c56-3) [↩d](#c56-4)
57. <a name="ref-57"></a>Plesner LL, Müller FC, Nybing JD, et al. Autonomous chest radiograph reporting using AI: estimation of clinical impact. *Radiology*. 2023;307(3):e222268. doi:[10.1148/radiol.222268](https://doi.org/10.1148/radiol.222268) [↩a](#c57-1) [↩b](#c57-2)
58. <a name="ref-58"></a>Plesner LL, Müller FC, Brejnebøl MW, et al. Using AI to identify unremarkable chest radiographs for automatic reporting. *Radiology*. 2024;312(2):e240272. doi:[10.1148/radiol.240272](https://doi.org/10.1148/radiol.240272) [↩a](#c58-1) [↩b](#c58-2)
59. <a name="ref-59"></a>Oxipit. CE mark for first autonomous AI medical imaging application. *Oxipit News*. Published 2022. Accessed October 7, 2026. [https://oxipit.ai/news/first-autonomous-ai-medical-imaging-application/](https://oxipit.ai/news/first-autonomous-ai-medical-imaging-application/) [↩a](#c59-1) [↩b](#c59-2) [↩c](#c59-3) [↩d](#c59-4)
60. <a name="ref-60"></a>Aidoc's chest X-ray reporting tool earns FDA Breakthrough Device designation. *Radiology Business*. Published June 2026. Accessed October 7, 2026. [https://radiologybusiness.com/topics/healthcare-management/healthcare-policy/aidocs-chest-x-ray-reporting-tool-earns-fda-breakthrough-device-designation](https://radiologybusiness.com/topics/healthcare-management/healthcare-policy/aidocs-chest-x-ray-reporting-tool-earns-fda-breakthrough-device-designation) [↩a](#c60-1) [↩b](#c60-2) [↩c](#c60-3)
61. <a name="ref-61"></a>DeepHealth gets FDA nod for AI tool that reads ultrasounds, creates reports. *Healthcare Dive*. Published July 2026. Accessed October 7, 2026. [https://www.healthcaredive.com/news/deephealth-gets-fda-nod-for-ai-tool-that-reads-ultrasounds-creates-reports/827093/](https://www.healthcaredive.com/news/deephealth-gets-fda-nod-for-ai-tool-that-reads-ultrasounds-creates-reports/827093/) [↩a](#c61-1) [↩b](#c61-2)
62. <a name="ref-62"></a>US Food and Drug Administration. *Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations. Draft Guidance for Industry and Food and Drug Administration Staff*. US Food and Drug Administration; January 7, 2025. Accessed October 7, 2026. [https://www.fda.gov/regulatory-information/search-fda-guidance-documents/artificial-intelligence-enabled-device-software-functions-lifecycle-management-and-marketing](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/artificial-intelligence-enabled-device-software-functions-lifecycle-management-and-marketing) [↩a](#c62-1) [↩b](#c62-2)
63. <a name="ref-63"></a>Chouffani El Fassi S, Abdullah A, Fang Y, et al. Not all AI health tools with regulatory authorization are clinically validated. *Nat Med*. 2024;30(10):2718-2720. doi:[10.1038/s41591-024-03203-3](https://doi.org/10.1038/s41591-024-03203-3) [↩a](#c63-1) [↩b](#c63-2) [↩c](#c63-3)
64. <a name="ref-64"></a>Mello MM, Guha N. Understanding liability risk from using health care artificial intelligence tools. *N Engl J Med*. 2024;390(3):271-278. doi:[10.1056/NEJMhle2308901](https://doi.org/10.1056/NEJMhle2308901) [↩a](#c64-1) [↩b](#c64-2) [↩c](#c64-3) [↩d](#c64-4)
65. <a name="ref-65"></a>Bernstein MH, Sheppard B, Bruno MA, Lay PS, Baird GL. Randomized study of the impact of AI on perceived legal liability for radiologists. *NEJM AI*. 2025;2(6). doi:[10.1056/AIoa2400785](https://doi.org/10.1056/AIoa2400785) [↩a](#c65-1) [↩b](#c65-2) [↩c](#c65-3)
66. <a name="ref-66"></a>Allen B, Agarwal S, Coombs L, Wald C, Dreyer K. 2020 ACR Data Science Institute artificial intelligence survey. *J Am Coll Radiol*. 2021;18(8):1153-1159. doi:[10.1016/j.jacr.2021.04.002](https://doi.org/10.1016/j.jacr.2021.04.002) [↩a](#c66-1) [↩b](#c66-2)
67. <a name="ref-67"></a>Royal College of Radiologists. *Clinical Radiology Workforce Census 2025*. Royal College of Radiologists; 2026. Accessed October 7, 2026. [https://www.rcr.ac.uk/media/n1fjvrv4/rcr-2025-clinical-radiology-workforce-census-report.pdf](https://www.rcr.ac.uk/media/n1fjvrv4/rcr-2025-clinical-radiology-workforce-census-report.pdf) [↩a](#c67-1) [↩b](#c67-2) [↩c](#c67-3)
68. <a name="ref-68"></a>Liu H, Ding N, Li X, et al. Artificial intelligence and radiologist burnout. *JAMA Netw Open*. 2024;7(11):e2448714. doi:[10.1001/jamanetworkopen.2024.48714](https://doi.org/10.1001/jamanetworkopen.2024.48714) [↩](#c68-1)
69. <a name="ref-69"></a>Zamani H, Fruscello T, Burleson J, Bhargavan-Chatfield M, Davenport MS. US radiology imaging and workforce volumes 2017-2024: an analysis of 46.4 million imaging examinations from 167 radiology facilities. *J Am Coll Radiol*. 2026;23(6):1041-1048. doi:[10.1016/j.jacr.2025.12.026](https://doi.org/10.1016/j.jacr.2025.12.026) [↩a](#c69-1) [↩b](#c69-2) [↩c](#c69-3) [↩d](#c69-4) [↩e](#c69-5) [↩f](#c69-6) [↩g](#c69-7) [↩h](#c69-8) [↩i](#c69-9) [↩j](#c69-10) [↩k](#c69-11) [↩l](#c69-12) [↩m](#c69-13) [↩n](#c69-14) [↩o](#c69-15) [↩p](#c69-16) [↩q](#c69-17)
70. <a name="ref-70"></a>Parikh JR, Drake AR, Rula EY, Golding E, Christensen EW. Radiologist turnover in the United States. *J Am Coll Radiol*. 2026;23(6):1058-1066. doi:[10.1016/j.jacr.2026.01.009](https://doi.org/10.1016/j.jacr.2026.01.009) [↩a](#c70-1) [↩b](#c70-2) [↩c](#c70-3) [↩d](#c70-4)
71. <a name="ref-71"></a>Rosenkrantz AB, Cummings RW. Utilization of emergency department imaging from 2013 to 2023: a national Medicare analysis. *Radiology*. 2025;316(3):e251395. doi:[10.1148/radiol.251395](https://doi.org/10.1148/radiol.251395) [↩a](#c71-1) [↩b](#c71-2) [↩c](#c71-3) [↩d](#c71-4) [↩e](#c71-5)
72. <a name="ref-72"></a>Kwee TC, Kwee RM. Workload of diagnostic radiologists in the foreseeable future based on recent (2024) scientific advances: updated growth expectations. *Eur J Radiol*. 2025;187:112103. doi:[10.1016/j.ejrad.2025.112103](https://doi.org/10.1016/j.ejrad.2025.112103) [↩a](#c72-1) [↩b](#c72-2) [↩c](#c72-3) [↩d](#c72-4) [↩e](#c72-5)
73. <a name="ref-73"></a>Brynjolfsson E, Chandar B, Chen R. Canaries in the coal mine? Six facts about the recent employment effects of artificial intelligence. Working paper. Stanford Digital Economy Lab; November 2025. Accessed October 7, 2026. [https://digitaleconomy.stanford.edu/app/uploads/2025/11/CanariesintheCoalMine_Nov25.pdf](https://digitaleconomy.stanford.edu/app/uploads/2025/11/CanariesintheCoalMine_Nov25.pdf) [↩a](#c73-1) [↩b](#c73-2)
74. <a name="ref-74"></a>Humlum A, Vestergaard E. Large language models, small labor market effects. NBER Working Paper 33777. National Bureau of Economic Research; 2025. doi:[10.3386/w33777](https://doi.org/10.3386/w33777) [↩a](#c74-1) [↩b](#c74-2) [↩c](#c74-3)
75. <a name="ref-75"></a>Brynjolfsson E, Li D, Raymond L. Generative AI at work. *Q J Econ*. 2025;140(2):889-942. doi:[10.1093/qje/qjae044](https://doi.org/10.1093/qje/qjae044) [↩](#c75-1)
76. <a name="ref-76"></a>Acemoglu D. The simple macroeconomics of AI. *Econ Policy*. 2025;40(121):13-58. doi:[10.1093/epolic/eiae042](https://doi.org/10.1093/epolic/eiae042) [↩](#c76-1)
77. <a name="ref-77"></a>Christensen EW, Drake AR, Parikh JR, Rubin EM, Rula EY. Projected US imaging utilization, 2025 to 2055. *J Am Coll Radiol*. 2025;22(2):151-158. doi:[10.1016/j.jacr.2024.10.017](https://doi.org/10.1016/j.jacr.2024.10.017) [↩a](#c77-1) [↩b](#c77-2) [↩c](#c77-3) [↩d](#c77-4) [↩e](#c77-5) [↩f](#c77-6) [↩g](#c77-7) [↩h](#c77-8) [↩i](#c77-9) [↩j](#c77-10) [↩k](#c77-11) [↩l](#c77-12) [↩m](#c77-13) [↩n](#c77-14) [↩o](#c77-15) [↩p](#c77-16) [↩q](#c77-17) [↩r](#c77-18)
78. <a name="ref-78"></a>Congressional Budget Office. *The Demographic Outlook: 2026 to 2056*. Publication 61879. Congressional Budget Office; January 2026. Accessed October 7, 2026. [https://www.cbo.gov/publication/61879](https://www.cbo.gov/publication/61879) [↩a](#c78-1) [↩b](#c78-2) [↩c](#c78-3)
79. <a name="ref-79"></a>Smith-Bindman R, Kwan ML, Marlow EC, et al. Trends in use of medical imaging in US health care systems and in Ontario, Canada, 2000-2016. *JAMA*. 2019;322(9):843-856. doi:[10.1001/jama.2019.11456](https://doi.org/10.1001/jama.2019.11456) [↩a](#c79-1) [↩b](#c79-2) [↩c](#c79-3)
80. <a name="ref-80"></a>Smith-Bindman R, Chu PW, Azman Firdaus H, et al. Projected lifetime cancer risks from current computed tomography imaging. *JAMA Intern Med*. 2025;185(6):710-719. doi:[10.1001/jamainternmed.2025.0505](https://doi.org/10.1001/jamainternmed.2025.0505) [↩a](#c80-1) [↩b](#c80-2) [↩c](#c80-3)
81. <a name="ref-81"></a>Rula EY. The radiologist shortage: a workforce update from HPI. *ACR Bulletin*. Published February 5, 2026. Accessed October 7, 2026. [https://www.acr.org/Clinical-Resources/Publications-and-Research/ACR-Bulletin/2026/radiologist-shortage-work-force-update](https://www.acr.org/Clinical-Resources/Publications-and-Research/ACR-Bulletin/2026/radiologist-shortage-work-force-update) [↩a](#c81-1) [↩b](#c81-2) [↩c](#c81-3) [↩d](#c81-4) [↩e](#c81-5) [↩f](#c81-6) [↩g](#c81-7) [↩h](#c81-8) [↩i](#c81-9) [↩j](#c81-10) [↩k](#c81-11) [↩l](#c81-12) [↩m](#c81-13) [↩n](#c81-14) [↩o](#c81-15) [↩p](#c81-16)
82. <a name="ref-82"></a>McDonald RJ, Schwartz KM, Eckel LJ, et al. The effects of changes in utilization and technological advancements of cross-sectional imaging on radiologist workload. *Acad Radiol*. 2015;22(9):1191-1198. doi:[10.1016/j.acra.2015.05.007](https://doi.org/10.1016/j.acra.2015.05.007) [↩a](#c82-1) [↩b](#c82-2)
83. <a name="ref-83"></a>Dibble EH, Rubin E, Parikh JR. Workforce shortage and strategies for mitigation: results from the 2022 ACR/Radiology Business Management Association workforce survey. *J Am Coll Radiol*. 2025;22(5):573-576. doi:[10.1016/j.jacr.2025.01.012](https://doi.org/10.1016/j.jacr.2025.01.012) [↩](#c83-1)
84. <a name="ref-84"></a>Langlotz CP. The effect of AI on the radiologist workforce: a task-based analysis. *medRxiv*. Preprint posted online December 22, 2025. doi:[10.64898/2025.12.20.25342714](https://doi.org/10.64898/2025.12.20.25342714) [↩a](#c84-1) [↩b](#c84-2) [↩c](#c84-3) [↩d](#c84-4) [↩e](#c84-5) [↩f](#c84-6) [↩g](#c84-7) [↩h](#c84-8) [↩i](#c84-9) [↩j](#c84-10) [↩k](#c84-11) [↩l](#c84-12) [↩m](#c84-13) [↩n](#c84-14)
85. <a name="ref-85"></a>Dhanoa D, Dhesi TS, Burton KR, Nicolaou S, Liang T. The evolving role of the radiologist: the Vancouver workload utilization evaluation study. *J Am Coll Radiol*. 2013;10(10):764-769. doi:[10.1016/j.jacr.2013.04.001](https://doi.org/10.1016/j.jacr.2013.04.001) [↩a](#c85-1) [↩b](#c85-2)
86. <a name="ref-86"></a>Ghuwalewala S, Kulkarni V, Pant R, Kharat A. Levels of autonomous radiology. *Interact J Med Res*. 2022;11(2):e38655. doi:[10.2196/38655](https://doi.org/10.2196/38655) [↩](#c86-1)
87. <a name="ref-87"></a>Centers for Medicare & Medicaid Services. Medicare and Medicaid programs; CY 2026 payment policies under the physician fee schedule and other changes to Part B payment and coverage policies; Medicare Shared Savings Program requirements; and Medicare prescription drug inflation rebate program. Final rule. *Fed Regist*. 2025;90(212):49266-50481. Accessed October 7, 2026. [https://www.govinfo.gov/content/pkg/FR-2025-11-05/html/2025-19787.htm](https://www.govinfo.gov/content/pkg/FR-2025-11-05/html/2025-19787.htm) [↩a](#c87-1) [↩b](#c87-2) [↩c](#c87-3) [↩d](#c87-4) [↩e](#c87-5) [↩f](#c87-6)
88. <a name="ref-88"></a>Fenton JJ, Xing G, Elmore JG, et al. Short-term outcomes of screening mammography using computer-aided detection: a population-based study of Medicare enrollees. *Ann Intern Med*. 2013;158(8):580-587. doi:[10.7326/0003-4819-158-8-201304160-00002](https://doi.org/10.7326/0003-4819-158-8-201304160-00002) [↩a](#c88-1) [↩b](#c88-2) [↩c](#c88-3)
89. <a name="ref-89"></a>Fenton JJ, Lee CI, Xing G, Baldwin LM, Elmore JG. Computer-aided detection in mammography: downstream effect on diagnostic testing, ductal carcinoma in situ treatment, and costs. *JAMA Intern Med*. 2014;174(12):2032-2034. doi:[10.1001/jamainternmed.2014.5410](https://doi.org/10.1001/jamainternmed.2014.5410) [↩](#c89-1)
90. <a name="ref-90"></a>AIM: Medicare coverage fuels mammo CAD usage--appropriate? *Radiology Business*. Accessed November 21, 2026. [https://radiologybusiness.com/topics/medical-imaging/oncology-imaging/aim-medicare-coverage-fuels-mammo-cad-usage-appropriate](https://radiologybusiness.com/topics/medical-imaging/oncology-imaging/aim-medicare-coverage-fuels-mammo-cad-usage-appropriate) [↩](#c90-1)
91. <a name="ref-91"></a>Rao VM, Levin DC, Parker L, Cavanaugh B, Frangos AJ, Sunshine JH. How widely is computer-aided detection used in screening and diagnostic mammography? *J Am Coll Radiol*. 2010;7(10):802-805. doi:[10.1016/j.jacr.2010.05.019](https://doi.org/10.1016/j.jacr.2010.05.019) [↩a](#c91-1) [↩b](#c91-2)
92. <a name="ref-92"></a>Office of the National Coordinator for Health Information Technology. *Adoption of electronic health record systems among U.S. non-federal acute care hospitals: 2008-2015*. ONC Data Brief No. 35. Office of the National Coordinator for Health Information Technology; May 2016. Accessed November 21, 2026. [https://www.healthit.gov/sites/default/files/briefs/2015_hospital_adoption_db_v17.pdf](https://www.healthit.gov/sites/default/files/briefs/2015_hospital_adoption_db_v17.pdf) [↩a](#c92-1) [↩b](#c92-2) [↩c](#c92-3)
93. <a name="ref-93"></a>US Food and Drug Administration. Mammography Quality Standards Act (MQSA) national statistics. *FDA*. Updated November 9, 2026. Accessed November 21, 2026. [https://www.fda.gov/radiation-emitting-products/mammography-information-patients/mammography-quality-standards-act-mqsa-national-statistics](https://www.fda.gov/radiation-emitting-products/mammography-information-patients/mammography-quality-standards-act-mqsa-national-statistics) [↩](#c93-1)
94. <a name="ref-94"></a>Zagoudis J. Greater evidence, payment expansion driving tomosynthesis adoption. *Imaging Technology News*. Published March 7, 2018. Accessed November 21, 2026. [https://www.itnonline.com/article/greater-evidence-payment-expansion-driving-tomosynthesis-adoption](https://www.itnonline.com/article/greater-evidence-payment-expansion-driving-tomosynthesis-adoption) [↩a](#c94-1) [↩b](#c94-2) [↩c](#c94-3)
95. <a name="ref-95"></a>Quality control of full field digital mammography units. *AAPM meeting presentation*. Accessed November 21, 2026. [https://www.aapm.org/meetings/amos2/pdf/41-10045-69940-316.pdf](https://www.aapm.org/meetings/amos2/pdf/41-10045-69940-316.pdf) [↩](#c95-1)
96. <a name="ref-96"></a>Butler PF. Update on MQSA and mammography accreditation. *AAPM meeting presentation*. Accessed November 21, 2026. [https://www.aapm.org/meetings/amos2/pdf/60-14855-85355-714.pdf](https://www.aapm.org/meetings/amos2/pdf/60-14855-85355-714.pdf) [↩](#c96-1)
97. <a name="ref-97"></a>Kish C. Evolution of mammography quality under MQSA, lessons learned. *Prevent Cancer Foundation quantitative imaging workshop*. Published June 13, 2016. Accessed November 21, 2026. [https://www.preventcancer.org/wp-content/uploads/2016/06/Kish-C.-Quantitative-Imaging-Workshop-6-13-16_.pdf](https://www.preventcancer.org/wp-content/uploads/2016/06/Kish-C.-Quantitative-Imaging-Workshop-6-13-16_.pdf) [↩](#c97-1)
98. <a name="ref-98"></a>Institute of Medicine, National Research Council. *Improving Breast Imaging Quality Standards*. National Academies Press; 2005. Accessed November 21, 2026. [https://www.nationalacademies.org/read/11308/chapter/5](https://www.nationalacademies.org/read/11308/chapter/5) [↩a](#c98-1) [↩b](#c98-2) [↩c](#c98-3)
99. <a name="ref-99"></a>Radiology alignment: common structures and the value of radiologists' services. *Radiology Business*. Accessed October 7, 2026. [https://radiologybusiness.com/sponsored/1067/vmg/topics/healthcare-management/business-intelligence/radiology-alignment-common-structures-and-value-radiologists-services](https://radiologybusiness.com/sponsored/1067/vmg/topics/healthcare-management/business-intelligence/radiology-alignment-common-structures-and-value-radiologists-services) [↩a](#c99-1) [↩b](#c99-2) [↩c](#c99-3)
100. <a name="ref-100"></a>Manning WG, Newhouse JP, Duan N, Keeler EB, Leibowitz A, Marquis MS. Health insurance and the demand for medical care: evidence from a randomized experiment. *Am Econ Rev*. 1987;77(3):251-277. Accessed October 7, 2026. [https://www.jstor.org/stable/1804094](https://www.jstor.org/stable/1804094) [↩a](#c100-1) [↩b](#c100-2) [↩c](#c100-3)
101. <a name="ref-101"></a>Aron-Dine A, Einav L, Finkelstein A. The RAND Health Insurance Experiment, three decades later. *J Econ Perspect*. 2013;27(1):197-222. doi:[10.1257/jep.27.1.197](https://doi.org/10.1257/jep.27.1.197) [↩a](#c101-1) [↩b](#c101-2) [↩c](#c101-3)
102. <a name="ref-102"></a>Brot-Goldberg ZC, Chandra A, Handel BR, Kolstad JT. What does a deductible do? The impact of cost-sharing on health care prices, quantities, and spending dynamics. *Q J Econ*. 2017;132(3):1261-1318. doi:[10.1093/qje/qjx013](https://doi.org/10.1093/qje/qjx013) [↩a](#c102-1) [↩b](#c102-2)
103. <a name="ref-103"></a>Larson DB, Johnson LW, Schnell BM, Salisbury SR, Forman HP. National trends in CT use in the emergency department: 1995-2007. *Radiology*. 2011;258(1):164-173. doi:[10.1148/radiol.10100640](https://doi.org/10.1148/radiol.10100640) [↩a](#c103-1) [↩b](#c103-2)
104. <a name="ref-104"></a>Johnson PM, Lin DJ, Zbontar J, et al. Deep learning reconstruction enables prospectively accelerated clinical knee MRI. *Radiology*. 2023;307(2):e220425. doi:[10.1148/radiol.220425](https://doi.org/10.1148/radiol.220425) [↩a](#c104-1) [↩b](#c104-2) [↩c](#c104-3)
105. <a name="ref-105"></a>American Society of Radiologic Technologists. ASRT staffing and workplace survey shows vacancy rate increases near record highs aligning with overall health care profession trends. *ASRT News*. Published July 24, 2025. Accessed October 7, 2026. [https://www.asrt.org/main/news-publications/news/article/2025/07/24/asrt-staffing-and-workplace-survey-shows-vacancy-rate-increases-near-record-highs-aligning-with-overall-health-care-profession-trends](https://www.asrt.org/main/news-publications/news/article/2025/07/24/asrt-staffing-and-workplace-survey-shows-vacancy-rate-increases-near-record-highs-aligning-with-overall-health-care-profession-trends) [↩a](#c105-1) [↩b](#c105-2)
106. <a name="ref-106"></a>Bandi P, Star J, Ashad-Bishop K, Kratzer T, Smith R, Jemal A. Lung cancer screening in the US, 2022. *JAMA Intern Med*. 2024;184(8):882-891. doi:[10.1001/jamainternmed.2024.1655](https://doi.org/10.1001/jamainternmed.2024.1655) [↩a](#c106-1) [↩b](#c106-2) [↩c](#c106-3)
107. <a name="ref-107"></a>Lee MH, Garrett JW, Warner JD, Pickhardt PJ. Opportunistic screening with imaging: actionable insights from unused data. *Radiol Clin North Am*. 2026;64(3):605-621. doi:[10.1016/j.rcl.2026.01.013](https://doi.org/10.1016/j.rcl.2026.01.013) [↩a](#c107-1) [↩b](#c107-2) [↩c](#c107-3)
108. <a name="ref-108"></a>Eisemann N, Bunk S, Mukama T, et al. Nationwide real-world implementation of AI for cancer detection in population-based mammography screening. *Nat Med*. 2025;31(3):917-924. doi:[10.1038/s41591-024-03408-6](https://doi.org/10.1038/s41591-024-03408-6) [↩a](#c108-1) [↩b](#c108-2)
109. <a name="ref-109"></a>Boards of Trustees of the Federal Hospital Insurance and Federal Supplementary Medical Insurance Trust Funds. *2026 Annual Report of the Boards of Trustees of the Federal Hospital Insurance and Federal Supplementary Medical Insurance Trust Funds*. Centers for Medicare & Medicaid Services; June 9, 2026. Accessed October 7, 2026. [https://www.cms.gov/oact/tr](https://www.cms.gov/oact/tr) [↩a](#c109-1) [↩b](#c109-2) [↩c](#c109-3) [↩d](#c109-4)
110. <a name="ref-110"></a>Malhotra A, Kandala K, Futela D, et al. The evolving US radiologist pipeline: trends in residency positions, resident workforce, and practicing radiologists per unit population. *J Am Coll Radiol*. 2026;23(8):1587-1592. doi:[10.1016/j.jacr.2026.04.005](https://doi.org/10.1016/j.jacr.2026.04.005) [↩a](#c110-1) [↩b](#c110-2) [↩c](#c110-3) [↩d](#c110-4) [↩e](#c110-5) [↩f](#c110-6) [↩g](#c110-7) [↩h](#c110-8)
111. <a name="ref-111"></a>Forecasting Research Institute. Slow, moderate or rapid AI progress. *Longitudinal Expert AI Panel*. Updated August 11, 2026. Accessed November 21, 2026. [https://leap.forecastingresearch.org/forecasts/baseline-scenarios](https://leap.forecastingresearch.org/forecasts/baseline-scenarios) [↩](#c111-1)
112. <a name="ref-112"></a>AI Futures Project. AI Futures Model: superhuman AI researcher forecast (Kokotajlo, August 2026). *AI Futures Model*. Published August 16, 2026. Accessed November 21, 2026. [https://www.aifuturesmodel.com/forecast/daniel-08-16-26?timeline=SAR](https://www.aifuturesmodel.com/forecast/daniel-08-16-26?timeline=SAR) [↩a](#c112-1) [↩b](#c112-2)
113. <a name="ref-113"></a>Maitino AJ, Levin DC, Parker L, Rao VM, Sunshine JH. Practice patterns of radiologists and nonradiologists in utilization of noninvasive diagnostic imaging among the Medicare population 1993-1999. *Radiology*. 2003;228(3):795-801. doi:[10.1148/radiol.2283021254](https://doi.org/10.1148/radiol.2283021254) [↩a](#c113-1) [↩b](#c113-2)
114. <a name="ref-114"></a>Levin DC, Rao VM, Parker L, Frangos AJ, Sunshine JH. Bending the curve: the recent marked slowdown in growth of noninvasive diagnostic imaging. *AJR Am J Roentgenol*. 2011;196(1):W25-W29. doi:[10.2214/AJR.10.4835](https://doi.org/10.2214/AJR.10.4835) [↩a](#c114-1) [↩b](#c114-2) [↩c](#c114-3) [↩d](#c114-4) [↩e](#c114-5) [↩f](#c114-6) [↩g](#c114-7) [↩h](#c114-8)
115. <a name="ref-115"></a>Sunshine JH, Meghea C. How could the radiologist shortage have eased? *AJR Am J Roentgenol*. 2006;187(5):1160-1165. doi:[10.2214/AJR.06.0559](https://doi.org/10.2214/AJR.06.0559) [↩a](#c115-1) [↩b](#c115-2) [↩c](#c115-3) [↩d](#c115-4) [↩e](#c115-5) [↩f](#c115-6) [↩g](#c115-7)
116. <a name="ref-116"></a>US Bureau of Labor Statistics. Computer software engineers and computer programmers. *Occupational Outlook Handbook, 2010-11 Edition (archived)*. Accessed October 7, 2026. [http://web.archive.org/web/2008/http://www.bls.gov/oco/ocos303.htm](http://web.archive.org/web/2008/http://www.bls.gov/oco/ocos303.htm) [↩](#c116-1)
117. <a name="ref-117"></a>US Bureau of Labor Statistics. Software developers (2016-26 projections). *Occupational Outlook Handbook, 2018-19 Edition (archived June 2018)*. Accessed October 7, 2026. [http://web.archive.org/web/20180615000000/https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm](http://web.archive.org/web/20180615000000/https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm) [↩](#c117-1)
118. <a name="ref-118"></a>US Bureau of Labor Statistics. Software developers, quality assurance analysts, and testers. *Occupational Outlook Handbook*. Accessed October 7, 2026. [https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm](https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm) [↩](#c118-1)
119. <a name="ref-119"></a>US Bureau of Labor Statistics. Interpreters and translators. *Occupational Outlook Handbook, 2008-09 Edition (archived May 13, 2008)*. Accessed October 7, 2026. [http://web.archive.org/web/20080513155327/http://www.bls.gov/oco/ocos175.htm](http://web.archive.org/web/20080513155327/http://www.bls.gov/oco/ocos175.htm) [↩](#c119-1)
120. <a name="ref-120"></a>US Bureau of Labor Statistics. Interpreters and translators (2016-26 projections). *Occupational Outlook Handbook, 2018-19 Edition (archived June 2018)*. Accessed October 7, 2026. [http://web.archive.org/web/20180615000000/https://www.bls.gov/ooh/media-and-communication/interpreters-and-translators.htm](http://web.archive.org/web/20180615000000/https://www.bls.gov/ooh/media-and-communication/interpreters-and-translators.htm) [↩](#c120-1)
121. <a name="ref-121"></a>US Bureau of Labor Statistics. Interpreters and translators. *Occupational Outlook Handbook*. Accessed October 7, 2026. [https://www.bls.gov/ooh/media-and-communication/interpreters-and-translators.htm](https://www.bls.gov/ooh/media-and-communication/interpreters-and-translators.htm) [↩](#c121-1)
122. <a name="ref-122"></a>US Bureau of Labor Statistics. Medical transcriptionists. *Occupational Outlook Handbook*. Accessed October 7, 2026. [https://www.bls.gov/ooh/healthcare/medical-transcriptionists.htm](https://www.bls.gov/ooh/healthcare/medical-transcriptionists.htm) [↩](#c122-1)
123. <a name="ref-123"></a>Licurse A, Saket DD, Sunshine JH, Maynard CD, Forman HP. Update on the diagnostic radiology employment market: findings through 2005. *AJR Am J Roentgenol*. 2006;187(3):W249-W254. doi:[10.2214/AJR.06.0344](https://doi.org/10.2214/AJR.06.0344) [↩](#c123-1)
124. <a name="ref-124"></a>Saket DD, Nwanze CC, Maynard CD, Sunshine JH, Forman HP. Update on the diagnostic radiologist employment market: findings through 2004. *AJR Am J Roentgenol*. 2005;185(6):1408-1415. doi:[10.2214/AJR.05.0815](https://doi.org/10.2214/AJR.05.0815) [↩](#c124-1)
125. <a name="ref-125"></a>Saketkhoo DD, Sunshine JH, Covey AM, Forman HP. Findings in 2002 from a help wanted index of job advertisements: is the job-market shortage of diagnostic radiologists easing? *AJR Am J Roentgenol*. 2003;181(2):351-357. doi:[10.2214/ajr.181.2.1810351](https://doi.org/10.2214/ajr.181.2.1810351) [↩a](#c125-1) [↩b](#c125-2)
126. <a name="ref-126"></a>Sunshine JH, Maynard CD, Paros J, Forman HP. Update on the diagnostic radiologist shortage. *AJR Am J Roentgenol*. 2004;182(2):301-305. doi:[10.2214/ajr.182.2.1820301](https://doi.org/10.2214/ajr.182.2.1820301) [↩](#c126-1)
127. <a name="ref-127"></a>Sunshine JH, Maynard CD. Update on the diagnostic radiology employment market: findings through 2006-2007. *J Am Coll Radiol*. 2007;4(10):686-690. doi:[10.1016/j.jacr.2007.06.015](https://doi.org/10.1016/j.jacr.2007.06.015) [↩a](#c127-1) [↩b](#c127-2)
128. <a name="ref-128"></a>Sunshine JH, Maynard CD. Update on the diagnostic radiology employment market: findings through 2007-2008. *J Am Coll Radiol*. 2008;5(7):827-833. doi:[10.1016/j.jacr.2008.02.007](https://doi.org/10.1016/j.jacr.2008.02.007) [↩a](#c128-1) [↩b](#c128-2)
129. <a name="ref-129"></a>Meghea CI, Sunshine JH. Who's overworked and who's underworked among radiologists? An update on the radiologist shortage. *Radiology*. 2005;236(3):932-938. doi:[10.1148/radiol.2363041885](https://doi.org/10.1148/radiol.2363041885) [↩a](#c129-1) [↩b](#c129-2) [↩c](#c129-3)
130. <a name="ref-130"></a>Soni K, Bhargavan M, Forman HP, Sunshine JH. Who's underworked and who's overworked now? An update on radiologist shortage and surplus. *AJR Am J Roentgenol*. 2010;194(3):697-703. doi:[10.2214/AJR.09.2437](https://doi.org/10.2214/AJR.09.2437) [↩a](#c130-1) [↩b](#c130-2) [↩c](#c130-3)
131. <a name="ref-131"></a>Covey AM, Sunshine J, Forman HP. The job market in diagnostic radiology 1999: updated findings from a help wanted index of job advertisements. *AJR Am J Roentgenol*. 2000;175(4):957-961. doi:[10.2214/ajr.175.4.1750957](https://doi.org/10.2214/ajr.175.4.1750957) [↩](#c131-1)
132. <a name="ref-132"></a>Saketkhoo DD, Covey AM, Sunshine J, Forman HP. Updated findings from a help wanted index of job advertisements and an analysis of the policy implications: is the job-market shortage for diagnostic radiologists stabilizing? *AJR Am J Roentgenol*. 2002;179(4):851-858. doi:[10.2214/ajr.179.4.1790851](https://doi.org/10.2214/ajr.179.4.1790851) [↩](#c132-1)
133. <a name="ref-133"></a>Bender CE, Bansal S, Wolfman D, Parikh JR. 2018 ACR Commission on Human Resources workforce survey. *J Am Coll Radiol*. 2019;16(4 pt A):508-512. doi:[10.1016/j.jacr.2018.12.034](https://doi.org/10.1016/j.jacr.2018.12.034) [↩a](#c133-1) [↩b](#c133-2)
134. <a name="ref-134"></a>Bluth EI, Short BW, Willis-Walton S. 2012 ACR Commission on Human Resources workforce survey. *J Am Coll Radiol*. 2012;9(9):625-629. doi:[10.1016/j.jacr.2012.06.001](https://doi.org/10.1016/j.jacr.2012.06.001) [↩a](#c134-1) [↩b](#c134-2)
135. <a name="ref-135"></a>Bluth EI, Truong H, Nsiah E, Hughes D, Short BW. The 2013 ACR Commission on Human Resources workforce survey. *J Am Coll Radiol*. 2013;10(10):750-756. doi:[10.1016/j.jacr.2013.06.010](https://doi.org/10.1016/j.jacr.2013.06.010) [↩](#c135-1)
136. <a name="ref-136"></a>Bluth EI, Bansal S. The 2016 ACR Commission on Human Resources workforce survey. *J Am Coll Radiol*. 2016;13(10):1227-1232. doi:[10.1016/j.jacr.2016.06.006](https://doi.org/10.1016/j.jacr.2016.06.006) [↩](#c136-1)
137. <a name="ref-137"></a>Bluth EI, Bansal S, Bender CE. The 2017 ACR Commission on Human Resources workforce survey. *J Am Coll Radiol*. 2017;14(12):1613-1619. doi:[10.1016/j.jacr.2017.06.012](https://doi.org/10.1016/j.jacr.2017.06.012) [↩](#c137-1)
138. <a name="ref-138"></a>RSNA News. Radiologists see increased pay for second year. *RSNA*. Published December 1, 2015. Accessed October 7, 2026. [https://www.rsna.org/news/2015/december/radiologists-see-increased-pay-for-second-year](https://www.rsna.org/news/2015/december/radiologists-see-increased-pay-for-second-year) [↩a](#c138-1) [↩b](#c138-2)
139. <a name="ref-139"></a>Radiologists among top 10 highest paid medical specialists in 2022. *AuntMinnie*. Published March 30, 2023. Accessed October 7, 2026. [https://www.auntminnie.com/practice-management/article/15633149/radiologists-among-top-10-highest-paid-medical-specialists-in-2022](https://www.auntminnie.com/practice-management/article/15633149/radiologists-among-top-10-highest-paid-medical-specialists-in-2022) [↩a](#c139-1) [↩b](#c139-2)
140. <a name="ref-140"></a>Doximity: radiology makes top 5 specialties for compensation growth. *AuntMinnie*. Published July 31, 2025. Accessed October 7, 2026. [https://www.auntminnie.com/industry-news/market-analysis/article/15751929/doximity-radiology-makes-top-5-specialties-for-compensation-growth](https://www.auntminnie.com/industry-news/market-analysis/article/15751929/doximity-radiology-makes-top-5-specialties-for-compensation-growth) [↩a](#c140-1) [↩b](#c140-2)
141. <a name="ref-141"></a>Inflation swamps specialty salaries, but radiologists stay afloat. *AuntMinnie*. Published August 31, 2007. Accessed October 7, 2026. [https://www.auntminnie.com/practice-management/careers/article/15583656/inflation-swamps-specialty-salaries-but-radiologists-stay-afloat](https://www.auntminnie.com/practice-management/careers/article/15583656/inflation-swamps-specialty-salaries-but-radiologists-stay-afloat) [↩a](#c141-1) [↩b](#c141-2)
142. <a name="ref-142"></a>MGMA: radiologist salaries dip 1.6% in 2010. *AuntMinnie*. Published June 16, 2011. Accessed October 7, 2026. [https://www.auntminnie.com/practice-management/careers/article/15599556/mgma-radiologist-salaries-dip-16-in-2010](https://www.auntminnie.com/practice-management/careers/article/15599556/mgma-radiologist-salaries-dip-16-in-2010) [↩a](#c142-1) [↩b](#c142-2)
143. <a name="ref-143"></a>Sunshine JH, Lewis RS, Schepps B, Forman HP. Data from a professional society placement service as a measure of the employment market for physicians. *Radiology*. 2002;224(1):193-198. doi:[10.1148/radiol.2241011150](https://doi.org/10.1148/radiol.2241011150) [↩](#c143-1)
144. <a name="ref-144"></a>Petrongolo B, Pissarides CA. Looking into the black box: a survey of the matching function. *J Econ Lit*. 2001;39(2):390-431. doi:[10.1257/jel.39.2.390](https://doi.org/10.1257/jel.39.2.390) [↩](#c144-1)
145. <a name="ref-145"></a>Bhargavan M, Kaye AH, Forman HP, Sunshine JH. Workload of radiologists in United States in 2006-2007 and trends since 1991-1992. *Radiology*. 2009;252(2):458-467. doi:[10.1148/radiol.2522081895](https://doi.org/10.1148/radiol.2522081895) [↩a](#c145-1) [↩b](#c145-2) [↩c](#c145-3) [↩d](#c145-4) [↩e](#c145-5) [↩f](#c145-6) [↩g](#c145-7) [↩h](#c145-8) [↩i](#c145-9) [↩j](#c145-10) [↩k](#c145-11) [↩l](#c145-12) [↩m](#c145-13)
146. <a name="ref-146"></a>US Census Bureau. Historical population change data (1910-2020). *US Census Bureau*. Published April 26, 2021. Accessed October 7, 2026. [https://www.census.gov/data/tables/time-series/dec/popchange-data-text.html](https://www.census.gov/data/tables/time-series/dec/popchange-data-text.html) [↩a](#c146-1) [↩b](#c146-2) [↩c](#c146-3) [↩d](#c146-4)
147. <a name="ref-147"></a>Levin DC, Parker L, Palit CD, Rao VM. After nearly a decade of rapid growth, use and complexity of imaging declined, 2008-14. *Health Aff (Millwood)*. 2017;36(4):663-670. doi:[10.1377/hlthaff.2016.0836](https://doi.org/10.1377/hlthaff.2016.0836) [↩a](#c147-1) [↩b](#c147-2) [↩c](#c147-3) [↩d](#c147-4) [↩e](#c147-5) [↩f](#c147-6) [↩g](#c147-7)
148. <a name="ref-148"></a>Hong AS, Levin D, Parker L, Rao VM, Ross-Degnan D, Wharam JF. Trends in diagnostic imaging utilization among Medicare and commercially insured adults from 2003 through 2016. *Radiology*. 2020;294(2):342-350. doi:[10.1148/radiol.2019191116](https://doi.org/10.1148/radiol.2019191116) [↩a](#c148-1) [↩b](#c148-2) [↩c](#c148-3) [↩d](#c148-4) [↩e](#c148-5) [↩f](#c148-6) [↩g](#c148-7)
149. <a name="ref-149"></a>Goodman J, Weare J. Ensemble samplers with affine invariance. *Commun Appl Math Comput Sci*. 2010;5(1):65-80. doi:[10.2140/camcos.2010.5.65](https://doi.org/10.2140/camcos.2010.5.65) [↩](#c149-1)
150. <a name="ref-150"></a>Centers for Medicare & Medicaid Services. Physician/Supplier Procedure Summary, 2010-2025. *data.cms.gov*. Accessed December 23, 2026. [https://data.cms.gov/summary-statistics-on-use-and-payments/physiciansupplier-procedure-summary](https://data.cms.gov/summary-statistics-on-use-and-payments/physiciansupplier-procedure-summary) [↩](#c150-1)
151. <a name="ref-151"></a>Centers for Medicare & Medicaid Services. Medicare Monthly Enrollment. *data.cms.gov*. Accessed December 23, 2026. [https://data.cms.gov/summary-statistics-on-beneficiary-enrollment/medicare-and-medicaid-reports/medicare-monthly-enrollment](https://data.cms.gov/summary-statistics-on-beneficiary-enrollment/medicare-and-medicaid-reports/medicare-monthly-enrollment) [↩](#c151-1)
152. <a name="ref-152"></a>Centers for Medicare & Medicaid Services. CMS Program Statistics: Medicare Advantage physician, non-physician practitioner and supplier, 2016-2023. *data.cms.gov*. Accessed December 23, 2026. [https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-service-type-reports/cms-program-statistics-medicare-advantage-physician-non-physician-practitioner-supplier](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-medicaid-service-type-reports/cms-program-statistics-medicare-advantage-physician-non-physician-practitioner-supplier) [↩](#c152-1)
153. <a name="ref-153"></a>Cutler DM, Klarnet L. Scanning the health care system in the US. *JAMA Health Forum*. 2026;7(4):e261235. doi:[10.1001/jamahealthforum.2026.1235](https://doi.org/10.1001/jamahealthforum.2026.1235) [↩](#c153-1)
154. <a name="ref-154"></a>Agency for Healthcare Research and Quality. Medical Expenditure Panel Survey, household component public use files, 2013-2023. *meps.ahrq.gov*. Accessed December 23, 2026. [https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp](https://meps.ahrq.gov/mepsweb/data_stats/download_data_files.jsp) [↩](#c154-1)
155. <a name="ref-155"></a>Christensen EW, Liu CM, Rula EY, Rao VM. Self-interpretation of imaging studies by ordering providers: frequency and associated provider and practice characteristics. *AJR Am J Roentgenol*. 2025;224(6):e2532769. doi:[10.2214/AJR.25.32769](https://doi.org/10.2214/AJR.25.32769) [↩](#c155-1)
156. <a name="ref-156"></a>Christensen EW, Drake AR, Rula EY, et al. National turnaround time trends for Medicare fee-for-service beneficiaries, 2014-2023. *J Am Coll Radiol*. 2026;23(7):1244-1252. doi:[10.1016/j.jacr.2026.02.038](https://doi.org/10.1016/j.jacr.2026.02.038) [↩](#c156-1)
157. <a name="ref-157"></a>Drake AR, Yuan CX, Wald C, et al. National turnaround time trends for Medicare fee-for-service beneficiaries: updated through 2024. *J Am Coll Radiol*. 2026;23(12):2308-2311. doi:[10.1016/j.jacr.2026.06.015](https://doi.org/10.1016/j.jacr.2026.06.015) [↩](#c157-1)
158. <a name="ref-158"></a>Forman HP, Kamin DS, Covey AM, Sunshine JH. Changes in the market for diagnostic radiologists as measured through a help wanted index. *AJR Am J Roentgenol*. 2000;174(4):933-938. doi:[10.2214/ajr.174.4.1740933](https://doi.org/10.2214/ajr.174.4.1740933) [↩](#c158-1)
159. <a name="ref-159"></a>Society of Interventional Radiology. CMS releases CY 2027 Medicare Physician Fee Schedule final rule. *SIR News*. Published November 9, 2026. Accessed November 29, 2026. [https://www.sirweb.org/publications/news/cms-releases-cy-2027-medicare-physician-fee-schedule-final-rule/](https://www.sirweb.org/publications/news/cms-releases-cy-2027-medicare-physician-fee-schedule-final-rule/) [↩](#c159-1)
160. <a name="ref-160"></a>American Medical Association. *2027 Medicare Physician Payment Schedule and Quality Payment Program final rule summary*. American Medical Association; November 2026. Accessed November 29, 2026. [https://www.ama-assn.org/system/files/ama-2027-mpfs-final-rule-summary.pdf](https://www.ama-assn.org/system/files/ama-2027-mpfs-final-rule-summary.pdf) [↩](#c160-1)
161. <a name="ref-161"></a>Agarwal N, Moehring A, Rajpurkar P, Salz T. Combining human expertise with artificial intelligence: experimental evidence from radiology. NBER Working Paper 31422. National Bureau of Economic Research; 2023. doi:[10.3386/w31422](https://doi.org/10.3386/w31422) [↩a](#c161-1) [↩b](#c161-2)
162. <a name="ref-162"></a>Baker LC. Acquisition of MRI equipment by doctors drives up imaging use and spending. *Health Aff (Millwood)*. 2010;29(12):2252-2259. doi:[10.1377/hlthaff.2009.1099](https://doi.org/10.1377/hlthaff.2009.1099) [↩](#c162-1)

---

<a name="appendix-a"></a>
## Appendix A. Full parameter table

E = empirical, A = anchored, S = subjective. Loadings are on $z_{AI}$ (AI progress), $z_{reg}$ (regulatory friction) and
$z_{dem}$ (appetite for imaging).

| Group | Parameter | Distribution | P10 / P50 / P90 | Unit | Evidence | Sources & notes |
|---|---|---|---|---|---|---|
| demand | Demographic (population + aging) growth of radiologist work, 2026-2045 (`dem_rate`) | Normal(μ=0.52, σ=0.1), truncated [0.15, 0.9] | 0.392 / 0.52 / 0.648 | %/yr | **A** | <a name="c77-16"></a><sup>[77](#ref-77)</sup>, <a name="c78-2"></a><sup>[78](#ref-78)</sup> Christensen et al project +16.9% to +26.9% exams by modality 2023-2055 from population growth and aging alone (≈0.49-0.75%/yr) using Census 2023 projections. CBO's 2026 outlook has slower population growth (349M→364M, 2026-2056), so the centre is shaded down ≈0.1 pt. |
| demand | Demographic growth in 2066 relative to 2026-2045 rate (`dem_late`) | Uniform(0.4, 0.9) | 0.45 / 0.65 / 0.85 | ratio | **A** | <a name="c78-3"></a><sup>[78](#ref-78)</sup> CBO projects population growth slowing to zero by 2056; aging continues to add imaging per capita. |
| demand | Per-capita (age/sex-adjusted) utilization growth, 2026 (`util_g0`) | Normal(μ=1.2, σ=1.05), truncated [-2.0, 4.5] | -0.14 / 1.2 / 2.54 | %/yr | **S** | <a name="c77-17"></a><sup>[77](#ref-77)</sup>, <a name="c81-14"></a><sup>[81](#ref-81)</sup>, <a name="c79-2"></a><sup>[79](#ref-79)</sup>, <a name="c71-5"></a><sup>[71](#ref-71)</sup>, <a name="c80-3"></a><sup>[80](#ref-80)</sup>, <a name="c69-17"></a><sup>[69](#ref-69)</sup> National 2018-22 claims (Christensen et al): projected total utilization in 2055 vs 2023 is +16.9% to +26.9% by modality from population growth and aging alone, and -5.6% to +45.2% if each modality's recent per-person trend continues to 2030 (radiography and nuclear medicine falling, CT and MRI rising). The Neiman Institute's 2026 update projects +17% (MRI) to +25% (CT) by 2055. Older health-system data show faster CT growth (3.7-5.2%/yr, 2013-16) and ED CT per Medicare beneficiary nearly doubled 2013-2023. Each end of the trend range is a single modality (CT up, nuclear medicine down), so a work-weighted claims-based figure is lower than CT's. Version 1.5 centred per-person growth at 0.6%/yr (σ 0.7). The market history fit (model/market_fit.py, §6.3) estimates radiologist work per person in 2022-2026 (its fitted rate is in §4.1), but that estimate is barely narrower than the range it started from and shares sources with the claims-based view. The centre, 1.2%/yr, halfway between, is therefore a judgment informed by both. The spread is 1.5 times v1.5's, a width that tied with 1.0 on the fitting episodes and did better on the held-out ones (wider still did better there, but choosing on held-out years would leak). Growth decays toward ~0.2%/yr. The 'imaging restraint' prior set (near claims-based trends) and 'imaging growth' (the history estimate) bracket it. *Factor loadings: z_dem: +0.7.* |
| demand | Long-run per-capita utilization growth (asymptote) (`util_ginf`) | Normal(μ=0.2, σ=0.75), truncated [-2.0, 3.0] | -0.755 / 0.201 / 1.16 | %/yr | **S** | <a name="c79-3"></a><sup>[79](#ref-79)</sup>, <a name="c77-18"></a><sup>[77](#ref-77)</sup> Growth in CT/MRI per capita has decelerated each decade since 2000; we assume further deceleration but allow either sign. Spread 1.5 times v1.5's, as for the current rate. *Factor loadings: z_dem: +0.7.* |
| demand | Half-life of convergence from current to long-run utilization growth (`util_half`) | Uniform(6, 20) | 7.4 / 13 / 18.6 | years | **S** |   |
| demand | Growth in radiologist work per exam (complexity, images/study), 2026 (`cmplx_g0`) | Normal(μ=0.4, σ=0.3), truncated [-0.2, 1.2] | 0.0476 / 0.407 / 0.782 | %/yr | **A** | <a name="c82-2"></a><sup>[82](#ref-82)</sup> Images per cross-sectional study rose ~10x at Mayo 1999-2010 while exams doubled. Work per exam (RVU-weighted) grows far more slowly than image counts; we decay this term with a 20-year half-life. *Factor loadings: z_dem: +0.3.* |
| demand | Imaging displaced by alternative diagnostics by 2066 (blood tests, AI-ECG, genomics) (`alt_max`) | Triangular(0, mode 0.04, 0.15) | 0.0245 / 0.0592 / 0.109 | share | **S** |   |
| demand | Midpoint year of alternative-diagnostic substitution (`alt_mid`) | Uniform(2035, 2055) | 2037 / 2045 / 2053 | year | **S** |   |
| ai_capability | AI progress speed (quantile → timeline multiplier M) (`ai_u`) | Regime mixture: 26% stall (M 1.6-3.0), 40% trend (lognormal, median 1, σ_log 0.25), 13% fast (M 0.40-0.65), 21% transformative (M 0.25-0.45, task ceilings lifted) | 0.346 / 0.939 / 2.46 | multiplier | **S** | <a name="c30-2"></a><sup>[30](#ref-30)</sup>, <a name="c31-3"></a><sup>[31](#ref-31)</sup>, <a name="c32-4"></a><sup>[32](#ref-32)</sup>, <a name="c33-2"></a><sup>[33](#ref-33)</sup>, <a name="c34-3"></a><sup>[34](#ref-34)</sup>, <a name="c35-2"></a><sup>[35](#ref-35)</sup> M multiplies the years from 2026 until each capability arrives. Regime weights come from the Longitudinal Expert AI Panel (wave 6, February-March 2026): experts and superforecasters gave slow, moderate and rapid AI progress by 2030 about 26%, 53% and 21% on average, where rapid means AI better than any human software engineer and compressing years of research into days. Slow maps to stall, rapid to transformative, and moderate is split 55:18 between trend and fast (judgment). AI-lab leaders and the AI Futures Project expect much faster progress; earlier superforecaster waves slower (prior sets in §8.4). *Factor loadings: z_ai: +1.0.* |
| ai_capability | Midpoint year: reliable draft reports & automated measurements (M=1) (`cap_draft_T0`) | Normal(μ=2028, σ=1.5) | 2026 / 2028 / 2030 | year | **A** | <a name="c46-2"></a><sup>[46](#ref-46)</sup>, <a name="c47-2"></a><sup>[47](#ref-47)</sup>, <a name="c50-2"></a><sup>[50](#ref-50)</sup>, <a name="c60-2"></a><sup>[60](#ref-60)</sup>, <a name="c84-4"></a><sup>[84](#ref-84)</sup> Generative draft reporting gave +15.5% documentation efficiency on 24k radiographs in live use; AI-drafted chest radiograph reports cut reading time 42% in a reader study; generative chest-radiograph drafting tools received FDA Breakthrough designations in 2026. |
| ai_capability | Midpoint year: protocoling, scheduling, QA and admin automation (M=1) (`cap_admin_T0`) | Normal(μ=2030.5, σ=2) | 2028 / 2030 / 2033 | year | **A** | <a name="c84-5"></a><sup>[84](#ref-84)</sup>  |
| ai_capability | Midpoint year: AI assistance that materially speeds interpretation (M=1) (`cap_interp_T0`) | Normal(μ=2033, σ=3) | 2029 / 2033 / 2037 | year | **A** | <a name="c51-3"></a><sup>[51](#ref-51)</sup>, <a name="c52-2"></a><sup>[52](#ref-52)</sup>, <a name="c161-1"></a><sup>[161](#ref-161)</sup>, <a name="c45-2"></a><sup>[45](#ref-45)</sup> Real-world meta-analysis finds no significant time savings yet; effects of AI assistance vary widely across radiologists and erroneous AI output hurts performance; radiologists under-weight AI predictions. |
| ai_capability | Midpoint year: AI support for clinical synthesis/communication (M=1) (`cap_consult_T0`) | Normal(μ=2034, σ=3) | 2030 / 2034 / 2038 | year | **S** | <a name="c84-6"></a><sup>[84](#ref-84)</sup>  |
| ai_capability | Midpoint year: meaningful automation of procedural/physical work (M=1) (`cap_proc_T0`) | Normal(μ=2050, σ=8) | 2040 / 2050 / 2060 | year | **S** |   |
| ai_capability | Capability S-curve width (logistic scale; 10→90% ≈ 4.4×) (`cap_width`) | Uniform(2, 4) | 2.2 / 3 / 3.8 | years | **S** |   |
| ai_tasks | Max time saved on interpretation by assistive AI (radiologist still reads) (`m_interp`) | Beta(6, 14) [mean 0.30] | 0.175 / 0.293 / 0.434 | share | **A** | <a name="c84-7"></a><sup>[84](#ref-84)</sup>, <a name="c52-3"></a><sup>[52](#ref-52)</sup>, <a name="c47-3"></a><sup>[47](#ref-47)</sup> Langlotz's task analysis and reader studies of AI assistance. (European screening workload cuts of 33-44% come from replacing the second reader in double reading, a substitution effect that does not transfer to single-read U.S. practice, so they are not used here.) *Factor loadings: z_ai: +0.4.* |
| ai_tasks | Max time saved on measurement & report drafting (`m_draft`) | Beta(12, 8) [mean 0.60] | 0.459 / 0.603 / 0.737 | share | **A** | <a name="c46-3"></a><sup>[46](#ref-46)</sup>, <a name="c47-4"></a><sup>[47](#ref-47)</sup>, <a name="c48-2"></a><sup>[48](#ref-48)</sup>, <a name="c49-3"></a><sup>[49](#ref-49)</sup>, <a name="c84-8"></a><sup>[84](#ref-84)</sup> Measured savings span 0% to 42% of reading time: +15.5% (live radiographs), −42% (chest-radiograph reader study), −0.46 min per impression (multicentre LLM study), and no sustained gain at one of two CT sites. If drafting and measurement are ~30% of reading time, current tools already capture roughly half of this sub-task. *Factor loadings: z_ai: +0.4.* |
| ai_tasks | Max time saved on clinical synthesis/consultation/communication (`m_consult`) | Beta(5, 15) [mean 0.25] | 0.134 / 0.242 / 0.378 | share | **A** | <a name="c84-9"></a><sup>[84](#ref-84)</sup> Langlotz: record summarization −30% tech/provider communication; non-routine communication −30%; patient explanation −30%. *Factor loadings: z_ai: +0.4.* |
| ai_tasks | Max time saved on administrative work (protocoling, QA, scheduling) (`m_admin`) | Beta(8, 12) [mean 0.40] | 0.263 / 0.397 / 0.541 | share | **A** | <a name="c84-10"></a><sup>[84](#ref-84)</sup> Langlotz: automated protocoling −60% (30-70%). *Factor loadings: z_ai: +0.4.* |
| ai_tasks | Max time saved on physical/procedural work (`m_proc`) | Beta(1.5, 17) [mean 0.08] | 0.0168 / 0.0663 / 0.166 | share | **S** |   *Factor loadings: z_ai: +0.4.* |
| ai_tasks | Midpoint year of effective clinical adoption of assistive AI (`adopt_mid`) | Normal(μ=2029.5, σ=2), truncated [2027, 2040] | 2028 / 2030 / 2032 | year | **A** | <a name="c13-2"></a><sup>[13](#ref-13)</sup>, <a name="c66-2"></a><sup>[66](#ref-66)</sup>, <a name="c67-2"></a><sup>[67](#ref-67)</sup>, <a name="c12-6"></a><sup>[12](#ref-12)</sup>, <a name="c21-2"></a><sup>[21](#ref-21)</sup> ≈1,100 radiology AI devices cleared by 2025 but claims-based use was concentrated in a handful of products; 33.5% of US radiologists reported using any AI in 2020, and 75% of UK departments used AI clinically in 2025 without an overall workload reduction. Precedent: mammography CAD reached most US screening exams within ~6 years of payment. *Factor loadings: z_reg: +0.4, z_ai: -0.3.* |
| ai_tasks | Shortage acceleration of AI adoption (extra adoption-clock speed per unit ln(D/S)) (`adopt_pressure`) | Uniform(0, 4) | 0.4 / 2 / 3.6 | multiplier | **S** | <a name="c81-15"></a><sup>[81](#ref-81)</sup>, <a name="c67-3"></a><sup>[67](#ref-67)</sup> Practices adopt labour-saving AI faster when radiologists are scarce. At a 7% shortage and the midpoint value (2), assistive and autonomous adoption clocks run ~14% faster. Applied only while demand exceeds supply. |
| ai_tasks | Assistive adoption S-curve width (`adopt_width`) | Uniform(1.5, 3.5) | 1.7 / 2.5 / 3.3 | years | **S** |   |
| ai_tasks | Saturation share of work done with assistive AI (`adopt_max`) | Beta(18, 2) [mean 0.90] | 0.81 / 0.913 / 0.972 | share | **S** |   |
| ai_tasks | New oversight work created by AI (governance, auditing, validation), share of time (`ovh_max`) | Uniform(0.02, 0.08) | 0.026 / 0.05 / 0.074 | share | **S** | <a name="c84-11"></a><sup>[84](#ref-84)</sup>, <a name="c74-3"></a><sup>[74](#ref-74)</sup>, <a name="c25-4"></a><sup>[25](#ref-25)</sup> Langlotz does not model AI monitoring/oversight time. In Danish administrative data, chatbot adoption created new integration and oversight tasks that offset most of a ~3% time saving. |
| autonomy | Tier 1 share of interpretive work: normal/negative radiographs & screening exams (`w1`) | Triangular(0.04, mode 0.07, 0.12) | 0.0555 / 0.0753 / 0.1 | share | **A** | <a name="c57-2"></a><sup>[57](#ref-57)</sup>, <a name="c58-2"></a><sup>[58](#ref-58)</sup>, <a name="c53-2"></a><sup>[53](#ref-53)</sup>, <a name="c56-3"></a><sup>[56](#ref-56)</sup>, <a name="c59-3"></a><sup>[59](#ref-59)</sup> AI could autonomously report 7.8% of all posteroanterior chest radiographs at >99% sensitivity (2023) and ~17.5% at 99% sensitivity with a tuned threshold (2024); AI triage let about two-thirds of Danish screening mammograms be single-read (33.5% fewer reads), though that saving comes from European double reading and U.S. screening is single-read. Radiographs and screening mammography are ~20-25% of radiologist work, so tier 1 is ≈4-12% of interpretive work. |
| autonomy | Tier 2 share: all radiographs, screening mammography, standardized follow-ups (`w2`) | Triangular(0.1, mode 0.17, 0.25) | 0.132 / 0.173 / 0.215 | share | **A** | <a name="c84-12"></a><sup>[84](#ref-84)</sup> Langlotz delegation assumptions: mammography 50%, radiography 40%, other modalities 3%. |
| autonomy | Tier 3 share: complex diagnostic CT/MR/US/NM (`w3`) | Triangular(0.35, mode 0.47, 0.57) | 0.401 / 0.465 / 0.523 | share | **S** |   *Factor loadings: z_ai: +0.2.* |
| autonomy | Tier 1 technical capability year (not AI-speed scaled) (`tcap1_T0`) | Normal(μ=2022.5, σ=0.5) | 2022 / 2022 / 2023 | year | **A** | <a name="c59-4"></a><sup>[59](#ref-59)</sup> An autonomous normal-chest-radiograph product received EU CE Class IIb marking in 2022, so tier-1 capability is dated 2022-2023 (v2.0; v1.9 centred it on 2025 to keep its thin-tailed lags consistent with no U.S. authorization yet). |
| autonomy | Tier 2 technical capability year (M=1) (`tcap2_T0`) | Normal(μ=2031, σ=3) | 2027 / 2031 / 2035 | year | **S** |   |
| autonomy | Tier 3 technical capability year (M=1) (`tcap3_T0`) | Normal(μ=2040, σ=5) | 2034 / 2040 / 2046 | year | **S** |   |
| autonomy | Tier 4 (residual hardest work) capability year (M=1) (`tcap4_T0`) | Normal(μ=2052, σ=8) | 2042 / 2052 / 2062 | year | **S** |   |
| regulation | Clinical-validation lag (prospective, multi-site) after capability; tier-1 median (`lval`) | Lognormal(median=2.5, σ_log=0.6) | 1.16 / 2.5 / 5.39 | years | **A** | <a name="c56-4"></a><sup>[56](#ref-56)</sup>, <a name="c54-2"></a><sup>[54](#ref-54)</sup>, <a name="c63-3"></a><sup>[63](#ref-63)</sup> MASAI randomised from April 2021; its interval-cancer endpoint was published in January 2026 (~5 years). 43% of FDA-authorised AI devices had no published clinical validation and only 4% had randomised trials. Tiers 2-4 multiply by 1.2/1.5/1.8. v2.0: heavier tail (sigma 0.6, was 0.4) and no loading on AI progress (see lfda). *Factor loadings: z_reg: +0.3.* |
| regulation | FDA authorization lag for autonomous claims; tier-2 median (`lfda`) | Lognormal(median=2, σ_log=0.8) | 0.717 / 2 / 5.58 | years | **A** | <a name="c12-7"></a><sup>[12](#ref-12)</sup>, <a name="c62-2"></a><sup>[62](#ref-62)</sup>, <a name="c60-3"></a><sup>[60](#ref-60)</sup>, <a name="c61-2"></a><sup>[61](#ref-61)</sup>, <a name="c23-3"></a><sup>[23](#ref-23)</sup> As of October 2026 no autonomous radiology read is FDA-authorized; generative report drafting has reached FDA Breakthrough designation (2026) and one 510(k) report-generating tool keeps the radiologist in control; FDA's AI lifecycle guidance remains a draft. IDx-DR (2018) is the main autonomous precedent. Tier multipliers 0.75/1.0/1.5/2.0. v2.0: four years after European marking of an autonomous normal-radiograph product the U.S. pathway is still closed, so the lag distributions get heavier tails (sigma 0.8, was 0.5). Their loading on AI progress is removed: with it, the fact that no autonomous read is authorized yet counted as evidence against fast general AI progress (it cut the transformative share from 20% to 12% once tier 1 was dated 2022), when it is evidence about regulatory friction; the transformative branch already shortens institutional lags structurally (TAI_LAG_MULT). *Factor loadings: z_reg: +0.7.* |
| regulation | Liability + reimbursement + scope-of-practice acceptance lag; tier-2 median (`lpay`) | Lognormal(median=4, σ_log=0.9) | 1.26 / 4 / 12.7 | years | **A** | <a name="c23-4"></a><sup>[23](#ref-23)</sup>, <a name="c65-3"></a><sup>[65](#ref-65)</sup>, <a name="c64-4"></a><sup>[64](#ref-64)</sup>, <a name="c87-5"></a><sup>[87](#ref-87)</sup> Autonomous retinal AI: FDA 2018 → Category I CPT 92229 in 2021. Mock jurors penalize radiologists who disagree with AI. Medicare professional-component billing presumes physician interpretation. Tier multipliers 0.75/1.0/1.4/1.8. v2.0: heavier tail (sigma 0.9, was 0.6) and no loading on AI progress (see lfda). *Factor loadings: z_reg: +0.7.* |
| regulation | Hospital adoption: years from 'ready' to half of eventual uptake (`ahalf`) | Lognormal(median=4.39, σ_log=0.365) | 2.75 / 4.39 / 7.01 | years | **A** | <a name="c92-2"></a><sup>[92](#ref-92)</sup>, <a name="c88-2"></a><sup>[88](#ref-88)</sup>, <a name="c91-2"></a><sup>[91](#ref-91)</sup>, <a name="c94-2"></a><sup>[94](#ref-94)</sup>, <a name="c98-2"></a><sup>[98](#ref-98)</sup>, <a name="c21-3"></a><sup>[21](#ref-21)</sup> Fitted to four U.S. precedents timed from the date each was permitted and paid for (model/diffusion.py): mammography CAD from Medicare payment (2001), hospital EHRs from the HITECH subsidies (2009), breast tomosynthesis from its CPT code (2015) and digital mammography from its payment codes (2002) reached half of eventual uptake after 3.9, 3.8, 3.5 and 7.1 years. Median and spread are those of the four, widened for the small sample. Unlike them, AI-first reading takes billable work from the radiologists who would adopt it; that conflict is meant to sit in the payment and liability lag, which ends before this clock starts. Through v1.7: median 5.5 years by judgment. *Factor loadings: z_reg: +0.4, z_ai: -0.2.* |
| regulation | Autonomy adoption S-curve width (`awidth`) | Uniform(1.22, 3.38) | 1.44 / 2.3 / 3.16 | years | **A** | <a name="c92-3"></a><sup>[92](#ref-92)</sup>, <a name="c88-3"></a><sup>[88](#ref-88)</sup>, <a name="c94-3"></a><sup>[94](#ref-94)</sup>, <a name="c98-3"></a><sup>[98](#ref-98)</sup> Range of the shapes fitted to the same four precedents. |
| regulation | Eventual uptake of tier-1 autonomy (share of eligible work) (`amax1`) | Beta(17, 3) [mean 0.85] | 0.743 / 0.862 / 0.941 | share | **S** |   *Factor loadings: z_reg: -0.4, z_ai: +0.3.* |
| regulation | Eventual uptake of tier-2 autonomy (`amax2`) | Beta(14, 6) [mean 0.70] | 0.566 / 0.707 / 0.825 | share | **S** |   *Factor loadings: z_reg: -0.4, z_ai: +0.3.* |
| regulation | Eventual uptake of tier-3 autonomy (`amax3`) | Beta(11, 9) [mean 0.55] | 0.408 / 0.552 / 0.69 | share | **S** |   *Factor loadings: z_reg: -0.4, z_ai: +0.3.* |
| regulation | Eventual uptake of tier-4 autonomy (`amax4`) | Beta(8, 12) [mean 0.40] | 0.263 / 0.397 / 0.541 | share | **S** |   *Factor loadings: z_reg: -0.4, z_ai: +0.3.* |
| regulation | Share of interpretation+drafting time actually removed per AI-first/autonomous study (`f_sub`) | Uniform(0.6, 0.95) | 0.635 / 0.775 / 0.915 | share | **S** | <a name="c161-2"></a><sup>[161](#ref-161)</sup>, <a name="c50-3"></a><sup>[50](#ref-50)</sup> Residual human time: sampling QA, sign-off, escalations, liability review. In a 2025 expert evaluation of outpatient chest radiographs, clinically significant errors appeared only in the AI report in 22.8% of cases, only in the radiologist's report in 14.0%, and in both in 24.8%. *Factor loadings: z_ai: +0.3.* |
| jevons | Professional (interpretation) share of the all-in price of an imaging exam (`pc_share`) | Triangular(0.1, mode 0.2, 0.3) | 0.145 / 0.2 / 0.255 | share | **A** | <a name="c99-3"></a><sup>[99](#ref-99)</sup> ≈20% for MRI, ≈25% for radiography of Medicare global fees; lower where hospital facility fees apply. |
| jevons | Share of cost savings passed through to prices paid (`pass_through`) | Beta(4, 6) [mean 0.40] | 0.21 / 0.393 / 0.599 | share | **S** |  Fee schedules are administered and revalued slowly; commercial prices are sticky. |
| jevons | Price elasticity of imaging demand (`elasticity`) | Triangular(-0.6, mode -0.2, -0.05) | -0.452 / -0.268 / -0.141 | elasticity | **A** | <a name="c100-3"></a><sup>[100](#ref-100)</sup>, <a name="c101-3"></a><sup>[101](#ref-101)</sup>, <a name="c102-2"></a><sup>[102](#ref-102)</sup> RAND HIE ≈ −0.2 for medical care, with respect to the patient's out-of-pocket price; professional-fee cuts mostly fall on payers, so this channel is if anything overstated. Deductible shocks cut imaging alongside other services. |
| jevons | Turnaround/availability rebound: extra work per unit of radiologist time freed (`access`) | Triangular(0, mode 0.1, 0.3) | 0.0548 / 0.127 / 0.223 | ratio | **A** | <a name="c103-2"></a><sup>[103](#ref-103)</sup> Non-price rationing: when reads become fast and available 24/7, clinicians order more (ED CT visits rose from 2.8% to 13.9%, 1995-2007). Applied to the share of radiologist time saved. |
| jevons | New AI-enabled imaging applications by 2066 (share of baseline work, before capacity limits) (`new_max`) | Lognormal(median=0.18, σ_log=0.7) | 0.0734 / 0.18 / 0.441 | share | **S** | <a name="c72-4"></a><sup>[72](#ref-72)</sup>, <a name="c106-3"></a><sup>[106](#ref-106)</sup>, <a name="c107-3"></a><sup>[107](#ref-107)</sup>, <a name="c87-6"></a><sup>[87](#ref-87)</sup>, <a name="c55-3"></a><sup>[55](#ref-55)</sup> Of 2024 imaging studies with direct patient-care impact, 49% would increase radiologist workload and <1% would decrease it; AI studies were about 14 times higher odds of adding work (odds ratio 14.3). Examples: opportunistic CT screening, lung screening (18% uptake in 2022), AI coronary plaque analysis (Category I CPT 75577 from 2026). *Factor loadings: z_ai: +0.5, z_dem: +0.3.* |
| jevons | Midpoint year of new-application uptake (M=1) (`new_T0`) | Normal(μ=2038, σ=4) | 2033 / 2038 / 2043 | year | **S** |   |
| jevons | New-application S-curve width (`new_width`) | Uniform(3, 6) | 3.3 / 4.5 / 5.7 | years | **S** |   |
| jevons | Radiologist labour intensity of new-application work vs a typical exam (`lambda_new`) | Uniform(0.4, 1) | 0.46 / 0.7 / 0.94 | ratio | **S** |   |
| jevons | Extra follow-up work from AI-detected (incidental) findings at full deployment (`iota`) | Triangular(0, mode 0.03, 0.08) | 0.0155 / 0.0353 / 0.06 | share | **A** | <a name="c55-4"></a><sup>[55](#ref-55)</sup>, <a name="c108-2"></a><sup>[108](#ref-108)</sup> AI-supported screening raised cancer detection 17.6-29% with flat recall; more findings mean more follow-up. |
| jevons | Latent demand currently rationed by scanner/technologist capacity (`latent`) | Triangular(0.02, mode 0.06, 0.12) | 0.04 / 0.0652 / 0.0955 | share | **A** | <a name="c105-2"></a><sup>[105](#ref-105)</sup> CT technologist vacancy 19.4% and MRI 17.4% in 2025. |
| jevons | AI-driven acquisition throughput gain at maturity (faster scans, auto-positioning) (`thru_H`) | Lognormal(median=0.3, σ_log=0.45) | 0.169 / 0.3 / 0.534 | share | **A** | <a name="c104-2"></a><sup>[104](#ref-104)</sup> Deep-learning reconstruction cut knee MRI time ≈44% prospectively; CT is already fast and table time dominates. *Factor loadings: z_ai: +0.5.* |
| jevons | Midpoint year of throughput gains (M=1) (`thru_T0`) | Normal(μ=2032, σ=3) | 2028 / 2032 / 2036 | year | **A** | <a name="c104-3"></a><sup>[104](#ref-104)</sup>  |
| jevons | Long-run extra scanner/technologist capacity built in response to demand (by 2066) (`cap_invest`) | Uniform(0, 0.25) | 0.025 / 0.125 / 0.225 | share | **S** | <a name="c162-1"></a><sup>[162](#ref-162)</sup>  |
| jevons | AI-enabled utilization management (order decision support, payer AI prior auth) (`um_max`) | Triangular(0, mode 0.03, 0.08) | 0.0155 / 0.0353 / 0.06 | share | **A** | <a name="c84-13"></a><sup>[84](#ref-84)</sup>, <a name="c109-4"></a><sup>[109](#ref-109)</sup> Langlotz: order-entry decision support −3% (0-6%) of advanced imaging; Medicare HI trust fund depletion projected 2033. *Factor loadings: z_dem: -0.4.* |
| jevons | Reads shifting to non-radiologists with AI support by 2066 (`scope_max`) | Triangular(0, mode 0.03, 0.1) | 0.0173 / 0.0408 / 0.0735 | share | **S** |   |
| jevons | New radiologist tasks created alongside AI (reinstatement), share of baseline work (`nt_max`) | Triangular(0, mode 0.04, 0.12) | 0.0219 / 0.0507 / 0.089 | share | **S** | <a name="c25-5"></a><sup>[25](#ref-25)</sup>, <a name="c27-4"></a><sup>[27](#ref-27)</sup>, <a name="c72-5"></a><sup>[72](#ref-72)</sup> e.g. AI governance roles, theranostics, quantitative-imaging consults, multidisciplinary precision-medicine work. *Factor loadings: z_ai: +0.3.* |
| supply | Attrition hazard multiplier (post-COVID ≈ high end) (`attr_mult`) | Uniform(0.95, 1.25) | 0.98 / 1.1 / 1.22 | multiplier | **A** | <a name="c1-10"></a><sup>[1](#ref-1)</sup>, <a name="c81-16"></a><sup>[81](#ref-81)</sup>, <a name="c70-4"></a><sup>[70](#ref-70)</sup> Measured attrition rose from 1.1%/yr (2014) to 2.0% (2019) and 2.5% (2022). With flat residency positions, multipliers of 1.0 and 1.2 reproduce the published supply projections under blended 2014-23 attrition (+25.7% by 2055) and post-COVID attrition (+20.9%); the range is centred between them, nearer the post-COVID case the Neiman 2026 update emphasises. Turnover between practices also roughly doubled (adjusted odds 1.96, 2022 vs 2013). |
| supply | Trend growth in DR residency positions (before market response) (`slot_g`) | Normal(μ=1.5, σ=0.8), truncated [-1.0, 3.5] | 0.476 / 1.49 / 2.5 | %/yr | **A** | <a name="c110-8"></a><sup>[110](#ref-110)</sup>, <a name="c10-3"></a><sup>[10](#ref-10)</sup>, <a name="c1-11"></a><sup>[1](#ref-1)</sup> DR positions rose 33% from 2010 to 2025 (about 1.9%/yr) and from 1,132 (2022) to 1,241 (2026), about 2.3%/yr. We centre slightly lower (1.5%/yr) because Medicare GME caps bind and PGY-1 applicants fell 14% over 2023-2026; the 'residency growth continues' prior set uses 1.9%/yr. |
| supply | Residency-position response to market signal (elasticity to ln D/S) (`resid_gamma`) | Uniform(0.3, 1.5) | 0.42 / 0.9 / 1.38 | elasticity | **A** | <a name="c17-2"></a><sup>[17](#ref-17)</sup>, <a name="c16-8"></a><sup>[16](#ref-16)</sup>, <a name="c19-2"></a><sup>[19](#ref-19)</sup> After the mid-1990s downturn, radiology trainee numbers fell to a 1997 nadir (3,080) and then rose 84% by 2011; medical-student interest tracks the job market. |
| supply | Fill-rate response to oversupply (applicant flight) (`fill_kappa`) | Uniform(0.3, 1.5) | 0.42 / 0.9 / 1.38 | elasticity | **A** | <a name="c17-3"></a><sup>[17](#ref-17)</sup>, <a name="c18-2"></a><sup>[18](#ref-18)</sup> 2015 Match, during the last oversupply: 86% of advanced DR positions filled, 55 of 166 programs went unfilled, and U.S. graduates took 67% of matched positions. |
| supply | Information/perception lag before the pipeline reacts (`resid_lag`) | Uniform(1, 3) | 1.2 / 2 / 2.8 | years | **A** | <a name="c17-4"></a><sup>[17](#ref-17)</sup>  |
| supply | Applicant deterrence from visible AI progress (max fill-rate loss) (`fear`) | Uniform(0, 0.08) | 0.008 / 0.04 / 0.072 | share | **A** | <a name="c10-4"></a><sup>[10](#ref-10)</sup>, <a name="c20-2"></a><sup>[20](#ref-20)</sup> DR PGY-1 applicants fell 14% over 2023-2026 even as positions hit records and 98% of them still filled. In a 32-school survey, radiology's first-choice share fell from 21.4% to 17.7% when students considered AI. |
| supply | Drift in FTE per radiologist (part-time, generational preferences) (`fte_drift`) | Normal(μ=-0.1, σ=0.15) | -0.292 / -0.1 / 0.0922 | %/yr | **S** |   |
| market | Market history: speed, shortage- and surplus-side limits, today's balance and adjustment state (`market_u`) | Joint draw from the fitted market history (2000 posterior rows): speed 0.04/0.15/0.28, shortage-side limit 0.05/0.25/0.45, surplus-side limit 0.06/0.22/0.37, 2026 supply ÷ demand 0.90/0.94/0.97, 2026 adjustment state -0.02/0.01/0.06 (P10/P50/P90) | 0.0608 / 0.218 / 0.366 | surplus-side limit, log | **A** | <a name="c129-3"></a><sup>[129](#ref-129)</sup>, <a name="c130-3"></a><sup>[130](#ref-130)</sup>, <a name="c127-2"></a><sup>[127](#ref-127)</sup>, <a name="c128-2"></a><sup>[128](#ref-128)</sup>, <a name="c134-2"></a><sup>[134](#ref-134)</sup>, <a name="c133-2"></a><sup>[133](#ref-133)</sup>, <a name="c11-4"></a><sup>[11](#ref-11)</sup>, <a name="c113-2"></a><sup>[113](#ref-113)</sup> Each future draws one row of a posterior sample from model/market_fit.py, which fits radiology's job market in 1995-2026 to measured indicators (job listings per seeker, desired workload, job advertisements, hires per graduate, relative pay; data/market_indicators.csv). Drawing whole rows keeps the parameters' correlations. History bounds both limits only from below (about 0.1); the surplus-side limit is capped at ln 1.5, the most radiologists' work could grow if every imaging study non-radiologists read moved to them (1993-1999 Medicare volumes). The shortage-side limit's cap of 0.5 is a judgment. |

Task-share Dirichlet (concentration 80): interpretation 0.42, drafting/measurement 0.18, consultation 0.13, administration
0.15, procedures 0.12 <a name="c84-14"></a><a name="c85-2"></a><sup>[84](#ref-84),[85](#ref-85)</sup>.
