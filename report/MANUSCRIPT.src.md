# Will AI Shrink the Market for Radiologists? A Scenario-Decomposition Model of U.S. Radiologist Supply and Demand, 2026–2066

Journal-length version of the technical report (report/REPORT.src.md), which is its Supplementary Appendix. Numbers in
double braces are filled from outputs/ by paper/build_tex.py --manuscript, exactly as for the report; citations use the
keys in model/references.py. "Supplement §N" refers to sections of the technical report.

<!-- BODY -->
## Abstract

**Purpose.** To identify which mechanisms determine whether artificial intelligence (AI) shrinks the U.S. market for
radiologists, and how much each matters, rather than to issue a single 40-year projection.

**Methods.** A Monte Carlo model decomposes radiologist demand and supply into baseline imaging demand, task-level AI
productivity, a regulatory and adoption pipeline for autonomous reading, induced demand, a cohort model of supply, and a market
adjustment that moves work between radiologists and other clinicians when they diverge. The adjustment was fitted by Markov chain
Monte Carlo to {{mkt['n_obs']}} measurements of radiology's job market from 1995 to 2025 and tested by refitting at four past dates.
{{n_params}} uncertain inputs were propagated through {{f"{n_sims:,}"}} simulated futures consistent with events to date. Results are
reported in two layers: futures with stalled, trend or fast AI progress, where training pipelines, fees and relative pay stay
coherent, and all futures, including a transformative-AI branch. Meaningful oversupply is supply exceeding demand by more than 10%.

**Results.** Refitted at past dates, the structural model forecast later measurements
{{'better' if mkt['backtest']['summary']['model'] > mkt['backtest']['summary']['noadj'] else 'worse'}} than accounting alone and, on average,
{{'better' if mkt['backtest']['summary']['model'] > mkt['backtest']['summary']['balanced'] else 'worse'}} than assuming a balanced market. Today's shortage (supply ÷ demand ≈ {{num(mkt['main']['ratio2026']['p50'])}}) most
likely eases into rough balance by the mid-2030s. Without the transformative branch, meaningful oversupply occurred in
{{pct(snt[2035]['p_oversupply'])}} of futures in 2035, {{pct(snt[2045]['p_oversupply'])}} in 2045 and {{pct(snt[2055]['p_oversupply'])}}
in 2055; with it, {{pct(sm[2035]['p_oversupply'])}}, {{pct(sm[2045]['p_oversupply'])}} and {{pct(sm[2055]['p_oversupply'])}}. The
weight on that branch was the largest single driver, followed by {{top_drivers('pOver2045', 1, 2).replace('market adjustment', 'the market adjustment')}}. If
surpluses were never absorbed, the 2045 figures were {{pct(rb['structures']['shortage_only']['2045']['p_over_non_tai'])}} and
{{pct(rb['structures']['shortage_only']['2045']['p_over'])}}. If fee schedules recapture AI's time savings, the same income
requires about {{num(lab['fees_non_tai']['1.0']['2045']['volume']['p50'])}} (stall–fast) to {{num(lab['fees']['1.0']['2045']['volume']['p50'])}}
(all futures) times today's daily volume by 2045.

**Conclusion.** A large AI-driven surplus of radiologists is a minority outcome concentrated in very rapid general AI progress;
how surpluses are absorbed and who keeps AI's time savings matter about as much as headcount. The model names observable
signposts for updating.

**Keywords:** radiology workforce; artificial intelligence; workforce planning; scenario analysis; Monte Carlo simulation;
physician payment

## Introduction

Diagnostic radiology is the specialty most often named as a likely casualty of AI. In 2016 Geoffrey Hinton said that people
"should stop training radiologists now" [@hinton_2016]. A decade later, diagnostic-radiology programs offered a record 1,241
positions and filled 98% of them [@nrmp_2026], the Food and Drug Administration (FDA) lists more than 1,600 AI-enabled
devices, about three-quarters in radiology [@fda_ai_2026], and clinical use is concentrated in a handful of products
[@wu_2024]. Practices report a shortage [@rula_2026; @zamani_2026], and published projections, which hold technology fixed,
extrapolate it [@christensen_util; @christensen_supply].

Trainees and planners need something else: how the outlook depends on AI progress, on how the market responds to imbalances,
and on payment policy, and which of these to watch. Task-based economics frames the problem: automation displaces labor from the
tasks it takes over, lowers costs, raises demand, and creates new tasks [@acemoglu_restrepo_2019; @bessen_2019]. Langlotz applied
it to radiology and concluded that AI is more likely to change the work than remove it [@langlotz_2025].

We start from a sobering result. Structural forecasts of labor markets have a weak record, and ours is no exception: refitted at
past dates, it {{'beat' if mkt['backtest']['summary']['model'] > mkt['backtest']['summary']['noadj'] else 'lost to'}} accounting alone but
{{'also beat' if mkt['backtest']['summary']['model'] > mkt['backtest']['summary']['balanced'] else 'not, on average,'}} a naive forecast that the market stays balanced. We therefore present
the model as a transparent decomposition rather than an oracle. It isolates which institutional mechanisms move the outlook
(narrow assistive AI versus very rapid general AI, the regulatory pipeline for autonomous reading, how surpluses are absorbed,
and fee policy), reports probabilities as structured judgment under stated assumptions, and names signposts that would update
them. Code, data and the full technical report are public.

## Methods

### Model overview

The model projects U.S. radiologist full-time-equivalent (FTE) demand and supply annually from 2026 to 2066 (\figref{fig:model};
Supplement §4). Outputs are indices relative to 2026. Each of the {{n_params}} uncertain inputs has an explicit distribution and an
evidence grade ({{ev_n('Anchored')}} anchored, {{ev_n('Subjective')}} subjective); fixed calibration targets carry the empirical
backbone (Supplement §5 and Appendix A).

```{=latex}
\begin{figure}[tbp]\centering\input{model_diagram}
\caption{Model structure. Grey arrows show how demand and supply are computed; red dashed arrows are the three feedback
loops: the lagged residency response, faster AI adoption during a shortage, and the market adjustment.
\backlink{fig:model}}\label{fig:model}\end{figure}
```

### Demand and AI

Baseline demand grows with population, aging, per-capita imaging and work per exam, calibrated to a claims-based projection
[@christensen_util]. AI productivity follows a task-based model [@langlotz_2025]: radiologist time splits into interpretation,
drafting, consultation, administration and procedures, each with its own ceiling on AI time savings, capability curve and adoption
curve, plus new oversight work. These assistive savings need no autonomous FDA label in any scenario: radiologist-in-the-loop tools
cleared as assistive devices can save time on capability and adoption alone. Autonomous reading is modeled for four tiers of exam
difficulty, from normal radiographs to the hardest cross-sectional work, as a chain from capability through clinical validation,
FDA authorization and payer and liability acceptance to hospital adoption, with adoption timing fitted to four past imaging and
health-IT technologies [@lehman_2015; @adler_milstein_2017] (Supplement §4.2–4.3). Tier-1 capability is dated 2022–2023, when an
autonomous normal-radiograph product received European marking [@oxipit_2022]. For that to be consistent with no U.S. autonomous
authorization by late 2026, the regulatory lags have heavy tails; conditioning on that non-event kept
{{pct(n_sims / n_drawn)}} of the futures drawn. Induced demand has eight channels (cheaper and faster reads, scanner throughput,
new uses, follow-up of AI findings and new tasks add work; utilization management and a shift of AI-assisted reads to other
clinicians remove it), with the exam-generating channels capped by scanner capacity [@jevons_1865] (Supplement §4.4).

### Supply and the market adjustment

A cohort model tracks practicing radiologists, the pooled diagnostic, interventional and nuclear-medicine workforce that the
supply projection and the market data describe. Entrants are filled diagnostic-radiology positions, one for one, which respond to
the market with a lag, plus integrated interventional and nuclear-medicine positions taken from the data. The 2023 age structure
and exit hazard are fitted to measured headcount growth, exit rates, career length and a published flat-positions projection
[@rosenkrantz_2016; @christensen_supply] (Supplement §4.5, §6.3).

When radiologists are scarce, some imaging work moves to other clinicians and turnaround lengthens; when they are plentiful,
radiologists take work back. The market adjustment closes a share of the remaining imbalance each year, up to separate limits
for shortages and surpluses, the latter capped by the share of imaging non-radiologists read. Its speed, limits and today's
imbalance were fitted jointly by Markov chain Monte Carlo to {{mkt['n_obs']}} measurements from five series (job listings per
seeker, desired workload, job advertisements, hires per graduate and relative pay), each linked to the imbalance by a stated
equation; {{mkt['main']['ensembles']}} independently started ensembles agreed (rank-normalized split $\hat R \le$
{{num(max(cal['market']['rhat'].values()), 3)}}) (Supplement §4.7, §6.3). Because measured gains in work per radiologist enter the
history as their own driver, the adjustment represents work transfer, not faster adoption of labor-saving tools; AI enters
demand through separate channels, each counted once.

### Scenarios and reporting layers

Inputs are correlated through three latent factors (AI progress, regulatory friction, appetite for imaging). AI progress is a
mixture of stall, trend, fast and transformative regimes weighted {{pct(cal['regimes']['weights'][0])}},
{{pct(cal['regimes']['weights'][1])}}, {{pct(cal['regimes']['weights'][2])}} and {{pct(cal['regimes']['weights'][3])}} from a
standing expert panel's forecast of general AI progress [@leap_2025; @leap_2026]; mapping its rapid-progress scenario onto a
radiology branch with lifted limits on AI time savings and shorter institutional lags is our judgment. Inside that branch, a
U.S. residency pipeline, Medicare fees and pay relative to other physicians, which this model holds as its setting, are
unlikely to stay as they are. We therefore report two layers: the stall, trend and fast regimes, renormalized
({{pct(1 - x['tai_split']['2045']['weight'])}} of kept futures), and the full mixture.

### Outcomes, validation and sensitivity

Meaningful oversupply is supply ÷ demand above 1.10, about twice the surplus the history fit places in 2012–13, when new
graduates struggled to find jobs [@bluth_2014; @pfeifer_2017]; a meaningful shortage is below 0.90. The market model was
refitted at 2002, 2007, 2012 and 2016 using only measurements published by then and scored on later measurements against
accounting alone, persistence and an always-balanced market. Sensitivity pinned assumption groups at their 10th and 90th
percentiles among futures consistent with events, and robustness used {{len(rb['priors']) - 1}} alternative prior sets and
{{len([k for k, v in rb['structures'].items() if k != 'base' and not v['counterfactual']])}} alternative structures (Supplement
§6.3, §8). A fee readout applies three explicit shares (0%, 50%, 100%) of AI's time savings recaptured through fee cuts.

## Results

### Fit to history and forecast skill

The fitted market reproduced the late-1990s shortage, the mid-2000s balance, the 2012–13 surplus and today's shortage (Figure 15):
{{mkt['main']['fit_check']['within2']}} of {{mkt['main']['fit_check']['points']}} point measurements lay within two standard errors.
Refitted at past dates, the model with the adjustment scored {{num(mkt['backtest']['summary']['model'])}} (mean log predictive
density per later measurement) against {{num(mkt['backtest']['summary']['noadj'])}} for accounting alone and
{{num(mkt['backtest']['summary']['balanced'])}} for a balanced market. It beat accounting alone in
{{pct(mkt['backtest']['paired']['model_vs_noadj']['share_better'])}} of paired comparisons and the balanced market only from
{{" and ".join([o for o in mkt['backtest']['by_origin'] if mkt['backtest']['by_origin'][o]['model'] > mkt['backtest']['by_origin'][o]['balanced']])}}.
Radiology's market has corrected imbalances faster than the model explains.

![Figure 15. Supply ÷ demand for U.S. radiologists, 1995–2026, fitted to measured job-market indicators (median and 80% range), with and without the market adjustment. Markers convert each measurement to supply ÷ demand with the fitted measurement equations.](figures/fig15_history.svg)

### Check against Medicare claims

Two inputs that matter most outside AI, imaging growth and the market's response, were compared with Medicare's procedure summaries,
which total all Part B fee-for-service claims for 2010–2025 [@cms_psps]. These data were not used in the main fit. Radiologists'
imaging work per beneficiary, valued at fixed 2025 work RVUs and adjusted for age, grew {{num(cl['growth']['medicare'], 1)}}% a year
from 2013 to 2025. Bridged to all ages with the Medical Expenditure Panel Survey [@meps], that is
{{num(cl['growth']['all_ages'][0], 1)}}–{{num(cl['growth']['all_ages'][1], 1)}}% a year, against the {{num(cl['growth']['model_assumes'], 1)}}%
the model starts from. Imaging work moved toward radiologists in the soft market of 2010–2018 and away from them in 2018–2025, as the
model predicts, but by about half or less of the fitted amounts. Refitting the market's speed to these shifts raised 2045 oversupply to
{{pct(rb['structures']['claims_speed']['2045']['p_over_non_tai'])}} without the transformative branch and
{{pct(rb['structures']['claims_speed']['2045']['p_over'])}} with it (main model {{pct(rb['structures']['base']['2045']['p_over_non_tai'])}}
and {{pct(rb['structures']['base']['2045']['p_over'])}}). We report this as a sensitivity result, because claims show who reads but not
hours, pace or hiring (Supplement §6.4).

### The outlook in two layers

In both layers today's shortage most likely eases into rough balance by the mid-2030s (Table 1, Figure 1). Without the
transformative branch, median demand rose {{chg(snt[2045]['demand_p50'])}} by 2045 while AI productivity reached
{{num(snt[2045]['productivity_p50'])}} times its 2026 level, and meaningful oversupply was {{pct(snt[2035]['p_oversupply'])}}
likely in 2035 and {{pct(snt[2045]['p_oversupply'])}} in 2045, against a meaningful shortage of {{pct(snt[2035]['p_shortage_10'])}}
and {{pct(snt[2045]['p_shortage_10'])}}. Including that branch, oversupply was {{pct(sm[2035]['p_oversupply'])}} and
{{pct(sm[2045]['p_oversupply'])}} likely. Within the transformative branch {{pct(x['tai_split']['2045']['p_over_tai'])}} of futures were
oversupplied in 2045, so the full-mixture probability moves almost one-for-one with the branch weight $w$: about
{{num(x['tai_split']['2045']['p_over_other'], 2)}} + {{num(x['tai_split']['2045']['p_over_tai'] - x['tai_split']['2045']['p_over_other'], 2)}}$\,w$
(Figure 11). A collapse of demand below half of today's was a tail ({{pct(sm[2045]['p_demand_below_50'])}} in 2045, almost all
transformative).

Table: Table 1. Headline results in two layers: median (10th–90th percentile) across simulated futures, with demand and productivity as indices relative to 2026. Probabilities are shares of simulated futures under the model's assumptions.

{{key_table()}}

![Figure 1. Radiologist FTE demand (after the market adjustment; median, 50% and 80% intervals) and supply (median and 80% interval, dashed), in units of 2026 demand, all futures.](figures/fig01_demand_supply.svg)

![Figure 11. Median FTE demand by AI-progress regime (share of simulated futures in brackets), with median supply across all futures.](figures/fig11_regimes.svg)

### What moves the outlook

After the speed of AI progress, the largest drivers of 2045 oversupply were
{{top_drivers('pOver2045').replace('market adjustment', 'the market adjustment')}} (Figure 6b). The structural choice that
mattered most was how surpluses are absorbed: with no return of work to radiologists, 2045 oversupply was
{{pct(rb['structures']['shortage_only']['2045']['p_over_non_tai'])}} without the transformative branch and
{{pct(rb['structures']['shortage_only']['2045']['p_over'])}} with it; with return capped at 10% above today's level,
{{pct(rb['structures']['surplus_cap10']['2045']['p_over_non_tai'])}} and {{pct(rb['structures']['surplus_cap10']['2045']['p_over'])}}.
High-efficiency assistive AI without transformative AI, with interpretation and drafting savings reaching 55% and 80% in the fast
regime and the upper half of trend, raised oversupply without the transformative branch to
{{pct(rb['structures']['hi_assist']['2035']['p_over_non_tai'])}} in 2035 and {{pct(rb['structures']['hi_assist']['2045']['p_over_non_tai'])}}
in 2045, and combining that assistive boost with no surplus absorption gave
{{pct(rb['structures']['hi_assist_shortage_only']['2045']['p_over_non_tai'])}} without the transformative branch and
{{pct(rb['structures']['hi_assist_shortage_only']['2045']['p_over'])}} across all futures in 2045: narrow AI alone can produce a meaningful surplus when clinical work does not flow back.
Across all prior sets and structures the full-mixture 2045 probability ranged from {{pct(rb['band']['2045']['lo'])}} to
{{pct(rb['band']['2045']['hi'])}}, most of it from the AI-progress prior (Figure 14). Induced demand offset a median
{{pct(jv[2045]['offset_p50'])}} of the labor AI saved by 2045 and exceeded it in only {{pct(jv[2045]['p_jevons'])}} of futures.

![Figure 6b. One-at-a-time sensitivity of P(meaningful oversupply) in 2045, all futures. Each assumption group is pinned at its 10th and 90th percentiles among futures consistent with events; bold rows are six commonly debated assumptions.](figures/fig06b_tornado_oversupply.svg)

![Figure 14. P(meaningful oversupply) in 2035, 2045 and 2055 under alternative prior sets (circles) and model structures (diamonds), all futures.](figures/fig14_robustness.svg)

### Careers, pay and workload

Oversupply at the start of independent practice was unlikely for current residents
({{pct(stage('Radiology resident, R4')['entry_p_over_nt'])}} / {{pct(stage('Radiology resident, R4')['entry_p_over'])}} for fourth-years,
stall–fast / all futures) and more likely for college juniors ({{pct(stage('Pre-med (college junior)')['entry_p_over_nt'])}} /
{{pct(stage('Pre-med (college junior)')['entry_p_over'])}}); the chance of at least one oversupplied year before 2066 was about
{{pct(stage('Pre-med (college junior)')['p_any_over_career_nt'])}} / {{pct(stage('Pre-med (college junior)')['p_any_over_career'])}} at
every stage (Table 2). The model's signals of a surplus are relative pay and the hiring market, not unemployment: across all futures median
relative pay in 2045 was {{num(lab['by_year']['2045']['pay_p50'])}} times its 2026 level as today's shortage premium erodes. Fee policy
can matter as much. If fees stay fixed, AI lets radiologists read today's volume in {{num(lab['fees_non_tai']['0.0']['2045']['hours']['p50'])}} /
{{num(lab['fees']['0.0']['2045']['hours']['p50'])}} of today's hours by 2045 (stall–fast / all futures, medians); if fee cuts recapture
all of the time saved, hours stay the same and holding income requires {{num(lab['fees_non_tai']['1.0']['2045']['volume']['p50'])}} /
{{num(lab['fees']['1.0']['2045']['volume']['p50'])}} times today's daily volume, the workload margin that would move before headcount
(Supplement §9.2).

Table: Table 2. Probability of meaningful oversupply by training stage in fall 2026, stall, trend and fast AI only / all futures, assuming a one-year fellowship: at the start of independent practice, 10 and 20 years later, and in at least one year between the start and 2066.

{{career_table()}}

## Discussion

The model's value is less its probabilities than what they decompose into. In futures without very rapid general AI, narrow
assistive AI that saves substantial time, with no autonomous label, leaves a meaningful surplus unlikely for a decade and a
minority outcome later, because imaging keeps growing and the market moves work back to radiologists as they become plentiful.
The large surpluses are in the transformative branch, where the institutions this model holds fixed would not hold.

### Comparison with earlier projections

Claims-based projections foresee a lasting shortage [@christensen_util; @christensen_supply; @rula_2026]. Our baseline without
further AI agrees, but AI time savings and the market adjustment change the outlook. We reach Langlotz's central conclusion that
AI changes rather than eliminates the work [@langlotz_2025] while quantifying the tail where it does not.

### Margins a national aggregate misses

*Market bifurcation.* Remote interpretation of commodity studies (radiographs, routine emergency CT) is exposed to teleradiology
and AI drafting; physically anchored work (image-guided procedures, breast and musculoskeletal intervention, on-site
multidisciplinary consultation) is not. A national surplus could coexist with local shortages of the latter.

*Industrial organization.* Radiologists are consolidating into ever larger groups: the share in groups of 100 or more rose from
39% to 51% in four years [@rosenkrantz_2020]. Large groups and national teleradiology platforms can deploy assistive AI faster
and are better placed to capture its savings, which could speed both adoption and fee pressure.

*Apprenticeship.* If AI handles normal studies and drafts routine reports, residents see fewer of the cases that build pattern
recognition, and readers of every experience level defer to wrong AI suggestions [@dratsch_2023]. Training may need deliberate
unassisted reading.

*Correlated career risk.* In the transformative branch other cognitive specialties are disrupted at the same time, so that branch
is a weaker reason to avoid radiology than single-specialty framing suggests.

### Limitations

The model is a national aggregate, and the shortage is local and uneven [@rula_2026; @zamani_2026]. Supply is a pooled workforce
whose fitted age structure balances supply-history sources that disagree. The hiring series counts moves between jobs as well as
first jobs; refitting without it gave {{pct(rb['structures']['market_no_hires']['2045']['p_over'])}} oversupplied in 2045 (main model
{{pct(sm[2045]['p_oversupply'])}}). Subjective inputs dominate the spread, and the AI-regime weights rest on one panel. The
adjustment's limits come from imbalances of about ±15% (with posteriors above ~0.1 mostly reflecting their uniform priors, and the imaging other clinicians read, {{pct(cl['room']['all'])}} of radiologists' own Medicare work in 2025, falling to {{pct(cl['room']['noncardiac'])}} without cardiac imaging), an extrapolation for larger AI-driven shifts. Validation is limited to
{{mkt['n_obs']}} measurements, four start years and three other occupations. Scanner capacity caps AI-induced exams but not baseline growth; international-graduate alternate pathways and AI vendor licensing fees are outside the model; and pay and the fee readout do not feed back into supply or demand. The horizon is 40 years; the long-range probabilities are structured judgment, not measurement.

### Implications and signposts

For trainees, the next decade looks more like the present than like the scenarios that dominate public discussion. For
planners, the results argue against both large cuts to training positions and large expansions justified by the current
shortage alone. The forecast names what to watch: multi-site real-world drafting time savings of 15% or more under assistive
clearance; FDA authorization of autonomous reads of normal studies; payment for AI-only reads and liability safe harbors; and
further Medicare efficiency adjustments aimed at high-volume CT and MR codes, beyond the 2.5% cut to work RVUs for
services not billed by time that the 2026 fee schedule introduced [@cms_pfs_2026] and the 2027 final rule kept in force
[@sir_pfs_2027], on top of conversion-factor cuts such as 2027's 2.31% for clinicians outside qualifying APMs as the
temporary 2026 increase expired [@ama_pfs_2027]. Each would raise oversupply risk or workload; stalled
authorizations and continued imaging growth would lower it. Each release archives checkable near-term predictions so the forecast
can be scored (Supplement §9.3, §10.1).

## Conclusion

A transparent scenario model fitted to three decades of radiology's job market finds that a large AI-driven surplus of U.S.
radiologists is a minority outcome concentrated in very rapid general AI progress, and that how surpluses are absorbed and who
keeps AI's time savings matter about as much as AI itself. Model, data and an interactive version are public.

## Data and code availability

All code, data, parameter sources and the full technical report (Supplementary Appendix) are available at
<https://github.com/ethanuser/radiology>; an interactive version is at <https://ethanuser.github.io/radiology/>.

## Use of AI tools

The model code and text were drafted with the assistance of AI systems (Claude, Anthropic) from the cited sources, reviewed
externally by two further AI systems (GPT 6.2 Astra, OpenAI; Gemini 4 Neon, Google), and checked by the author, who takes
responsibility for the content.
