# Will AI Shrink the Radiology Job Market?
## A probabilistic forecast of the U.S. diagnostic-radiology workforce, 2026–2066

*For anyone considering, training in, or early in a career in diagnostic radiology. Version {{version}}, December 2026.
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
radiologist supply with an endogenous residency response.{{m('model')}} Its {{n_params}} uncertain inputs are drawn
from explicit probability distributions, correlated through three latent factors (AI progress, regulatory friction, appetite
for imaging), and propagated through {{f"{n_drawn:,}"}} simulated futures, of which the {{f"{n_sims:,}"}} not already contradicted by
events are kept (§10).{{m('uncertainty')}} Version 1.6 adds a market adjustment fitted to radiology's own job market since
1995. Version 1.8 fits the market's behavior to {{mkt['n_obs']}} measurements of that market (job listings per seeker,
radiologists' desired workload, job advertisements, hires and pay), times hospital adoption on four past imaging and health-IT
technologies, and takes the weights on AI-progress scenarios from a standing expert panel (§4.6, §4.7, §6.3).{{m('history')}}
Each input is graded
**empirical** (E), **anchored** (A: an empirical anchor plus judgment) or **subjective** (S).{{m('params')}}

**Headline results** (median with 10th–90th percentile range; indices relative to 2026):

{{headline_table()}}

*How to read the table.* **These are shares of simulated futures under this model's assumptions, not measured odds, and not
any one person's chance of unemployment.** Since v2.0 results come in two layers: the stall, trend and fast regimes
({{pct(1 - x['tai_split']['2045']['weight'])}} of futures, renormalized), where the pipeline, fees and relative pay this model
holds as its setting stay coherent, and all futures including transformative AI, where they would not and other cognitive
specialties would be disrupted too. Two things drive them. First, the transformative-AI branch: it is
{{pct(x['tai_split']['2045']['weight'])}} of futures (a {{pct(cal['regimes']['weights'][3])}} prior, the probability an expert panel gives
to rapid AI progress by 2030, less the futures already contradicted by events),
{{pct(x['tai_split']['2045']['p_over_tai'])}} of them are oversupplied
in 2045 against {{pct(x['tai_split']['2045']['p_over_other'])}} of the rest, so it supplies {{pct(x['tai_split']['2045']['share_of_oversupply_from_tai'])}}
of the 2045 oversupply; holding the risks within and outside the branch fixed, the 2045 headline for a branch weight $w$ is
about {{num(x['tai_split']['2045']['p_over_other'], 2)}} + {{num(x['tai_split']['2045']['p_over_tai'] - x['tai_split']['2045']['p_over_other'], 2)}}$\,w$.
Second, the market adjustment: "FTE demand" is demand *after* it, so in a shortage it falls as work moves away from scarce
radiologists. That is why demand is below its 2026 level in {{pct(sm[2030]['p_demand_below_today'])}} of futures in 2030, although
the underlying workload is below 2026 in only {{pct(sm[2030]['p_work_below_today_pre'])}}; the first figure mostly records today's
shortage being relieved, not a shrinking job market. The pre-adjustment rows count workload and surpluses before the
adjustment. In 2030 the pre-adjustment surplus is slightly below the headline ({{pct(sm[2030]['p_oversupply_pre'], 1)}} vs {{pct(sm[2030]['p_oversupply'], 1)}}, both rounded to {{pct(sm[2030]['p_oversupply'])}}) because by then the adjustment has shifted a median
{{pct(-x['adj']['2030']['p50'])}} of radiologist work away from radiologists, and that work has not yet returned.

**Key findings**

1. **Over the next decade today's shortage most likely eases into rough balance.** Radiologists who will practice in 2035
   have mostly already matched or started medical school, imaging keeps growing with an aging population, and the job market
   has historically corrected imbalances within a few years (§6.3). The median supply/demand ratio in 2035 is
   {{num(sm[2035]['ratio_p50'])}} (below 1 means a shortage). Meaningful oversupply (more than 10% excess radiologist capacity) has
   probability {{pct(sm[2035]['p_oversupply'])}} in 2035 and a meaningful shortage {{pct(sm[2035]['p_shortage_10'])}}; most of the
   oversupply risk sits in a "transformative AI" branch, weighted {{pct(cal['regimes']['weights'][3])}} from an expert panel's
   probability of rapid AI progress by 2030 (§4.6), and outside it the risk is
   {{pct(x['non_tai']['2035']['p_over'])}}. Much of the easing comes from the assumed market adjustment, which by 2030 has shifted a
   median {{pct(-x['adj']['2030']['p50'])}} of radiologist work to other physicians (§4.7); the
   workforce projections that see a lasting shortage leave this out.{{m('balance')}}{{m('regimes')}}
2. **Long-run risk is concentrated in very fast AI.** Median FTE demand rises {{chg(sm[2045]['demand_p50'])}} by 2045
   and {{chg(sm[2055]['demand_p50'])}} by 2055, because AI productivity absorbs much of the growth in imaging. Meaningful oversupply has
   probability {{pct(sm[2045]['p_oversupply'])}} in 2045 and {{pct(sm[2055]['p_oversupply'])}} in 2055; a slight surplus is common
   ($R>1$ in {{pct(sm[2045]['p_supply_exceeds_demand'])}} of futures in 2045) because the market adjustment absorbs moderate
   imbalances. Those figures assume surpluses are absorbed the way the history fit suggests; if the market absorbed shortages
   but not surpluses, meaningful oversupply would be {{pct(rb['structures']['shortage_only']['2045']['p_over'])}} in 2045 and
   {{pct(rb['structures']['shortage_only']['2055']['p_over'])}} in 2055. Before the market adjusts, a surplus of 10% or more arises in
   {{pct(sm[2045]['p_oversupply_pre'])}} of futures in 2045. Outside the transformative branch, meaningful oversupply is {{pct(x['non_tai']['2045']['p_over'])}} likely in 2045 and
   {{pct(x['non_tai']['2055']['p_over'])}} in 2055. With no further AI it would be {{pct(rb['structures']['no_ai']['2045']['p_over'])}} and
   {{pct(rb['structures']['no_ai']['2055']['p_over'])}}; with assistive AI but no AI-first reading,
   {{pct(rb['structures']['assistive_only']['2045']['p_over'])}} and {{pct(rb['structures']['assistive_only']['2055']['p_over'])}}.{{m('ds')}}
3. **A collapse is a tail under these assumptions, not the central case.** Demand falls below half of today's level with probability
   {{pct(sm[2045]['p_demand_below_50'])}} in 2045 and {{pct(sm[2066]['p_demand_below_50'])}} in 2066, almost entirely in
   transformative-AI worlds. Before the market adjustment pulls work back to radiologists, demand falls below half of today's in
   {{pct(x['tai_floor']['2045']['p_below50_pre'])}} of all futures in 2045 and {{pct(x['tai_floor']['2066']['p_below50_pre'])}} in 2066
   ({{pct(x['tai_floor']['2045']['p_below50_tai_pre'])}} and {{pct(x['tai_floor']['2066']['p_below50_tai_pre'])}} inside transformative AI,
   vs {{pct(x['tai_floor']['2045']['p_below50_tai'])}} and {{pct(x['tai_floor']['2066']['p_below50_tai'])}} after adjustment); AI oversight and new radiologist tasks
   also provide about {{pct(x['tai_floor']['tai_2066_ovh_nt_share'])}} of remaining 2066 work in transformative futures (§7.5).{{m('regimes')}}
4. **AI productivity is real but slow to be realized.** Median time saved per unit of imaging work is
   {{pct(x['time_saved']['2035']['p50'])}} in 2035 and {{pct(x['time_saved']['2055']['p50'])}} in 2055. AI-first or autonomous
   reading reaches a median {{pct(sm[2045]['autonomous_p50'])}} of interpretive work by 2045. For each tier of exam
   difficulty, the chain from technical capability to clinical validation, FDA authorization, liability and payment
   acceptance, and hospital adoption takes one to two decades by assumption (the lag priors in §4.3, anchored on past
   diffusion); it is an input, not a finding.{{m('aiprod')}}{{m('pipeline')}}
5. **A true Jevons paradox is unlikely under the main assumptions, but this depends on the demand channels assumed.**
   AI-induced demand (cheaper and faster reads, new applications, follow-up of AI-detected findings, scanner throughput, new
   radiologist tasks) offsets a median {{pct(jv[2045]['offset_p50'])}} of the labor AI saves by 2045 and exceeds it in only
   {{pct(jv[2045]['p_jevons'])}} of simulated futures. If AI creates three times as many new imaging uses (and twice the new
   radiologist tasks) as assumed, that rises to
   {{pct(rb['structures']['open_demand']['2045']['p_jevons'])}}.{{m('jevres')}}{{m('robust')}}
6. **What drives the forecast:** the AI-progress regime, then per-person imaging growth, then the market adjustment and the
   size of assistive-AI time savings. Most of the spread comes from inputs graded subjective.{{m('sensitivity')}}
7. **The model's signals of a surplus are pay and hiring; it does not model unemployment.** In a readout calibrated on radiology's pay history (§9.2), median pay relative to other physicians across all futures is
   {{num(lab['by_year']['2045']['pay_p50'])}} times its 2026 level in 2045 (80%: {{num(lab['by_year']['2045']['pay_p10'])}}–{{num(lab['by_year']['2045']['pay_p90'])}}), as
   today's shortage premium erodes, and a job market at least as weak as 2012–13 has probability
   {{pct(lab['by_year']['2045']['p_weak_hiring'])}} in 2045. The pay response is estimated jointly with the market history from six
   single-years of pay data, all with imbalances of a few percent, so treat pay figures as rough. A severe surplus ($R>1.25$) lasting five or more years at some point before
   2066 occurs in {{pct(x['displacement']['p_sustained_severe_surplus'])}} of futures
   ({{pct(x['displacement']['p_sustained_severe_surplus_non_tai'])}} outside the transformative branch).{{m('margins')}}
8. **Radiology's own history supports a market adjustment but shows the model's limits.** Fitted to
   {{mkt['n_obs']}} measurements of the job market from 1995 to 2025, the model reproduces nearly all of them within their stated
   errors. Refitted at 2002, 2007, 2012 and 2016 on what was known then, the version with the market adjustment forecast the later
   measurements better than accounting alone under both demand rules compared (mean log score {{num(mkt['backtest']['summary']['model'])}}
   against {{num(mkt['backtest']['summary']['noadj'])}} with long-run demand growth), but neither beat simply assuming a balanced market
   ({{num(mkt['backtest']['summary']['balanced'])}}): radiology's market has corrected itself more than the model can explain. History
   bounds the adjustment's limits only from below; the surplus-side limit is capped by the imaging non-radiologists read, which
   radiologists could take back. Removing the adjustment raises the 2045 oversupply probability to
   {{pct(rb['structures']['no_adjustment']['2045']['p_over'])}}; absorbing shortages but not surpluses, to
   {{pct(rb['structures']['shortage_only']['2045']['p_over'])}}. For three other occupations a simple average of official
   projections and trends beat the full method.{{m('history')}}{{m('backtest')}}
9. **The direction is robust; the exact numbers are not.** Under {{len(rb['priors']) - 1}} alternative prior sets (two of them
   combinations) and {{len([k for k, v in rb['structures'].items() if k != 'base' and not v['counterfactual']])}} alternative model
   structures (including weaker or no market adjustment, reads with no radiologist, automation that does not follow a difficulty
   ladder, and little or no shortage today), the 2045 oversupply probability ranges from {{pct(rb['band']['2045']['single_lo'])}} to
   {{pct(rb['band']['2045']['single_hi'])}} (main model {{pct(sm[2045]['p_oversupply'])}}); changing the AI and imaging priors together
   widens this to {{pct(rb['band']['2045']['lo'])}}–{{pct(rb['band']['2045']['hi'])}}. Combining high-efficiency assistive AI with no surplus
   absorption yields {{pct(rb['structures']['hi_assist_shortage_only']['2045']['p_over'])}} in 2045
   ({{pct(rb['structures']['hi_assist_shortage_only']['2045']['p_over_non_tai'])}} outside transformative AI). In {{later_risk_share()}} of the variants oversupply risk is
   lower in 2035 than later (before rounding; the wide-cap variant rounds to 23% in both 2035 and 2055). The largest single mover is the weight on transformative AI: with the AI Futures Project's view
   (about 60%) the 2045 figure is {{pct(rb['priors']['ai_bullish']['2045']['p_over'])}}, with mid-2025 superforecasters' (14%)
   {{pct(rb['priors']['ai_skeptic']['2045']['p_over'])}}; the website lets you set your own.{{m('robust')}}

10. **Medicare claims support the growth assumption and suggest a slower market.** Public claims for 2010–2025, added in v2.1 as
   a check, show imaging work per person growing about as fast as the model assumes
   ({{num(cl['growth']['all_ages'][0], 1)}}–{{num(cl['growth']['all_ages'][1], 1)}}%/yr for all ages against {{num(cl['growth']['model_assumes'], 1)}}%).
   Work moved between radiologists and other clinicians in the direction the model expects but by half as much or less. Refitting the
   market to the claims puts 2045 oversupply at
   {{pct(rb['structures']['claims_market']['2045']['p_over'])}}–{{pct(rb['structures']['claims_speed']['2045']['p_over'])}} instead of
   {{pct(sm[2045]['p_oversupply'])}} (§6.4).

**By career stage** (details in §9{{m('careers')}}):

{{stage_table()}}

\*Assumes a 1-year fellowship; subtract one year without it. Each cell is stall, trend and fast AI only / all futures.

---

{{anchor('question')}}
## 1. Question, scope and definitions

**Population.** U.S. radiologists: the pooled diagnostic, interventional and nuclear-medicine workforce that the supply
projection, the Medicare counts and the job-market data describe (§4.5). Supply is calibrated to the Harvey L. Neiman Health Policy Institute count of
37,482 radiologists enrolled to serve Medicare patients in 2023 [@christensen_supply], a broader definition than the AAMC's
28,618 "radiology and diagnostic radiology" physicians [@aamc_2024]. All outputs are indices relative to 2026, so the
definitional difference matters mainly through the ratio of entrants to the existing stock.

**Career timelines.** The stage table above shows when people at each stage in 2026 would typically start independent
practice: a pre-med around 2038, a first-year medical student around 2035–2036, a current R1 around 2031. The forecast
reports calendar years. Read across to your own start year.

**Definitions.**

* **FTE demand $D(t)$**: radiologist full-time equivalents needed to perform the imaging work demanded of radiologists in year
  $t$, given the AI in use and after the market adjustment (§4.7), as an index with $D(2026)=1$. It includes work that is
  currently backlogged or outsourced.
* **FTE supply $S(t)$**: practicing radiologists × FTE per head, as an index with $S(2026)=1$.
* **Supply/demand ratio $R(t)$**, in absolute FTEs. Today's market is short: $R(2026)$ ≈ {{num(mkt['main']['ratio2026']['p50'])}}
  (80%: {{num(mkt['main']['ratio2026']['p10'])}}–{{num(mkt['main']['ratio2026']['p90'])}}).{{m('baseline')}}
  **Meaningful oversupply** is $R>1.10$, a convention for a clearly noticeable surplus. For scale, the market history fit
  (§6.3) puts the 2012–13 market, when new graduates struggled to find jobs [@bluth_2014; @pfeifer_2017], at about
  {{num(lab['r_2012'])}}, so meaningful oversupply is about twice that surplus. We also report $P(R>1)$.
  **Severe oversupply** is $R>1.25$.
* **AI productivity $P(t)$**: imaging work completed per radiologist-hour relative to 2026. Time saved is $1-1/P$.
* **AI-first/autonomous share**: share of interpretive work where AI is the primary reader and the radiologist audits,
  signs off or handles escalations.

---

{{anchor('approach')}}
## 2. Forecasting approach: outside view first

We follow practices that distinguish accurate forecasters in tournaments: decompose the question, start from base rates
(the "outside view"), state explicit probabilities with wide intervals, and name the observations that should move the
forecast [@tetlock_2015; @mellers_2014; @kahneman_1993; @metaculus]. Four reference classes anchor the priors.

1. **Confident predictions that AI would displace radiologists have so far failed.** In 2016 Geoffrey Hinton said that
   people "should stop training radiologists now" [@hinton_2016]. A decade later, diagnostic-radiology programs offered a
   record 1,241 positions, 98% of them filled [@nrmp_2026], and average radiology compensation rose 6.6% in the latest
   annual survey [@doximity_2026]. The FDA lists more than 1,600 AI-enabled devices, about three-quarters in radiology
   [@fda_ai_2026], but claims data show clinical use concentrated in a handful of products [@wu_2024]. Langlotz's framing
   since 2019 has been that AI changes the work rather than replacing the worker [@langlotz_2019; @mousa_2025].
2. **The radiology labor market cycles with supply and utilization shocks.** After the mid-1990s downturn, radiology trainee
   numbers fell to a nadir of 3,080 in 1997 and then rose 84% by 2011 [@rosenkrantz_2016]. Positions kept expanding despite
   a softening job market, and the market was oversupplied by the mid-2010s [@sharafinski_2016]. In the 2015 Match only 86%
   of advanced DR positions filled and U.S. graduates took 67% of matched positions [@shi_2015]. Students respond to market
   signals within a few years [@nicholson_2002; @reeder_2022].
3. **Clinical technology diffuses only after payment and liability are resolved, and then it can diffuse quickly.**
   Mammography computer-aided detection (FDA 1998, Medicare payment 2002) was used for most U.S. screening mammograms within a
   few years, despite no measurable accuracy benefit [@lehman_2015]. Hospital EHR adoption passed 50% about four years after
   the 2009 HITECH subsidies [@adler_milstein_2017]. Autonomous diabetic-retinopathy AI took three years from FDA
   authorization (2018) to a payable CPT code [@abramoff_2018].
4. **Automation economics.** In the task framework, automation displaces labor from automated tasks, raises demand through
   productivity, and can reinstate labor through new tasks [@acemoglu_restrepo_2018; @acemoglu_restrepo_2019]. Whether
   employment rises depends on demand elasticity, which was high early in industrialization and fell as demand saturated
   [@bessen_2019]. Most of today's U.S. employment is in job specialties created after 1940 [@autor_2024]. Whether automation
   raises or lowers wages depends on whether it removes the expert or the inexpert parts of a job [@autor_thompson_2025].
   The idea that efficiency can increase total use goes back to Jevons [@jevons_1865].

**AI-progress inputs.** METR's measured task horizons for frontier models doubled about every seven months from 2019 to 2024
[@metr_2025], and faster after 2023 [@metr_2026]. AI 2027 sketches very rapid progress [@ai2027]. A survey of 2,778 AI
researchers put even odds on machines outperforming humans at every task by 2047, but on full automation of occupations only
by 2116 [@grace_2025]. Expert and superforecaster panels assign far lower probabilities to near-term transformative AI than
industry leaders do [@leap_2025; @karger_2023]. We use these sources only to weight four AI-progress regimes and to scale
when radiology capabilities arrive.{{m('uncertainty')}} None of them is a forecast about medicine.

{{anchor('approaches')}}
### 2.1 Ways to forecast a job market, and why this one

There are several ways to answer "will there be jobs?", each with a track record.

| Approach | Strength | Weakness | Evidence on accuracy |
|---|---|---|---|
| Ask a domain expert or a famous thinker | Rich context, fast | Overconfident; experts rarely beat informed generalists on long-range questions | In 20 years of tracked political and economic forecasts, specialists did no better than generalists, and "hedgehogs" with one big idea did worst [@tetlock_2005]. Hinton's 2016 call on radiology [@hinton_2016] |
| Aggregate many forecasters (superforecasters, prediction markets) | Best record on 1–2 year questions | Few long-horizon or niche questions; thin markets | Teams of trained forecasters beat individuals and intelligence analysts [@mellers_2014; @tetlock_2015]; markets aggregate dispersed information well [@arrow_2008; @metaculus]. In a 2022 tournament, superforecasters and domain experts had nearly identical overall accuracy, and both underestimated AI benchmark progress, superforecasters more so (9.7% vs 24.6% average probability on what happened); the median of all forecasts beat individuals [@fri_xpt_2025] |
| Extend the trend / reference-class base rates | Simple, hard to beat over short horizons | Misses turning points | The "outside view" corrects planning optimism [@kahneman_1993]; simple statistical methods were competitive in the M4 competition [@makridakis_2020] |
| Official projections (BLS) | Careful, occupation-level, public | Assume slow technology change | BLS projected +14% for medical transcriptionists over 2006–16; employment fell 41% [@bls_ooh_2008_mt; @bls_ooh_2018_mt] |
| Task-exposure indices | Rank which jobs are exposed | No timing, regulation or demand response | Frey & Osborne ranked transcription as highly automatable and software as not [@frey_osborne_2013]; LLM exposure estimates [@eloundou_2024] |
| Scenarios | Make tails concrete | No probabilities | AI 2027 [@ai2027] |
| Structured probabilistic model (this report) | Decomposes the question into parts with evidence; keeps every assumption explicit; outputs probabilities that can be updated | Only as good as its subjective inputs; can create false precision | Combining forecasts usually beats choosing one [@clemen_1989; @makridakis_2020]; backtests in §6.2–6.3{{m('history')}} |

We use the structured model as the main tool, but borrow from the others: base rates set the priors (§2), official
projections and trends enter the backtest baseline, radiology's own history calibrates the market adjustment (§6.3), AI
forecasts weight the regimes, and the signposts in §9.3 are designed for updating, as superforecasters do. No method has a good record at 20–40-year horizons, so the long-range probabilities
in this report should be read as structured judgment, not measurement.

---

{{anchor('evidence')}}
## 3. Recent evidence (2024–2026)

For a general overview of what AI can and cannot yet do compared with radiologists, see the review by Rajpurkar and
Lungren in the *New England Journal of Medicine* [@rajpurkar_2023] and Mousa's accessible essay on why AI has not replaced
radiologists [@mousa_2025]. This section summarizes the empirical work most relevant to the model's least certain components. Full texts of RSNA and
open-access journals were reviewed. For some Elsevier journals (including JACR), figures come from abstracts because
full-text access was blocked for automated reading.

**3.1 How much time does AI save radiologists today?**

| Study | Setting and design | Measured effect on radiologist time or report quality |
|---|---|---|
| Huang et al, 2025 [@huang_2025] | 23,960 radiographs, live deployment, 12 hospitals (prospective cohort, not randomized) | 15.5% faster documentation; no statistically significant difference in peer-reviewed accuracy in the subset checked |
| Hong et al, 2025 [@hong_2025] | 758 chest radiographs, 5 readers, reader study | Reading time 34.2 s → 19.8 s (−42%) |
| Li et al, 2026 [@li_2026] | LLM impressions trained on reports from 42 hospitals; blinded reader comparison | −0.46 min per report; AI impression rated at least as good as the original in 69% of comparisons |
| Liu et al, 2026 [@liu_2026] | 185,044 chest CT reports, 2 hospitals, retrospective | No sustained efficiency gain at one of two sites |
| Tanno et al, 2025 [@tanno_2025] | AI chest-radiograph reports vs radiologists, rated by expert panels (quality, not time) | Outpatient cases: AI report preferred or equivalent in 77.7% (94% of normal cases); clinically significant errors only in the AI report in 22.8% of cases, only in the radiologist's in 14.0%, in both in 24.8% |
| Wenderott et al, 2024 [@wenderott_2024] | Meta-analysis of real-world AI deployments | 67% of studies reported time reductions; pooled effects not significant |
| Yu et al, 2024 [@yu_2024] | 140 radiologists, 15 chest-radiograph tasks | Effects of AI assistance highly heterogeneous; erroneous AI output hurt performance |
| Lauritzen et al, 2024 [@lauritzen_2024] | Danish screening program before vs after AI | 33.5% fewer screening reads; higher cancer detection, lower recall |
| MASAI, 2023–2026 [@lang_2023; @hernstrom_2025; @gommers_2026] | 105,934 women, randomised | 44% lower screen-reading workload; 29% more cancers detected; interval cancers non-inferior (rate ratio 0.88) |

The screening savings come from replacing the second reader in European double reading, a substitution effect that does
not transfer to single-read U.S. practice; we use them only to size tier 1, not to set assistive ceilings. The evidence
supports large savings on drafting and in screening programs, modest and heterogeneous savings on
interpretation, and little measured effect at system scale so far.{{m('ai')}}

**3.2 How much work could be read autonomously?** A commercial tool could autonomously report 28% of normal posteroanterior
chest radiographs (7.8% of all) with 99.1% sensitivity for abnormal films [@plesner_2023]. With a tuned threshold, about 47%
of unremarkable films (roughly 17.5% of all chest radiographs) could be excluded at 99% sensitivity [@plesner_2024]. An
autonomous normal-chest-radiograph product has held EU CE Class IIb marking since 2022 [@oxipit_2022]. In the U.S., no
autonomous radiology read is FDA-authorized as of October 2026 [@fda_ai_2026]. Generative chest-radiograph drafting tools
received FDA Breakthrough designations in 2026, and a cleared breast-ultrasound tool generates reports under radiologist
control [@aidoc_2026; @deephealth_2026]. FDA's AI lifecycle guidance remains a draft [@fda_draft_2025]. Of FDA-authorized AI
devices, 43% had no published clinical validation and about 4% had randomized evidence [@chouffani_2024]. Liability rules
are unsettled [@mello_2024], and mock jurors judge radiologists more harshly when they miss something AI flagged
[@bernstein_2025].{{m('pipeline')}}

**3.3 Adoption.** In 2020, 33.5% of surveyed U.S. radiologists used any AI [@allen_2021]. By 2025, 75% of UK radiology
departments used AI clinically, but the Royal College of Radiologists found no overall reduction in workload. The UK
consultant shortfall was 32% [@rcr_2026]. In China, AI use was associated with *higher* burnout odds among radiologists with
high workloads [@liu_burnout_2024].

**3.4 Workforce and demand.** Average exams read per radiologist-day were flat from 2018 to 2024 (+0.6%), but the busiest
quartile read 30.6% more [@zamani_2026]. Practice turnover rose from 5.3% to 8.5% between 2013 and 2022 and followed a
U-shaped relationship with workload [@parikh_2026]. Emergency-department CT per 100 Medicare beneficiaries nearly doubled
from 2013 to 2023 even as ED visits fell [@rosenkrantz_2025]. A review of 2024 imaging research found that 49% of articles
with direct patient-care impact would increase radiologist workload and fewer than 1% would decrease it, in the judgment of
two radiologist reviewers; these are anticipated effects of published research, not measured effects of deployed tools. AI
studies had about 14 times higher odds of being judged to add work (odds ratio 14.3, 95% CI 4.2–48.2) [@kwee_2025].{{m('baseline')}}{{m('jevons')}}

**3.5 Labor-market evidence from other occupations.** In payroll data, workers aged 22–25 in the most AI-exposed occupations
saw a 16% relative employment decline after 2022, while experienced workers did not. Firms adjusted headcount rather than
pay [@canaries_2025]. Danish administrative data show near-zero effects of chatbots on earnings and hours, partly because AI
created new oversight tasks [@humlum_2025]. Field experiments find meaningful productivity gains concentrated among less
experienced workers [@brynjolfsson_2025]. Macro estimates of AI's productivity effect over a decade are modest
[@acemoglu_2025], and measured exposure is broad across occupations [@eloundou_2024]. These findings shape the model's
assumption that the first adjustment margin is new-graduate hiring rather than layoffs of incumbents.{{m('margins')}}

---

{{anchor('model')}}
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

{{anchor('baseline')}}
### 4.1 Baseline imaging demand (AI frozen at its 2026 level)

$$B(t)=\prod_{s=2027}^{t}\bigl(1+r_{\text{dem}}(s)\bigr)\bigl(1+r_{\text{util}}(s)\bigr)\bigl(1+r_{\text{cmplx}}(s)\bigr)\cdot\frac{1-a(t)}{1-a(2026)}$$

* **Demographics, $r_{\text{dem}}$.** Population growth and aging alone raise imaging 16.9%–26.9% from 2023 to 2055,
  depending on modality [@christensen_util], under Census 2023 population forecasts. CBO's 2026 outlook has markedly lower
  population growth (349 million in 2026 to 364 million in 2056) [@cbo_2026], so we center demographic growth of radiologist
  work at 0.52%/yr (A), declining after 2045.
* **Per-capita utilization, $r_{\text{util}}$.** Age-specific CT use grew 3.7–5.2%/yr in 2013–2016 and MRI 1.3–2.2%/yr, while
  nuclear medicine declined [@smith_bindman_2019]. About 93 million CTs were performed in 2023 [@smith_bindman_2025]. ED CT per
  Medicare beneficiary nearly doubled from 2013 to 2023 [@rosenkrantz_2025]. National 2018–22 claims data imply total utilization in
  2055 that is 16.9% to 26.9% above 2023 by modality from population growth and aging alone, and between 5.6% lower and 45.2%
  higher if each modality's recent per-person trend continues to 2030 (radiography and nuclear medicine falling, CT and MRI
  rising) [@christensen_util]. The Neiman Institute's 2026 update projects +17% (MRI) to +25% (CT) by 2055 and calls the
  shortage "fairly static" [@rula_2026]. We start the per-person trend at 1.2%/yr (σ 1.05) and let it converge to 0.2%/yr
  (σ 0.75) with an uncertain half-life. Demographics times per-person use then
  grows a median {{pct(val['dem_util_growth_2026_2055'][1])}} from 2026 to 2055 (80%:
  {{pct(val['dem_util_growth_2026_2055'][0])}} to {{pct(val['dem_util_growth_2026_2055'][2])}}). Each end of Christensen's
  trend range is a single modality (CT up, nuclear medicine down), so a work-weighted claims-based figure is lower than CT's;
  version 1.5 centered the trend at 0.6%/yr (σ 0.7) on that basis. The market history fit (§6.3) puts radiologist work per
  person in 2022–2026 at {{f"{mkt['main']['work_2022_2026']['p50']:.1f}"}}%/yr (80%: {{f"{mkt['main']['work_2022_2026']['p10']:.1f}"}}–{{f"{mkt['main']['work_2022_2026']['p90']:.1f}"}}),
  about {{f"{mkt['main']['work_2022_2026']['p50'] - 0.4:.1f}"}}%/yr after removing complexity growth, but that estimate is barely narrower than the
  range it started from and shares sources with the claims-based view. The center, 1.2%/yr, between the two, is a judgment
  informed by both; the spreads are 1.5 times v1.5's. A check against Medicare claims and a household survey, made after the
  model was fixed, puts past growth at {{num(cl['growth']['all_ages'][0], 1)}}–{{num(cl['growth']['all_ages'][1], 1)}}%/yr for all ages, against the
  {{num(cl['growth']['model_assumes'], 1)}}%/yr assumed here for use and work per exam together (§6.4). This remains the most
  consequential non-AI judgment (§8.1); the "imaging restraint" prior set in §8.4 is close to the claims-based trends and
  "imaging growth" to the history estimate. The input is graded subjective.
* **Work per exam, $r_{\text{cmplx}}$.** Images per cross-sectional study rose about tenfold at Mayo Clinic from 1999 to 2010
  [@mcdonald_2015]. Work per exam grows far more slowly than image counts: 0.4%/yr, decaying with a 20-year half-life.
* **Alternative diagnostics, $a(t)$.** Blood-based tests, AI-ECG and similar tools displace up to 15% of imaging (mode 4%).
* **Today's gap.** No measured national figure exists. HRSA *projects* radiology at about 90% workforce
  adequacy in 2038, and the Neiman Institute describes the shortage as "fairly static" [@rula_2026]. Pay is rising and positions
  are expanding, but per-radiologist volumes are flat on average and the strain is uneven [@zamani_2026; @parikh_2026]. In
  2022, 67% of radiologists said their practices were understaffed [@dibble_2025]. Since v1.8, $R(2026)$ comes from the market
  history fit (§6.3), drawn jointly with the adjustment: {{num(mkt['main']['ratio2026']['p50'])}} (80%:
  {{num(mkt['main']['ratio2026']['p10'])}}–{{num(mkt['main']['ratio2026']['p90'])}}). For the recent years that fit rests mainly on measured
  pay (radiologists' pay outgrew other physicians' by about 4 points a year in 2022–2025) and on the growth drivers, so it is
  model-dependent; it was {{num(mkt['noadj']['ratio2026']['p50'])}} without the adjustment. Graded anchored.

{{anchor('ai')}}
### 4.2 AI productivity: a task-based model

Following Langlotz's task-based analysis [@langlotz_2025] and the Acemoglu–Restrepo framework, radiologists' 2026 working time
is drawn from a Dirichlet distribution centered on interpretation 42%, measurement and drafting 18%, clinical synthesis and
consultation 13%, administration 15% and procedures 12%. Langlotz allocates 66.7% of time to performing and interpreting
studies, 5.5% to protocoling and 11.8% to communication. A time-motion study found 36.4% pure interpretation [@dhanoa_2013].
For each task $k$, assistive AI saves

$$\sigma_k(t)=m_k\cdot \text{cap}_k(t)\cdot \text{adopt}(t)$$

where $m_k$ is the eventual ceiling (anchored on §3.1), $\text{cap}_k$ a logistic capability curve scaled by the
AI-progress multiplier $M$, and $\text{adopt}$ the effective clinical adoption, whose clock runs faster while demand exceeds
supply (new in v1.1). For the AI-first share $\alpha(t)$, a fraction $f_{\text{sub}}$ of interpretation and drafting time is
removed. Oversight work $o(t)$ grows with AI use [@humlum_2025]. Time per unit of work relative to a no-AI world is

$$\tau(t)=s_I\bigl[(1-\alpha)(1-\sigma_I)+\alpha(1-f_{\text{sub}})\bigr]+s_D\bigl[(1-\alpha)(1-\sigma_D)+\alpha(1-f_{\text{sub}})\bigr]+\sum_{k\in\{C,A,P\}}s_k(1-\sigma_k)+o(t)$$

and AI productivity is $P(t)=\tau(2026)/\tau(t)$.

{{anchor('pipeline')}}
### 4.3 Regulation and adoption: from capability to labor substitution

Interpretive work is split into four autonomy tiers. Tier 1 is normal or negative radiographs and screening exams, ≈7% of
interpretive work after recalibration to the Danish evidence in §3.2. Tier 2 is all radiographs, screening mammography and
standardized follow-ups (≈17%). Tier 3 is complex diagnostic CT/MR/US/NM (≈47%). Tier 4 is the hardest residual work.
These tiers are this report's own construct, not a standard classification. The closest published framework, "levels of
autonomous radiology" [@ghuwalewala_2022], grades *how much* of a read AI performs (from assistance to fully autonomous
reporting); our tiers instead group *which exams* could plausibly become autonomous first, ordered by current evidence (normal
chest radiographs and screening exams first, §3.2). The ordering is an assumption, tested by the "tiers in any order" structure
in §8.4. AI-first reading of screening mammograms also needs a change to the Mammography Quality Standards Act rules on interpreting
physicians, not just an FDA device authorization, so the archived FDA prediction (§10.1) refers to chest radiographs only.

**Tier-1 timing (v2.0).** An autonomous normal-chest-radiograph product has held European marking since 2022 [@oxipit_2022], yet
no autonomous radiology read is FDA-authorized four years later [@fda_ai_2026]. v2.0 dates tier-1 capability to 2022–2023 and gives
the validation, FDA and payment lags heavier tails (lognormal spreads 0.6, 0.8 and 0.9; they were 0.4, 0.5 and 0.6), so that
conditioning on that non-event keeps {{pct(n_sims / n_drawn)}} of the simulated futures. v1.9 dated capability to 2025 instead, so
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
[@gommers_2026], and on the scarcity of prospective validation [@chouffani_2024]. FDA lags are anchored on the absence of any
U.S. autonomous radiology authorization so far and on the IDx-DR precedent [@fda_ai_2026; @abramoff_2018]. Liability and
payment lags are anchored on CPT 92229 for autonomous retinal AI, CPT 75577 for AI coronary plaque analysis
[@cms_pfs_2026], and liability research [@mello_2024; @bernstein_2025]. All lags load on a common regulatory-friction factor.

**Hospital adoption after readiness is fitted to four precedents** (`model/diffusion.py`, `data/diffusion.csv`), each timed from
the date it was permitted and paid for, which is what "ready" means here:

{{adoption_md()}}

The fitted lognormal across the four (median {{f"{cal['adoption']['ahalf_median']:.1f}"}} years to half of eventual uptake, the geometric mean of the four; 80%:
{{f"{cal['adoption']['ahalf_median'] * 2.718281828 ** (-1.2816 * cal['adoption']['ahalf_sigma']):.1f}"}}–{{f"{cal['adoption']['ahalf_median'] * 2.718281828 ** (1.2816 * cal['adoption']['ahalf_sigma']):.1f}"}},
the spread across them widened for the small sample), replaces v1.7's judgment of 5.5 years. The two software precedents (CAD,
EHRs) and tomosynthesis took 3–4 years; digital mammography, which meant replacing film machines, took about 7. AI-first reading
is software, but unlike these it takes billable work away from the radiologists who would adopt it; that conflict is meant to be
resolved in the payment and liability stage, before this clock starts, and if it is not, adoption would be slower than fitted.

{{anchor('jevons')}}
### 4.4 Jevons and rebound effects

| Channel | Specification | Evidence |
|---|---|---|
| Cheaper interpretation (price) | $(1-\Delta p)^{\varepsilon}-1$; professional share ≈20%, pass-through ≈40%, elasticity ≈−0.2 | [@pc_share; @manning_1987; @aron_dine_2013; @brot_goldberg_2017] |
| Faster turnaround & availability | access × time saved | [@larson_2011] |
| Scanner throughput / latent demand | latent demand (2–12%) released as AI-accelerated acquisition frees capacity | [@johnson_2023; @asrt_2025] |
| New applications & screening | lognormal, median 18% of baseline work by 2066 × radiologist intensity 0.4–1.0 | [@kwee_2025; @bandi_2024; @lee_2026; @cms_pfs_2026] |
| Incidental findings & follow-up | up to 8% at full AI-detection deployment | [@hernstrom_2025; @eisemann_2025] |
| New radiologist tasks (reinstatement) | up to 12% of baseline work in each year (it grows with baseline demand) | [@acemoglu_restrepo_2019; @autor_2024] |
| AI utilization management (−) | up to 8% | [@langlotz_2025; @trustees_2026] |
| Scope shift to non-radiologists (−) | up to 10% | subjective |

Exam-generating channels pass through a smooth minimum with capacity: $G=G_{\text{pot}}(1+(G_{\text{pot}}/K)^4)^{-1/4}$. FTE
demand is

$$D(t)=B(t)\,\frac{1+J(t)}{1+J(2026)}\,\frac{\tau(t)}{\tau(2026)}+B(t)\bigl[N(t)-N(2026)\bigr]$$

Labor saved is $L=B(1-\tau/\tau_0)$, induced demand is $I=D-B\,\tau/\tau_0$, and the offset ratio is $I/L$. A *true Jevons
paradox* is $I>L$, equivalently $D>B$. The identity $D=B-L+I$ is unit-tested.

{{anchor('supply')}}
### 4.5 Radiologist supply

A cohort model tracks practicing radiologists by years in practice. The workforce is the one the supply projection, the Medicare
counts and the job-market data describe: diagnostic, interventional and nuclear-medicine radiologists together. Exit hazard rises to
retirement levels late in a career and is scaled by a multiplier, U(0.95, 1.25). With flat positions, multipliers of 1.0 and 1.2 reproduce the published
supply projections under blended 2014–23 attrition (+25.7% by 2055) and post-COVID attrition (+20.9%); the range is centered
between them, nearer the post-COVID case. Measured attrition rose from 1.1% (2014) to 2.0% (2019) and 2.5% (2022)
[@christensen_supply; @rula_2026]. Practice turnover has also roughly doubled [@parikh_2026].

**Age structure and exits (v2.0).** The 2023 age structure and the exit hazard are fitted jointly (`model/supply_fit.py`) to
measured headcount growth in 1995–2011 [@rosenkrantz_2016] and 2010–2022 [@malhotra_2026], measured exit rates in 2014, 2019 and
2022 [@rula_2026], Christensen et al's career length (34.2–35.7 years) and their flat-positions projection (+25.7% by 2055), which
embeds their measured age distribution [@christensen_supply]. Entry before 1995 may ramp up, since radiology grew rapidly from the
1960s; through v1.9 it was flat, and the model's own machinery then implied no headcount growth in 1995–2011 against a measured
+39% (§6.3).

**Entrants (v2.0).** New radiologists in year $t$ are the filled DR positions of the year $t-6$ Match, one for one, plus filled
integrated-IR and nuclear-medicine positions ({{irnm2024}} in 2024, held at that level; they do not respond to the DR market), so the
two streams add up to Christensen et al's 1,378 filled positions in 2024. Integrated-IR positions continued growing after 2024 (reaching about 238 in the 2026 Match), so §8.4 adds an `ir_growth` sensitivity where IR and nuclear-medicine entrants step up and grow with the DR trend rather than staying flat. Through v1.9 DR positions were instead scaled by a fitted
factor of 1.20. That factor was close to the pooled-to-DR ratio of filled positions (1,378 / 1,150 = 1.20), so v1.9 behaved like
this pooled workforce, but it moved IR and NM positions in lockstep with DR and amplified every change in DR matches by 1.2. (The
v1.9 sensitivity with one entrant per DR position kept IR and NM radiologists in the stock while removing their entrants, so it was
not a consistent alternative.) Positions start at 1,241 [@nrmp_2026],
follow a trend (1.5%/yr, σ 0.8, capped at 1.8× by GME funding; positions grew about 1.9%/yr in 2010–2025 [@malhotra_2026]), and
respond to a market signal $x=\ln(D/S)$ averaged over three years and observed with a 1–3-year lag, clipped to [−0.7, 0.4]:

$$\text{positions}^{*}=\text{trend}\cdot e^{\gamma' x},\quad \gamma'=\gamma \text{ if } x<0 \text{ (surplus) else } 0.3\gamma,\qquad \tilde p=\text{positions}_t(1+g),\quad \text{positions}_{t+1}=\tilde p+0.35(\text{positions}^{*}-\tilde p)$$

$$\text{fill}=\text{clip}\bigl(0.98\,e^{\kappa_f\min(x,0)}-\text{fear}\cdot\text{visibility}_{AI},\ 0.40,\ 0.99\bigr)$$

Programs cut positions faster in a surplus than they add them in a shortage (GME caps). The trend accrues only while the market
is not in surplus, so programs stop expanding during a glut; each year positions grow with that trend and then close 35% of the remaining gap to the market-adjusted target.

{{anchor('uncertainty')}}
### 4.6 Uncertainty, correlation, regimes and the shortage feedback

Inputs are drawn through a structured Gaussian copula with three factors: AI progress, regulatory friction and appetite for
imaging. This preserves every marginal while inducing the intended correlations, which are tested: faster AI means earlier
capability *and* higher task ceilings *and* more new applications *and* more throughput. The AI factor selects a regime:

| Regime | Weight | Timeline multiplier $M$ | Interpretation |
|---|---|---|---|
| Stall | {{pct(cal['regimes']['weights'][0])}} | 1.6–3.0 | radiology AI arrives 1.6–3× later than trend |
| Trend | {{pct(cal['regimes']['weights'][1])}} | lognormal, median 1 | current pace continues |
| Fast | {{pct(cal['regimes']['weights'][2])}} | 0.40–0.65 | roughly 2× faster |
| Transformative | {{pct(cal['regimes']['weights'][3])}} | 0.25–0.45 + lifted ceilings | AI eventually does nearly all radiologist cognitive work; institutional lags for tiers 2–4 shrink 40%; robotics still lags |

**Where the weights come from (since v1.8).** The Forecasting Research Institute's Longitudinal Expert AI Panel asks a standing
panel of computer scientists, industry researchers, economists and policy experts, alongside superforecasters, how likely slow,
moderate and rapid AI progress are by the end of 2030 [@leap_2026]. "Rapid" means AI better than any human software engineer,
compressing years of research into days and developing new cures: at least as capable as this model's transformative branch.
In the February–March 2026 wave, experts and superforecasters gave slow, moderate and rapid progress
{{pct(cal['regimes']['panel']['slow'])}}, {{pct(cal['regimes']['panel']['moderate'])}} and {{pct(cal['regimes']['panel']['rapid'])}} on average
(`data/ai_forecasts.csv`). Slow maps to stall, rapid to transformative, and moderate is split 55:18 between trend and fast, the
ratio v1.7 used (a judgment; the panel does not split it). The weights were 15/55/18/12 by judgment through v1.7, so both tails
are now heavier. Two outside views bracket them in §8.4: the panel's superforecasters in mid-2025 (rapid 14%) and the AI Futures
Project, whose August 2026 model puts superhuman AI researchers at a median of late 2028 [@aifutures_2026], about 60% by 2031.

**Shortage feedback (new in v1.1).** Version 1.0 assumed adoption speed was independent of the shortage. Now the model solves
in two passes. Pass 1 computes the shortage path $\ln(D/S)$. Pass 2 runs the assistive and autonomous adoption clocks faster
by $1+\kappa_a\max(0,\ln(D/S))$ with $\kappa_a\sim U(0,4)$ (subjective), so a 7% shortage speeds adoption by up to 28%. This is one
fixed-point iteration of the coupled system.

{{anchor('market')}}
### 4.7 Market adjustment (added in v1.6, fitted to measured data in v1.8)

Radiology's job market has repeatedly corrected shortages and surpluses within a few years, faster than the training pipeline
allows (§6.3). The model represents this with a bounded adjustment of the work that flows to radiologists. Each year a share
$\lambda$ of the remaining imbalance closes, until the cumulative shift reaches a limit: $b_{\text{down}}$ when work moves away
from radiologists in a shortage, $b_{\text{up}}$ when it moves to them in a surplus:

$$A(t)=\operatorname{clip}\bigl(A(t-1)+\lambda\ln R(t-1),\,-b_{\text{down}},\,b_{\text{up}}\bigr),\qquad D(t)=D^{*}(t)\,e^{A(t)-A(2026)}$$

where $D^{*}$ is demand from §4.1–4.4. $A$ counts from 1995, the start of the fitted history, and the forecast continues from
its fitted 2026 value, so demand in 2026 is as observed and the limits bound the total shift since 1995 (median 2026 state
{{f"{x['adj_limit']['adj0_p50']:+.2f}"}}: slightly more work with radiologists than in 1995, left over from the 2008–2015 surplus).
Because the adjustment multiplies demand by $e^{A}$, the limits are in log units: the median surplus-side limit of
{{num(x['adj_limit']['up_log'])}} lets radiologists' work rise by up to {{pct(x['adj_limit']['up'])}}, and the median shortage-side
limit of {{num(x['adj_limit']['down_log'])}} lets it fall by up to {{pct(x['adj_limit']['down'])}}.

**What the adjustment is, and where it overlaps other channels (v2.0.1).** $A(t)$ is fitted to 1995–2025, when gains in work
per radiologist (PACS, voice recognition, teleradiology) enter the history as their own driver (§6.3), so $A$ is the residual
movement of work between radiologists and others, not faster adoption of labor-saving tools. AI enters the forecast through
separate channels: assistive time savings (§4.2), AI-supported reads shifting to non-radiologists, and new radiologist tasks
(§4.4). Arithmetically each enters demand once, $D = (W\,\tau/\tau_0 + B\,\Delta NT)\,e^{A-A(2026)}$, but conceptually two can overlap
with $A$. On the shortage side, a shortage also speeds AI adoption (§4.6); switching that off moves the 2045 oversupply
probability to {{pct(rb['structures']['no_shortage_ai']['2045']['p_over'])}} (main model {{pct(sm[2045]['p_oversupply'])}}), which
bounds the overlap. On the surplus side, the historical ways radiologists absorbed a surplus, taking on new services and taking back
reads from other clinicians, are also what the forecast's new-task and new-use channels and the reverse of the scope shift
represent, so a surplus may be absorbed partly twice. The limits cap the combined effect but do not remove that overlap; the two
stricter surplus rules below bound it.

**Why the fitted surplus side stays in the main model.** One external review argued that today's referrers, who control imaging,
would rarely return work to radiologists in a surplus, so surplus absorption should be near zero by assumption. The surplus side is
what the 1995–2025 measurements estimate (§6.3), so v2.0 keeps the fit as the main model and reports two stricter rules next to every
headline: no work returns at all ({{pct(rb['structures']['shortage_only']['2045']['p_over'])}} oversupplied in 2045) and work returns
only up to 10% above today's level ({{pct(rb['structures']['surplus_cap10']['2045']['p_over'])}}).

**Where the numbers come from.** Each future draws one row of the posterior sample from the history fit (§6.3): the speed, both
limits, today's balance and today's adjustment state together, so their correlations are kept. History shows that the adjustment
exists and how fast it works (λ ≈ {{num(mkt['main']['lam']['p50'])}} per year, 80%: {{num(mkt['main']['lam']['p10'])}}–{{num(mkt['main']['lam']['p90'])}}),
but it bounds the limits only from below, at about 0.1, because past imbalances rarely reached them: the surplus-side limit binds
at some point in only {{pct(mkt['main']['share_limit_binds']['up'])}} of fitted histories. As a result, the posterior intervals in §6.3
for $b_{\text{down}}$ (`{{num(mkt['main']['b']['p10'])}}–{{num(mkt['main']['b']['p90'])}}`) essentially reproduce its Uniform(0, 0.5) prior and those
for $b_{\text{up}}$ (`{{num(mkt['main']['b_up']['p10'])}}–{{num(mkt['main']['b_up']['p90'])}}`) sit near its Uniform(0, 0.41) prior midpoint: data identify $\lambda$ and a ~0.10 floor, not the upper ceiling. Their upper ends come from physical
reasoning. In a surplus radiologists can take back at most the imaging that non-radiologists read. In Medicare, non-radiologists
performed 27% of noninvasive diagnostic imaging in 1993 and 33% in 1999, about half as much as radiologists [@maitino_2003], so
radiologists' work could rise by at most about 50% ($\ln 1.5=0.41$) even if every such study moved to them; that is the cap on
$b_{\text{up}}$. Notice, however, that non-radiologist Medicare imaging is heavily concentrated in specialty-owned modalities (echocardiography, OB/GYN ultrasound, bedside point-of-care ultrasound and office orthopedic radiography) that referrers are unlikely to surrender in a surplus; that is why `shortage_only` and `surplus_cap10` are reported alongside the main fit. The shortage-side cap of 0.5 is a judgment. In a shortage, other physicians take more of the work and
radiologists work faster, as in 1998–2005 [@levin_2011; @sunshine_meghea_2006]; in a surplus the model assumes the reverse, and
the evidence for that side rests mostly on the 2013–2018 recovery.

**What the headline measures.** Beyond the limits, imbalances persist until residency positions and entry respond, so
supply ÷ demand after adjustment measures imbalance the market could not absorb. The headline table therefore also reports the
chance of a 10%+ gap before the adjustment, which is the work that would have to shift to radiologists, or AI uptake that would
have to slow, to avoid a surplus. The Jevons accounting (§4.4) refers to demand before adjustment ($D^{*}=B-L+I$). Structures in
§8.4 remove the adjustment, stop it absorbing surpluses, cap both limits at 0.15, set them at their caps, or restart it from zero
in 2026 (v1.7's design).

---

{{anchor('params')}}
## 5. Parameters and evidence

The model has {{n_params}} sampled parameters plus the task-share Dirichlet: {{ev_n('Empirical')}} graded E,
{{ev_n('Anchored')}} graded A and {{ev_n('Subjective')}} graded S. The empirical backbone sits mostly in **fixed calibration
targets**: the 2023 workforce, career length, attrition, the flat-residency supply projection, 2026 positions and fill rate,
and the demographic projection. The full table is in [Appendix A](#appendix-a). What is *not* well supported by data: the
speed of general AI progress, the ceilings on AI time savings for non-interpretive tasks, the size of AI-enabled new
applications, and regulatory and liability lags for autonomous reading. These are the parameters the sensitivity analysis
flags.{{m('sensitivity')}}

---

{{anchor('validation')}}
## 6. Calibration and validation

### 6.1 Calibration checks

| Check | Model | Reference |
|---|---|---|
| Supply growth 2023→2055, flat residency (calibration target, matched by construction) | {{chg(val['supply_flat_2055_vs_2023'], 1)}} | +25.7% [@christensen_supply] |
| Supply growth 2023→2055, flat residency, attrition multiplier 1.2 (calibration end-point, not independent) | {{chg(val['supply_flat_2055_high_attrition'], 1)}} | +20.9% with post-COVID attrition [@rula_2026] |
| Matched to the Neiman update: demographics-only demand, post-COVID attrition, flat positions, no AI, no market adjustment: supply ÷ demand (consistency check) | median {{num(val['neiman_matched_ratio_p50']['2035'])}} (2035), {{num(val['neiman_matched_ratio_p50']['2045'])}} (2045), {{num(val['neiman_matched_ratio_p50']['2055'])}} (2055) | shortage "fairly static" if no action is taken [@rula_2026] |
| Same, but with this model's per-person and complexity growth and blended attrition (accounting only) | median {{num(val['noai_flat_ratio_p50']['2035'])}} (2035), {{num(val['noai_flat_ratio_p50']['2045'])}} (2045), {{num(val['noai_flat_ratio_p50']['2055'])}} (2055) | shortage "fairly static" if no action is taken [@rula_2026] |
| Mean career length | {{num(val['mean_career_years'], 1)}} years | 34.2–35.7 years |
| Aggregate attrition, 2023 | {{pct(val['attrition_2023'], 1)}}/yr at multiplier 1.0 (the hazard fitted in §4.5) | 1.1% (2014) rising to 2.5% (2022) [@rula_2026] |
| Demographic growth of imaging work, 2026→2055 | {{pct(val['demographic_growth_2026_2055_p50'], 1)}} | +16.9% to +26.9% for 2023→2055 with higher Census population [@christensen_util] |
| Realized AI time savings by 2031 | median {{pct(val['realized_time_saved_2031_p50'], 1)}} (P90 {{pct(val['realized_time_saved_2031_p90'])}}) | Langlotz: 33% (14%–49%), an "upper end" potential if all applications are adopted [@langlotz_2025] |
| Demographics × per-person imaging use, 2026→2055 | median {{pct(val['dem_util_growth_2026_2055'][1])}} (80%: {{pct(val['dem_util_growth_2026_2055'][0])}} to {{pct(val['dem_util_growth_2026_2055'][2])}}) | 2023→2055 across modalities: +16.9% to +26.9% (demographics only), −5.6% to +45.2% (recent trends to 2030) [@christensen_util]; +17% to +25% [@rula_2026] |
| Baseline radiologist work 2026→2055, no further AI | {{chg(1 + val['baseline_no_ai_2055_p50'])}} median | Exam projections above plus work per exam (complexity); no direct benchmark |

Matched to the Neiman update's assumptions, the model gives a roughly static shortage, as they do. With this model's own
per-person and complexity growth, the no-AI shortage instead deepens slowly; the gap is entirely those demand assumptions.

The starting point is reconstructed from radiology's job-market history in §6.3, which replaces the rough back-cast of v1.5.

The near-term AI effect is below Langlotz's potential because the model adds documented diffusion, validation and payment
lags. It sits within the range of measured real-world effects in §3.1. Unit tests check the calibrations, the exact Jevons
identity, copula marginals and correlation signs, regime weights, the shortage feedback, the alternative structures, and that
every reference has a link (links were checked by hand, not by the tests).

{{anchor('backtest')}}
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
  disagreement sets the baseline uncertainty [@clemen_1989].
* *AI layer*, with the same structure as the main model: a share of work exposed to automation (mapped from Frey & Osborne's
  2013 automation probabilities [@frey_osborne_2013], the standard estimate in 2016), a capability S-curve timed by the
  **same AI-regime mixture** as the main model, an adoption lag, and a demand rebound set by the occupation's demand elasticity
  (high for software, middle for translation, low for transcription).
* Employment data come from the BLS *Occupational Outlook Handbook* (2008, 2018 and 2026 editions) [@bls_ooh_2010_sw;
  @bls_ooh_2018_sw; @bls_ooh_2026_sw; @bls_ooh_2008_tr; @bls_ooh_2018_tr; @bls_ooh_2026_tr; @bls_ooh_2008_mt;
  @bls_ooh_2018_mt; @bls_ooh_2026_mt].

![Figure 13. Backtest: forecasts from 2016 base-year data (published in 2017) vs outcomes in 2025 for three automation-exposed occupations.](figures/fig13_backtest.svg)

{{backtest_md()}}

**Results.** All three occupations fell inside the method's 80% intervals (coverage {{pct(bt['coverage80'])}}), which is weak
evidence: three independent, perfectly calibrated 80% intervals would all contain the outcome about half the time (0.8³ = 51%). The mean
absolute log error was {{num(bt['mae_log']['model'])}} for the full method, {{num(bt['mae_log']['bls'])}} for BLS,
{{num(bt['mae_log']['trend'])}} for trend extrapolation, and **{{num(bt['mae_log']['combo'])}} for the BLS-plus-trend combination
alone**. On average forecast combination did the work. Per occupation, the AI layer helped for translators (log error
{{num(abs(bt['occupations'][1]['err_model']))}} vs {{num(abs(bt['occupations'][1]['err_combo']))}}), tied for software developers,
and hurt badly for medical transcription, where it over-predicted the
decline in medical transcription (median {{num(bt['occupations'][2]['q']['p50'])}} vs {{num(bt['occupations'][2]['actual'])}};
combination alone {{num(bt['occupations'][2]['combo'])}}), plausibly because speech recognition moved much of the work to editing
drafts rather than eliminating it [@bls_ooh_2018_mt], a rebound the "low elasticity" class understated. Translation growth was
over-predicted by every method that used the strong prior trend.

**Limits.** Three cases cannot establish forecasting skill or calibration at a 40-year horizon. The 2016 inputs were selected
in 2026, and the capability timing for each occupation (for example, neural translation reaching production quality around
2022) is a judgment that may carry hindsight even though it was fixed before scoring. Wide intervals make coverage easy. What
the backtest does support is narrower: combining forecasts helps, and a generic AI-exposure layer can mislead. Forecasts
recorded before outcomes are known would make a stronger test; §10.1 begins that.

{{anchor('history')}}
### 6.3 Radiology's own history, 1995–2026

The occupation backtest asks whether the *method* forecasts employment; it cannot test this model's supply and demand
machinery. Radiology's own record can. Its job market went from surplus in the mid-1990s to a deep shortage around 2000, back to
balance by 2003–2005, to a surplus for new graduates in 2012–2013, and to today's shortage. Version 1.8 fits that history to the
numbers measured at the time, rather than to bands coded by judgment as in v1.6–v1.7, and tests the fitted model by forecasting
from four past start years. Code: `model/market_fit.py`; data: `data/market_indicators.csv`, where every row states its source
and how it was read.

**The measurements.** {{mkt['n_obs']}} numbers in five series, each linked to the unobserved imbalance
$x=\ln(\text{demand}\div\text{supply})$ by one equation with a stated error:

{{market_data_md()}}

* *Job listings per job seeker* at the ACR's placement service is a vacancy-to-seeker ratio. On a Beveridge curve, with vacancies
  $V$ and seekers $U$ as shares of the workforce, $V-U=x$ and $VU=f^2$ (constant matching efficiency), so
  $\ln(V/U)=2\,\text{asinh}(x/2f)$, where $f$ is the share of positions open (and of radiologists looking) when the market is
  balanced. The ratio tracked total jobs available (correlation 0.76) and radiologists' relative income in
  1990–1998 [@sunshine_2002].
* *Desired workload*: ACR surveys asked how much more or less work radiologists wanted if their income moved in proportion. The
  answers, +0.1% in 2003 and +3% in 2007 [@meghea_2005; @soni_2010], measure the imbalance directly in FTE units. They fix the
  scale of the other series, and with it $f$.
* *Job advertisements* in AJR and Radiology are proportional to vacancies. Only 1998–2002 are used: afterwards print advertising
  moved online and the academic share of advertisements rose, so the index drifts for reasons unrelated to the market.
* *Hires per graduate* from the ACR workforce surveys: a graduate's chance of finding a job rises with tightness with an
  elasticity of about 0.5, the standard estimate for matching functions [@petrongolo_2001].
* *Relative pay growth* in single years with a stated comparison group. The same response β drives the pay readout (§9.2).

*Drivers.* Supply ÷ demand follows the main model's accounting. It rises with growth in practicing radiologists and in the work
each can do, and falls with demographics and with radiologist work per person. Each era's growth rate starts from a range set
from published series and is estimated with everything else. Productivity is split at 2003/2004, where the sources measured it:
work per hour rose about 15% in 2000–2003 alone, which is how the 2000 shortage eased [@sunshine_meghea_2006], and about 2.4%/yr
afterwards [@bhargavan_2009].

{{history_drivers_md()}}

**Fit.** Ensemble Markov chain Monte Carlo [@goodman_weare_2010] over 27 unknowns: the 1995 balance, the adjustment speed and
both limits, $f$, two measurement intercepts, β and 19 driver rates. The sampler mixes slowly (acceptance about
{{pct(mkt['main']['acc'])}}), so {{mkt['main']['ensembles']}} independently started ensembles of 120 walkers each run
{{f"{mkt['main']['steps']:,}"}} steps and discard the first {{f"{mkt['main']['burn']:,}"}}. Convergence is checked by rank-normalized split
$\hat R$ across the ensembles for every quantity the forecast draws, including the surplus-side limit and today's balance and
adjustment state: at most {{num(max(cal['market']['rhat'].values()), 3)}} (1.01 is the usual threshold). The Monte Carlo error of
each posterior median, from the spread of the ensembles' medians, is at most {{num(max(cal['market']['mcse'].values()), 3)}}.
(Releases before this one used a few thousand steps and a diagnostic that compared walkers within one ensemble; longer runs
moved the posterior median speed from about 0.23 to {{num(mkt['main']['lam']['p50'])}}.)

{{market_fit_md()}}

![Figure 15. Supply ÷ demand, 1995–2026, fitted to measured indicators (median and 80% range), with and without the market adjustment. Markers convert each measurement to supply ÷ demand with the fitted measurement equations.](figures/fig15_history.svg)

* **The fit reproduces most measurements within their stated errors.** Of {{mkt['main']['fit_check']['points']}} point
  measurements, {{mkt['main']['fit_check']['within1']}} lie within one standard error of the fit and {{mkt['main']['fit_check']['within2']}}
  within two; {{mkt['main']['fit_check']['bounds_ok']}} of {{mkt['main']['fit_check']['bounds']}} bounds are respected to within one
  standard error. The misses are in the speed of the 1998–2000 swing: job advertisements
  ({{mkt['main']['fit_check']['by_series']['job_ads']['within1']}} of {{mkt['main']['fit_check']['by_series']['job_ads']['n']}} within one
  standard error) and listings per seeker in 2000, because growth rates held constant within eras cannot turn as sharply as the
  market did.
* **The scale is pinned by the workload surveys.** At balance about {{pct(mkt['main']['f']['p50'])}} of positions are open and as
  many radiologists are looking. On that scale the fitted shortage in 2000 was about
  {{pct(1 - mkt['main']['bands']['p50'][2000 - 1995])}} and the 1995 surplus about {{pct(mkt['main']['bands']['p50'][0] - 1)}} (medians).
* **The adjustment is not identified by the in-sample fit alone.** With no adjustment, the fitted history matches the data almost
  as well, because the driver rates absorb the difference, and above roughly 0.10 the posteriors of both $b_{\text{down}}$ and $b_{\text{up}}$ essentially reflect their uniform priors (§4.7). The case for the adjustment comes from forecasting (below).
* **Today's balance:** {{num(mkt['main']['ratio2026']['p50'])}} (80%: {{num(mkt['main']['ratio2026']['p10'])}}–{{num(mkt['main']['ratio2026']['p90'])}}),
  resting for the recent years mainly on measured pay and on work per person growing about
  {{f"{mkt['main']['work_2022_2026']['p50']:.1f}"}}%/yr in 2022–2026.

**Forecasting from past start years.** From 2002, 2007, 2012 and 2016 the whole model is refitted on the measurements that had
been *published* by then (each measurement is dated by the earliest source reporting it, so, for example, a 2005 paper's statement
about the 1997 market is not used from 2002), and the method's rules forecast what came next: growth in work per person and in
capacity per radiologist projected from the past, demographics and headcount from their fitted rates over the five years before the
start year (what a forecaster could have projected), and the adjustment continued. The driver ranges themselves come from series
published later, a remaining source of hindsight. The fits use {{bt_known()}} measurements from the four start years, and the
scores cover {{mkt['backtest']['unique_targets']}} distinct later measurements. Three demand rules are tried, because
v1.6 found that extrapolating recent trends was the main failure: the last five years' trend (v1.6's rule), the average since
1995, and halfway between. Each later measurement within 16 years is scored by its log predictive density (higher is better).
Two naive forecasts use the same measurement equations: persistence (supply ÷ demand drifts from its last state at the
historical rate) and always balanced (near 1, with the historical spread). Numbers of scored measurements are in parentheses.

{{backtest_scores_md()}}

![Figure 16. Mean log score of later measurements for forecasts made from each start year (dots) and on average (bars).](figures/fig16_past_forecasts.svg)

1. **The market adjustment helps.** Under every demand rule it beats accounting alone: by {{num(mkt['backtest']['summary']['model'] - mkt['backtest']['summary']['noadj'], 1)}}
   per measurement on average, in {{pct(mkt['backtest']['paired']['model_vs_noadj']['share_better'])}} of paired comparisons, and from
   {{(lambda k: 'every start year' if k == 4 else f'{k} of the four start years')(len([o for o in mkt['backtest']['by_origin'] if mkt['backtest']['by_origin'][o]['model'] > mkt['backtest']['by_origin'][o]['noadj']]))}}.
2. **On average nothing structural beats the naive forecasts, but the average leans on 2002.** Averaged over start years,
   assuming a balanced market scores best and persistence second. The 2002 refit could use only {{mkt['backtest']['n_known']['2002']}}
   measurements published by then and is scored on {{mkt['backtest']['n_obs']['2002']}} later ones, the most of any start year; from
   {{" and ".join([o for o in mkt['backtest']['by_origin'] if mkt['backtest']['by_origin'][o]['model'] > max(mkt['backtest']['by_origin'][o]['balanced'], mkt['backtest']['by_origin'][o]['persistence'])])}}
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

{{history_supply_md()}}

The fit cannot meet every row: the 1995–2011 count comes from the Area Health Resources Files and the later counts and exit rates from
Medicare enrollment, and no single entry history and hazard reproduce both the +39% of 1995–2011 and the +12% of 2010–2022. It
balances them, matches the flat-positions projection, and replaces a machinery that implied no growth at all before 2011.

**What the history sets in the forecast:** the adjustment's speed and limits, today's balance and today's adjustment state (§4.7),
drawn jointly; and the pay response (§9.2). Per-person imaging growth (§4.1) remains a judgment informed by it.

**Limits.** {{mkt['n_obs']}} numbers from five instruments with different coverage, most of them from one professional society.
The measurement equations are standard but simplified: the placement service at one annual meeting stands in for the national
vacancy-to-seeker ratio, and the hires series has its own intercept. The driver ranges were set in 2026 with the outcomes known.
The adjustment's limits were learned from imbalances of about ±15%, so applying them to AI-driven shifts several times larger is
an extrapolation, which is why the physical cap and the alternative structures in §8.4 matter.

### 6.4 Check against Medicare claims, 2010–2025

The two inputs above that matter most outside AI, imaging growth and the market's ability to absorb a surplus, rested on judgment
and on a 1990s study. Public claims now allow a direct check. We used Medicare's yearly procedure summaries, which total every
Part B fee-for-service imaging claim from 2010 to 2025 [@cms_psps] (about 231 million rows, read in full), valued each year's reads at 2025 work RVUs, and divided by enrollment [@cms_enrollment]. The
main model is unchanged by this section; the claims enter as alternatives in §8.4.

![Figure 18. (A) Radiologist work per Medicare fee-for-service beneficiary at fixed 2025 work RVUs, by modality. *All imaging is also adjusted for the changing ages of beneficiaries. (B) Cumulative shift of imaging work toward radiologists: measured in claims with the mix of exams held fixed (bar: by exam code to by modality), and in the fitted market history before and after adding the claims (median, 80% range).](figures/fig18_claims.svg)

**Imaging growth: the assumed rate holds up.** Radiologists' imaging work per beneficiary grew
{{num(cl['growth']['medicare'], 1)}}%/yr from 2013 to 2025 after adjusting for age, at the same pace before 2019
({{num(cl['growth']['medicare_2013_19'], 1)}}%) and after ({{num(cl['growth']['medicare_2019_25'], 1)}}%), led by CT
({{num(clm['CT']['growth'], 1)}}%), mammography ({{num(clm['Mammography']['growth'], 1)}}%, largely tomosynthesis) and MRI
({{num(clm['MRI']['growth'], 1)}}%); radiography fell {{num(-clm['Radiography/fluoro']['growth'], 1)}}% a year. Medicare Advantage
enrollees' imaging grew at least as fast in 2019–2023 (CT {{num(cl['advantage']['CT']['advantage'], 1)}}% against
{{num(cl['advantage']['CT']['ffs'], 1)}}%) [@cms_ma_physician], so healthier people leaving fee-for-service does not explain the rise.
This does not support the view that imaging use is declining [@cutler_2026], at least for work done by radiologists in Medicare.

Medicare covers about {{pct(cl['growth']['share_65'])}} of outpatient imaging work, and use grew more slowly under 65. The Medical
Expenditure Panel Survey [@meps] covers all ages, but its 2018 redesign makes its trend ambiguous: imaging work per person grew
2.1%/yr read as one series and not at all with a break in 2018. Claims settle which reading is closer. The mix of the two that
reproduces the claims trend for people 65 and over (weight {{num(cl['growth']['survey_mix'], 2)}} on one series) gives
{{num(cl['growth']['all_ages'][0], 1)}}%/yr for all ages, and subtracting the survey's gap between older and younger people from the claims
gives {{num(cl['growth']['all_ages'][1], 1)}}%/yr (sampling error about {{num(cl['growth']['se'], 1)}} points; the redesign matters more).
The model starts at {{num(cl['growth']['model_assumes'], 1)}}%/yr: 1.2 for use and 0.4 for work per exam. That center was a judgment; it
now has independent support for the past decade. How long growth lasts remains a judgment, so the input stays graded subjective. The most
recent years were faster ({{num(cl['growth']['medicare_2022_25'], 1)}}%/yr in Medicare in 2022–2025), partly a rebound.

**The market adjustment: right direction, smaller size.** The model says work moves toward radiologists when they are plentiful and
away when they are scarce. With the mix of exams held fixed, radiologists' share of Medicare imaging work rose
{{num(100 * cl['shift']['2010_2018']['code'], 1)}}–{{num(100 * cl['shift']['2010_2018']['modality'], 1)}}% in the soft market of 2010–2018 and fell
{{num(-100 * cl['shift']['2018_2025']['modality'], 1)}}–{{num(-100 * cl['shift']['2018_2025']['code'], 1)}}% in 2018–2025. The signs are as predicted. The
fitted history implied larger moves: +{{num(100 * cl['fits']['main']['shift']['2010_2018'][1], 1)}}% and
{{num(100 * cl['fits']['main']['shift']['2018_2025'][1], 1)}}%. Claims see only one payer and one margin (which specialty reads, not hours,
deferred exams or locum use), so we do not expect equality. Adding the measured shifts to the fit with a standard error of
{{num(100 * cl_sd, 0)}} points lowers the adjustment speed from {{num(cl['fits']['main']['lam'][1], 2)}} to
{{num(cl['fits']['speed']['lam'][1], 2)}} a year: about half as fast.

**Room to absorb a surplus: a third, and half of it is cardiac.** The limit in §4.7 used 1993 and 1999 study counts, about half of
radiologists' volume. In 2025 other clinicians' reads were {{pct(cl['room']['all'])}} of radiologists' total work, and nearly half of
that was echocardiography, which radiologists are not trained to take over. Without heart ultrasound and nuclear imaging the room is
{{pct(cl['room']['noncardiac'])}}. The physical cap barely matters ({{pct(rb['structures']['return_measured']['2045']['p_over'])}} oversupplied in 2045,
against {{pct(sm[2045]['p_oversupply'])}}), because most futures' fitted limits are already below it; the narrower one gives
{{pct(rb['structures']['return_noncardiac']['2045']['p_over'])}}. Who reads depends on setting: ordering providers read 43.6% of
office imaging in 2022, but only 5–6% of CT and MRI [@christensen_self_2025].

**What it does to the forecast.** Refitting speed alone raises 2045 oversupply to {{pct(rb['structures']['claims_speed']['2045']['p_over'])}}
({{pct(rb['structures']['claims_speed']['2045']['p_over_non_tai'])}} without transformative AI). Refitting speed and recent imaging growth together,
with the measured cap, gives {{pct(rb['structures']['claims_market']['2045']['p_over'])}}
({{pct(rb['structures']['claims_market']['2045']['p_over_non_tai'])}}): faster past growth implies a deeper shortage today (supply ÷ demand
{{num(cl['fits']['market']['ratio2026'][1])}} instead of {{num(cl['fits']['main']['ratio2026'][1])}}), which offsets part of the slower adjustment.
Both sit inside the range of §8.4, a few points above the main model.

This pulls against §6.3, where the market corrected itself faster than the model predicted. Both can hold if much of the correction runs
through margins that claims cannot see, such as hours, pace, hiring and deferred exams. We cannot tell which matters more for a large
AI-driven surplus, so the main fit stays as it was and the claims version is reported beside it.

**Two further checks.** *Today's shortage:* mean time from Medicare exam to interpretation doubled from 2014 to 2023 (+113%; CT +318%), mostly in
2022–2023 [@christensen_tat_2026], and kept rising in 2024 [@drake_tat_2026]. The model uses neither series, and both agree with the shortage it infers from pay.
*Adoption of paid AI:* the closest precedent for a paid autonomous read is retinal screening AI, with its own billing code since 2021. Medicare
paid for only {{f"{cl['paid_ai']['retina'][2025]:,.0f}"}} such reads under fee-for-service in 2025. AI blood-flow estimates, which are paid on top of a physician's read, reached
{{pct(cl['paid_ai']['ffrct_share'][2025])}} of coronary CT angiograms in 2025, the second year of its permanent code. Our four adoption precedents (§4.3) may
therefore be fast for autonomous reading; halving the speed gives {{pct(rb['structures']['slow_uptake']['2045']['p_over'])}} in 2045.

**Limits of the check.** Medicare is one payer; the survey excludes hospital stays; the bridge between them is approximate; work RVUs
measure standard effort, not images per study; and the size of the error allowed on the measured shift is a judgment.

---

{{anchor('results')}}
## 7. Results

{{anchor('ds')}}
### 7.1 Demand and supply

![Figure 1. Radiologist FTE demand (after the market adjustment) and supply, both in units of 2026 demand, median with 50% and 80% intervals. Supply starts below 1 because 2026 is a shortage; where the lines cross, supply equals demand.](figures/fig01_demand_supply.svg)

Against 2026, median FTE demand is {{chg(sm[2035]['demand_p50'])}} in 2035, {{chg(sm[2045]['demand_p50'])}} in 2045 and
{{chg(sm[2066]['demand_p50'])}} in 2066. This is demand after the market adjustment, which pulls it toward supply, so the two
medians in Figure 1 converge partly by construction; before the adjustment the median workload is
{{chg(sm[2035]['work_pre_p50'])}} in 2035 and {{chg(sm[2045]['work_pre_p50'])}} in 2045 (80%:
{{chg(sm[2045]['work_pre_p10'])}} to {{chg(sm[2045]['work_pre_p90'])}}). Baseline workload rises {{chg(x['baseline']['2045']['p50'])}} by 2045 without further
AI.{{m('baseres')}} Supply is the most predictable part for about a decade, because those cohorts are already in training
(completion, retirement and hours remain uncertain): relative to 2026 supply, the median index is {{num(sm[2035]['supply_p50'])}} in 2035
(≈{{f"{x['supply']['head_2035_p50']:,.0f}"}} radiologists) and {{num(sm[2045]['supply_p50'])}} in 2045.{{m('supply')}}

{{anchor('balance')}}
### 7.2 The supply/demand balance

![Figure 2. Supply ÷ demand. Below 1 is a shortage; above 1.10 meaningful oversupply.](figures/fig02_ratio.svg)

![Figure 4. Probability of adverse outcomes over time.](figures/fig04_probabilities.svg)

Year by year, the median ratio shows the shortage easing by 2030 and the market staying close to balance afterward (median ratio
{{num(sm[2035]['ratio_p50'])}} in 2035 and {{num(sm[2045]['ratio_p50'])}} in 2045), because the market adjustment absorbs moderate
imbalances. The tails remain: the probability of meaningful oversupply rises from {{pct(sm[2030]['p_oversupply'])}} (2030) to
{{pct(sm[2035]['p_oversupply'])}} (2035), {{pct(sm[2045]['p_oversupply'])}} (2045) and {{pct(sm[2055]['p_oversupply'])}} (2055), and a
shortage worse than 10% has probability {{pct(sm[2045]['p_shortage_10'])}} in 2045. The market adjustment uses most of its limit in
those tails: its median is {{pct(x['adj']['2045']['p50'])}} in 2045 (80%: {{pct(x['adj']['2045']['p10'])}} to {{pct(x['adj']['2045']['p90'])}}
of demand).

{{anchor('aiprod')}}
### 7.3 AI productivity and autonomy

![Figure 3. AI productivity multiplier and AI-first/autonomous share.](figures/fig03_ai.svg)

![Figure 10. The regulatory pipeline by autonomy tier. Adoption dates are on the unaccelerated clock: a shortage speeds adoption in the simulation, so in shortage futures 50% adoption comes somewhat earlier than shown.](figures/fig10_pipeline.svg)

{{pipeline_md()}}

Tier 1 is typically payable in the early 2030s, but tier 3 (complex cross-sectional work, where most radiologist time goes)
only in the 2050s. The upper tail of productivity (P90 {{num(sm[2045]['productivity_p90'])}}× in 2045) comes from the
transformative branch.{{m('regimes')}}

{{anchor('jevres')}}
### 7.4 Jevons accounting: does AI-induced demand offset AI productivity?

![Figure 5. Labor saved versus AI-induced demand by channel (left) and the offset ratio (right).](figures/fig05_jevons.svg)

{{jevons_md()}}

* Induced demand offsets a median {{pct(jv[2035]['offset_p50'])}} (2035), {{pct(jv[2045]['offset_p50'])}} (2045) and {{pct(jv[2066]['offset_p50'])}} (2066) of the
  labor AI saves. A true Jevons paradox occurs in {{pct(jv[2035]['p_jevons'], 1)}} of worlds in 2035 and
  {{pct(jv[2055]['p_jevons'], 1)}} in 2055. Early on (2030) it is more common ({{pct(jv[2030]['p_jevons'])}}) because throughput
  gains can arrive before reading-time savings.
* Cheaper interpretation is the weakest channel. The professional fee is about 10%–30% of an exam's all-in price
  [@pc_share], and demand is price-inelastic (≈−0.2) [@manning_1987; @aron_dine_2013], so halving interpretation cost adds
  roughly 1%–2% more exams.
* The large channels are new applications, new radiologist tasks, throughput/latent demand and faster turnaround: the
  "reinstatement" and "new work" mechanisms [@acemoglu_restrepo_2019; @autor_2024]. Recent literature suggests AI tends to
  *add* radiologist work [@kwee_2025]. Capacity limits remove on average {{pct(x['capacity_bind_2045_mean'])}} of potential
  induced exams in 2045.
* In Bessen's terms [@bessen_2019], radiologist demand behaves like a mature, fairly inelastic market.

{{anchor('regimes')}}
### 7.5 AI-progress regimes

![Figure 11. Median demand by AI-progress regime.](figures/fig11_regimes.svg)

Figure 11 compares median FTE demand across the four regimes against overall supply.

{{regimes_md()}}

Excluding the transformative branch, the 2045 oversupply probability is {{pct(x['non_tai']['2045']['p_over'])}}, and the
probability that 2045 demand is below 80% of today's is {{pct(x['non_tai']['2045']['p_below80'])}}. Inside the transformative branch,
structural demand before the market adjustment falls below half of today's level in {{pct(x['tai_floor']['2045']['p_below50_tai_pre'])}} of futures
in 2045 and {{pct(x['tai_floor']['2066']['p_below50_tai_pre'])}} in 2066, compared with {{pct(x['tai_floor']['2045']['p_below50_tai'])}} and
{{pct(x['tai_floor']['2066']['p_below50_tai'])}} after the adjustment returns work to radiologists (median +{{pct(x['tai_floor']['2055']['adj_tai_p50'])}} in 2055).
Two residual terms also cushion the floor: AI oversight and new radiologist tasks together account for {{pct(x['tai_floor']['tai_2066_ovh_nt_share'])}}
of remaining 2066 demand in transformative futures (`tai_no_surplus` in §8.4 tests switching off surplus return inside this branch).

{{anchor('tasks')}}
### 7.6 How the job changes

![Figure 8. Task composition of radiologist working time (mean across worlds).](figures/fig08_composition.svg)

Figure 8 shows how mean radiologist working time shifts across tasks from 2026 to 2066. By 2045, interpretation and drafting fall from 60% to {{pct(x['composition']['2045']['interp'] + x['composition']['2045']['draft'])}} of the workday, while consultation, procedures, AI oversight and new tasks expand to make up the rest—an implication of the task ceilings in §4.2 rather than an independent finding.

{{composition_md()}}

{{anchor('baseres')}}
### 7.7 Baseline demand without further AI

![Figure 9. Baseline radiologist workload with AI frozen at 2026 levels.](figures/fig09_baseline.svg)

Without further AI, workload would grow a median {{chg(x['baseline']['2035']['p50'])}} by 2035 and
{{chg(x['baseline']['2055']['p50'])}} by 2055 (P10–P90: {{chg(x['baseline']['2055']['p10'])}} to
{{chg(x['baseline']['2055']['p90'])}}). That growth is one reason the median market stays near balance: AI in the median world
mostly absorbs growth that would otherwise deepen the shortage. It is also the most consequential non-AI input (§8.1).

---

{{anchor('sensitivity')}}
## 8. Sensitivity analysis

{{anchor('tornado')}}
### 8.1 Which assumptions move the forecast?

Each assumption group is pinned at its 10th and then its 90th percentile while all other inputs keep their distributions
(the main run's {{f"{n_drawn:,}"}} draws, common random numbers, so the reference row is the headline). The percentile is that of
the group as a whole among futures consistent with events: a group is placed at the setting its members typically take where a
combined index of the group sits at that percentile (v2.0.1). Pinning each member at its own percentile instead can describe a
combination events have already ruled out: with the three regulatory lags each at their 10th percentile, an autonomous read
clears the FDA before late 2026 in almost every future, so in v2.0 only 26 of 16,000 survived and that row was noise. Every row now
keeps at least {{pct(min([min(r['kept_low'], r['kept_high']) for r in tor.values()]) / n_drawn)}} of the draws. A group's tail is still a tail: for future imaging utilization, the 10th- and 90th-percentile settings move
all three of its inputs together, so the milder prior sets in §8.4 are a better guide to its plausible effect. Bold rows are six commonly debated
assumptions.

![Figure 6. Tornado: median FTE demand in 2045.](figures/fig06_tornado.svg)

![Figure 6b. Tornado: probability of meaningful oversupply in 2045.](figures/fig06b_tornado_oversupply.svg)

{{tornado_md()}}

* **Future imaging utilization** is the most important named assumption. It moves the 2045 oversupply probability from
  {{pct(tor['Future imaging utilization']['pOver2045_low'])}} to {{pct(tor['Future imaging utilization']['pOver2045_high'])}}.
* **AI capability speed** is the largest single driver, mostly through whether a world falls in the transformative branch.
* **AI-first adoption** and **regulatory delay** matter mainly after 2040.
* **New applications** and **scanner throughput** shift median 2045 demand by about
  {{f"{100 * tor['New imaging applications']['D2045_p50_swing']:.0f}"}} and {{f"{100 * tor['Scanner throughput & capacity']['D2045_p50_swing']:.0f}"}}
  points of the 2026 level between their low and high settings (the market adjustment absorbs most of what they add).
* **Market adjustment** (fitted to data since v1.8; low and high settings draw posterior rows from the 5th–15th and 85th–95th percentiles of the surplus-side limit, so the other market quantities keep their distribution given that limit) moves the 2045 oversupply probability from {{pct(tor['Market adjustment']['pOver2045_low'])}}
  (slow adjustment, low limit) to {{pct(tor['Market adjustment']['pOver2045_high'])}} (fast, high limit) but barely changes median
  demand: it trims the tails.
* **Residency adjustment** barely matters before 2045. New entrants are about {{pct(x['surplus_arith']['entry_rate_2035'], 1)}} of the
  workforce a year and training takes six years, so the pipeline corrects slowly.

{{anchor('eta')}}
### 8.2 Variance-based sensitivity

The correlation ratio $\eta^2=\operatorname{Var}(E[Y\mid X])/\operatorname{Var}(Y)$ estimates first-order variance shares.
With correlated inputs it includes effects carried by correlated parameters.

![Figure 7. η² for the top parameters.](figures/fig07_eta2.svg)

{{eta_md()}}

Excluding the transformative branch, per-capita utilization dominates:

{{eta_md(eta_nt, 8)}}

{{anchor('evshare')}}
### 8.3 How much of the uncertainty is subjective?

![Figure 12. Reduction in the 80% interval if each evidence class were known exactly.](figures/fig12_evidence.svg)

Pinning all {{ev_n('Subjective')}} subjective parameters at their medians narrows the 80% interval for 2045 demand by
{{pct(ev_shrink('Subjective', 2045))}} and for the 2045 supply/demand ratio by {{pct(ev_shrink('Subjective', 2045, 'R'))}}.
Pinning the anchored parameters {{('narrows it by ' + pct(ev_shrink('Anchored', 2045))) if ev_shrink('Anchored', 2045) >= 0 else ('widens it by ' + pct(-ev_shrink('Anchored', 2045)))}}. No sampled input is graded purely empirical
(the empirical anchors enter as fixed calibration targets without propagated uncertainty), so most of the spread (pinning the subjective
inputs narrows the demand interval by {{pct(ev_shrink('Subjective', 2035))}}–{{pct(ev_shrink('Subjective', 2045))}}) comes from purely subjective inputs and nearly all of it
involves judgment. The attribution is not additive.
Pinning the anchored inputs changes the 2045 supply ÷ demand interval by {{pct(abs(ev_shrink('Anchored', 2045, 'R')))}}
({{'narrower' if ev_shrink('Anchored', 2045, 'R') >= 0 else 'wider'}}; widening is possible because the attribution is not additive), although two measurable quantities,
today's per-person imaging growth and today's shortage, are large drivers of the oversupply probability and worth measuring
better. Note that this attribution measures the width of the demand interval, not the oversupply probability. What would
also sharpen it is information about AI, regulation and
future imaging use, which is why §9.3 is framed around signposts.

{{anchor('robust')}}
### 8.4 Beyond parameter uncertainty: alternative priors and model structures

A Monte Carlo simulation propagates uncertainty *within* a model. More simulations reduce numerical noise, but they cannot
correct errors shared by every simulated future, and possibilities the equations exclude contribute nothing. We therefore
separate three kinds of uncertainty:

1. **Numerical (Monte Carlo) error.** With {{f"{n_sims:,}"}} futures, the standard error of a probability near 30% is about
   {{f"{100 * rb['priors']['main']['2045']['se']:.1f}"}} percentage points, and re-running with other random seeds moves the headline
   probabilities by about half a point. Small next to the differences between assumptions below.
2. **Parameter uncertainty.** The distributions in Appendix A; everything in §7 reflects it.
3. **Choice of priors and of model structure.** Tested here.

**Alternative prior sets.** The same simulated futures are importance-reweighted so that the most consequential subjective
inputs follow different, separately motivated priors (effective sample sizes stay above {{f"{rb['min_ess']:,.0f}"}}). *Superforecasters,
mid-2025:* the panel's superforecasters in its first wave, the most skeptical recent group forecast (slow 37%, moderate 49%,
rapid 14%), mapped to the regimes as in §4.6 [@leap_2025]. *AI Futures Project:* transformative AI 60% likely, from that group's
August 2026 model, which puts superhuman AI researchers at a median of late 2028 and 90% by 2037 [@aifutures_2026; @ai2027]; the
split of the other 40% (5/25/10) is a judgment. *Imaging restraint:* per-capita imaging growth centered on 0.4%/yr, close to claims-based trends, plus Medicare cost
pressure and appropriateness rules [@trustees_2026] (v1.5 used 0.6%/yr). *Imaging growth:* centered on 1.8%/yr, what the history
reconstruction implies for 2022–2026 and near recent CT growth [@smith_bindman_2025; @rosenkrantz_2025].
*Medicare's imaging trend continues:* centered on 2.1%/yr, which with work per exam matches the 2.5%/yr that claims show for
Medicare beneficiaries (§6.4).
*Residency growth slows:* positions grow only about 0.5%/yr as GME caps bind. *Residency growth continues:* positions grow
1.9%/yr, the 2010–2025 pace [@malhotra_2026] (both exact reweights, since that
input has no factor loadings). Two *corner* sets change both AI and imaging priors at once (superforecasters with imaging growth; the AI Futures Project with imaging restraint), because
single changes understate how far the answer can move when assumptions err in the same direction.

**Alternative model structures.** The main model fixes several things by construction, so {{len([k for k, v in rb['structures'].items() if k != 'base' and not v['counterfactual']])}} alternatives are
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
  label: {{pct(rb['structures']['hi_assist']['2035']['p_over_non_tai'])}} / {{pct(rb['structures']['hi_assist']['2045']['p_over_non_tai'])}} /
  {{pct(rb['structures']['hi_assist']['2055']['p_over_non_tai'])}} oversupplied in 2035 / 2045 / 2055 without the transformative branch
  (main model {{pct(snt[2035]['p_oversupply'])}} / {{pct(snt[2045]['p_oversupply'])}} / {{pct(snt[2055]['p_oversupply'])}}), and
  {{pct(rb['structures']['hi_assist']['2035']['p_over'])}} / {{pct(rb['structures']['hi_assist']['2045']['p_over'])}} /
  {{pct(rb['structures']['hi_assist']['2055']['p_over'])}} across all futures.
* *High-efficiency assistive AI + surpluses not absorbed* (two-change combination, excluded from single-change bounds): combines `hi_assist` with `shortage_only`, testing corporate AI drafting deployments when clinical turf does not return to radiologists:
  {{pct(rb['structures']['hi_assist_shortage_only']['2035']['p_over_non_tai'])}} / {{pct(rb['structures']['hi_assist_shortage_only']['2045']['p_over_non_tai'])}} /
  {{pct(rb['structures']['hi_assist_shortage_only']['2055']['p_over_non_tai'])}} outside the transformative branch and
  {{pct(rb['structures']['hi_assist_shortage_only']['2035']['p_over'])}} / {{pct(rb['structures']['hi_assist_shortage_only']['2045']['p_over'])}} /
  {{pct(rb['structures']['hi_assist_shortage_only']['2055']['p_over'])}} across all futures.
* *No surplus return in transformative AI:* inside the transformative branch, surpluses are not absorbed (work never returns to radiologists when AI automates cognitive work; other regimes unchanged):
  2045 oversupply {{pct(rb['structures']['tai_no_surplus']['2045']['p_over'])}} and P(demand < 50%) {{pct(rb['structures']['tai_no_surplus']['2045']['p_below_50'])}} in 2045 ({{pct(rb['structures']['tai_no_surplus']['2055']['p_below_50'])}} in 2055).
* *Scope shift with assistive AI (earlier):* reads shift to non-radiologists (point-of-care ultrasound, AI-assisted primary/emergency reads) on the assistive-adoption clock (`adopt_mid + 4`) rather than waiting for tier-2 autonomous readiness:
  {{pct(rb['structures']['early_scope_shift']['2045']['p_over'])}} in 2045.
* *Integrated IR and NM positions keep growing:* steps IR and nuclear-medicine entrants to 248 in 2026 and grows them at the DR slot-growth rate rather than holding them flat at 228:
  {{pct(rb['structures']['ir_growth']['2045']['p_over'])}} in 2045.
* *Surplus absorption capped at 10%:* in a surplus, work returns to radiologists only up to 10% above today's level of their
  work, a bound one external review proposed for backfill without reclaiming work from other specialties:
  {{pct(rb['structures']['surplus_cap10']['2045']['p_over'])}} in 2045.
* *Checks from Medicare claims* (§6.4): surplus absorption capped at all the imaging other clinicians read in 2025
  ({{pct(rb['structures']['return_measured']['2045']['p_over'])}} in 2045), or at the non-cardiac part of it
  ({{pct(rb['structures']['return_noncardiac']['2045']['p_over'])}}); the market's speed refitted to the measured shift of work between specialties
  ({{pct(rb['structures']['claims_speed']['2045']['p_over'])}}); speed and recent imaging growth both refitted, with the measured cap
  ({{pct(rb['structures']['claims_market']['2045']['p_over'])}}).
* *AI-first reading spreads half as fast* as the four technologies its timing comes from, once cleared and paid for:
  {{pct(rb['structures']['slow_uptake']['2045']['p_over'])}} in 2045.
* *No shortage-driven AI speed-up:* a shortage no longer speeds AI adoption, so the market adjustment is the only response to one
  (the overlap check in §4.7): {{pct(rb['structures']['no_shortage_ai']['2045']['p_over'])}} in 2045.
* *Market fitted without the hires series:* the market speed, limits and today's balance refitted without the hires-per-graduate
  series, the weakest proxy (§10): {{pct(rb['structures']['market_no_hires']['2045']['p_over'])}} in 2045.
* *No shortage today:* supply ÷ demand in 2026 drawn from 0.95–1.03 instead of the fitted {{num(mkt['main']['ratio2026']['p10'])}}–{{num(mkt['main']['ratio2026']['p90'])}} (80%), since the fit
  nearly rules out a balanced market today.
* *No market adjustment:* shortages and surpluses persist until residency positions and entry respond, as in version 1.5, with
  today's balance still from the fit with the adjustment on. The history test disfavors this structure (§6.3), but it shows how
  much the adjustment matters: the 2045 oversupply probability is
  {{pct(rb['structures']['no_adjustment']['2045']['p_over'])}} instead of {{pct(sm[2045]['p_oversupply'])}}, and a meaningful shortage
  {{pct(rb['structures']['no_adjustment']['2045']['p_short10'])}} instead of {{pct(sm[2045]['p_shortage_10'])}}.
* *Surpluses not absorbed:* the market closes shortages as fitted but work does not flow back to radiologists in a surplus.
  2045 oversupply {{pct(rb['structures']['shortage_only']['2045']['p_over'])}}, 2055 {{pct(rb['structures']['shortage_only']['2055']['p_over'])}}.
* *Adjustment limits at most 0.15,* about the largest imbalance measured since 1995: {{pct(rb['structures']['adj_cap15']['2045']['p_over'])}} in 2045.
* *Adjustment limits at their caps:* every imaging study non-radiologists read could move to radiologists in a surplus (0.41),
  and 0.5 on the shortage side: {{pct(rb['structures']['adj_phys_max']['2045']['p_over'])}} in 2045.
* *Adjustment starts from zero in 2026,* as in v1.7, rather than its fitted 2026 state: {{pct(rb['structures']['adj_zero_start']['2045']['p_over'])}} in 2045.
* *Transformative boost waits for regulation:* in the main model, the transformative regime raises assistive time-saving
  ceilings (interpretation up to 70%, drafting up to 90%) without passing the validation, FDA and payment pipeline that gates
  AI-first reading. That boost drives much of the transformative branch's near-certain oversupply in 2035. In this variant the
  extra savings count as de facto autonomy and phase in only as the tier-3 pipeline clears and hospitals adopt; the 2035
  headline falls from
  {{pct(sm[2035]['p_oversupply'])}} to {{pct(rb['structures']['tai_gated']['2035']['p_over'])}}.

**Counterfactuals: how much of the risk comes from AI?** Two further runs are not alternatives but decompositions: *no further
AI in radiology* (radiology AI frozen at its 2026 level; alternative diagnostics such as AI-ECG still displace some imaging, so
this is not a world without AI anywhere) and *assistive AI only* (no AI-first reading). Without further AI, meaningful oversupply has
probability {{pct(rb['structures']['no_ai']['2035']['p_over'], 1)}} in 2035, {{pct(rb['structures']['no_ai']['2045']['p_over'])}} in
2045 and {{pct(rb['structures']['no_ai']['2055']['p_over'])}} in 2055. In this world today's shortage mostly deepens (a meaningful
shortage in {{pct(rb['structures']['no_ai']['2045']['p_short10'])}} of futures in 2045, despite the market adjustment); oversupply arises
only where per-person imaging grows slowly. With assistive AI only it is {{pct(rb['structures']['assistive_only']['2035']['p_over'])}},
{{pct(rb['structures']['assistive_only']['2045']['p_over'])}} and {{pct(rb['structures']['assistive_only']['2055']['p_over'])}}.
So nearly all of the oversupply risk comes from AI: assistive AI drives it before 2045 (mostly in the transformative regime),
and AI-first reading adds the rest after 2045; without further AI only
{{pct(rb['structures']['no_ai']['2055']['p_over'] / sm[2055]['p_oversupply'])}} of the 2055 risk would remain.

![Figure 14. P(meaningful oversupply) in 2035, 2045 and 2055 under alternative prior sets and model structures.](figures/fig14_robustness.svg)

{{robust_md()}}

The qualitative conclusions survive: in {{later_risk_share()}} of the variants oversupply risk is lower in 2035 than in
2045–2055 (before rounding; the wide-cap variant rounds to 23% in both 2035 and 2055), and regulation and adoption lags matter. The quantitative ones do not: the 2045 oversupply probability spans
{{pct(rb['band']['2045']['single_lo'])}}–{{pct(rb['band']['2045']['single_hi'])}} across single changes and
{{pct(rb['band']['2045']['lo'])}}–{{pct(rb['band']['2045']['hi'])}} including the corners. The largest single movers are the AI-progress
priors and the market adjustment: removing it, or letting it absorb shortages but not surpluses, roughly doubles the 2045 figure,
more than any other structural change. The Jevons result is also fragile: with three times the new demand, a true Jevons paradox occurs in
{{pct(rb['structures']['open_demand']['2045']['p_jevons'])}} of futures in 2045. These bands are sensitivity ranges, not
confidence intervals. They cover a chosen set of alternatives, not the full space of plausible structures (for example, a
transformative-AI future that also creates large imaging-derived services needing little scanner time). The market adjustment, today's balance and the pay response are fitted to the measured history (§6.3), hospital adoption
timing to four precedents (§4.3) and the regime weights to an expert panel (§4.6); other structures, such as a full
wage-and-hours labor market or regional markets, remain untested.

**Method check on the reweighting.** Importance reweighting changes one input's marginal, but because inputs share latent
factors it also shifts the correlated inputs. As a cross-check, the two imaging-growth sets were re-simulated with only that
input's marginal changed and the copula unchanged: 2045 oversupply is {{pct(rb['resim_check']['imaging_restraint']['2045'])}}
(restraint) and {{pct(rb['resim_check']['imaging_growth']['2045'])}} (growth), against
{{pct(rb['priors']['imaging_restraint']['2045']['p_over'])}} and {{pct(rb['priors']['imaging_growth']['2045']['p_over'])}} reweighted. The
reweighted values are somewhat more extreme, as expected, but tell the same story. One structural feature deserves note: in the transformative branch, extra exams are capped by scanner and
technologist capacity while radiologist time per study falls by about 70% by 2045, so oversupply there is near-certain
and no Jevons outcome appears in the simulated sample (it is not strictly impossible: the new-use and throughput priors have no upper bound). The 2035 headline is therefore close to the transformative weight plus the
non-transformative risk ({{pct(x['non_tai']['2035']['p_over'])}}); the market adjustment absorbs only part of the transformative surplus. Similarly, the collapse tail (demand below half of
today's) comes almost entirely from that branch: outside the transformative branch, task ceilings keep 2045 demand
above 80% of today's in nearly every future. Finally, the capacity cap also limits new uses that need no extra scanner time
(such as opportunistic screening of existing CTs); exempting that channel raises P(Jevons, 2045) to
{{pct(rb['structures']['uncapped_new_uses']['2045']['p_jevons'])}} and lowers P(oversupply, 2045) to
{{pct(rb['structures']['uncapped_new_uses']['2045']['p_over'])}}.

---

### 8.5 What changed from v1.9 to v2.0

Each v2.0 change applied one at a time, in order, to the same simulated draws (`model/bridge.py`; consecutive rows differ by one
change). The supply changes are structural repairs that barely move the forecast. Dating tier-1 capability to 2022 cuts the share of
futures consistent with events by half; on its own it would also cut the transformative share, because the regulatory lags then
loaded on AI progress, and the last step removes that link. Changes that only add reporting (the two result layers, the fee
readout, new sensitivities) do not move these numbers.

{{bridge_md()}}

{{anchor('careers')}}
## 9. What this means at different career stages

### 9.1 When you enter practice, and after

{{stage_table()}}

\*Assumes a 1-year fellowship. Each cell is stall, trend and fast AI only / all futures. "Oversupply" means more than 10% excess
radiologist capacity nationally (a convention; §1).

* **Trainees finishing in the next five years** (current residents and fellows) enter a market that is most likely still
  slightly short. The probability of meaningful oversupply is {{pct(snt[2030]['p_oversupply'])}} / {{pct(sm[2030]['p_oversupply'])}} in 2030.{{m('balance')}}
* **Medical students and pre-meds** enter in the mid-to-late 2030s, most likely into a roughly balanced market. Meaningful
  oversupply over a career comes mostly from very fast AI; the extreme outcomes (demand halving, demand falling faster than
  retirements, a severe surplus lasting years) are almost entirely transformative. The model does not allocate jobs among
  people, so it cannot say who would bear a surplus.{{m('regimes')}}
* **Over a whole career the chance of meeting a surplus is higher than at any one date.** The table's last column counts
  futures with at least one year of meaningful oversupply between starting practice and 2066: about
  {{pct(x['stages'][1]['p_any_over_career_nt'])}} / {{pct(x['stages'][1]['p_any_over_career'])}} for today's first-year medical students,
  against {{pct(x['stages'][1]['y10_p_over_nt'])}} / {{pct(x['stages'][1]['y10_p_over'])}} at the ten-year mark. Where it happens it is long (about {{f"{x['stages'][1]['years_over_if_any']:.0f}"}} years on average), because most of
  these futures are transformative ones in which the surplus persists.
* **Everyone** should expect the job to change more than headcounts do: drafting, measurement and protocoling shrink, while
  consultation, procedures and AI oversight grow.{{m('tasks')}}

{{anchor('margins')}}
### 9.2 How a shortage or surplus would be felt: pay and hiring

The model forecasts supply ÷ demand after the market adjustment. A separate readout (`model/labor.py`) translates it into two
things radiologists would notice. It is calibrated on radiology's own history, but it is not a labor-market model: pay does not
feed back into supply or demand.

* **Pay relative to other physicians.** Radiologists' pay rose faster than other physicians' while they were scarce (+4.7%
  against +1.7% for specialists in 2006, about 5% a year over 2001–2006) and fell behind while they were plentiful (−1.6% against
  +4% to +6% for other specialties in 2010; +1.6% against +5.9% for medical specialties in 2014) [@mgma_2007; @mgma_2011;
  @amga_2015], and outgrew all physicians' by about 4 points a year in 2022, 2024 and 2025 [@doximity_2023; @doximity_2025;
  @doximity_2026]. In the 1990s, job ads had tracked radiologists' income relative to all physicians [@forman_2000]. A rate model,
  $d\ln(\text{relative pay})/dt=-\beta\ln R$, is estimated jointly with the market history (§6.3), where these six single-year
  differences are among the measurements, each with a 2-point error for sampling and the changing comparison group:
  β ≈ {{num(lab['beta_p50'])}} (80%: {{num(lab['beta'][0])}}–{{num(lab['beta'][1])}}), drawn from a lognormal with those percentiles. Through
  v1.7 pay was grouped into eras coded by hand and fitted after the market; using the reported years directly removes the
  recoding the v1.6 check depended on, but pay now helps estimate the market it reads out, so there is no separate pay test.
  A pay index of 0.87 means pay relative to other physicians 13% below its 2026 ratio, not a 13% cut in salary.
  The years behind it had imbalances of only a few percent, so the yearly response is clipped: imbalances beyond ±5% are
  treated as ±5%, although the 40-year horizon and the AI setting remain extrapolations (with ±10%, the 2045 80% range would be {{num(lab['by_year']['2045']['pay_p10_clip10'])}}–{{num(lab['by_year']['2045']['pay_p90_clip10'])}}
  instead of {{num(lab['by_year']['2045']['pay_p10'])}}–{{num(lab['by_year']['2045']['pay_p90'])}}). Each year relative pay also closes 5%–20% of
  its gap to a normal level, between today's and about 15% below it (before the 2022–2025 premium); fees, hours and entry
  respond to pay, and without this drift a long surplus would cut pay without limit. Both are judgments.
* **The job market for new graduates**, compared with 2012–13. That was the last surplus: hiring was flat at about the number of
  graduates, with deficits for new graduates [@bluth_2014; @pfeifer_2017]. The market history fit puts it at supply ÷ demand
  ≈{{num(lab['r_2012'])}}, so "meaningful oversupply" (1.10) is about twice that surplus.

{{pay_md()}}

![Figure 17. Radiologist pay relative to other physicians, 2026 = 1 (left; median, 50% and 80% ranges), and the chance of a job market at least as weak as 2012–13 or of meaningful oversupply (right).](figures/fig17_pay_hiring.svg)

Median relative pay rises while today's shortage lasts and then eases below its 2026 level as the shortage premium erodes,
and the range widens: by 2045 the 80% range runs from {{num(lab['by_year']['2045']['pay_p10'])}} to {{num(lab['by_year']['2045']['pay_p90'])}} times the
2026 level, with the deep falls in the transformative branch. In order of likelihood, AI risk would show up as:

1. **Task composition** (near-certain). See §7.6.
2. **Workload intensity** while short. In shortage worlds, productivity gains become more studies per hour rather than shorter
   days, consistent with rising volumes for the busiest radiologists [@zamani_2026].
3. **Slower pay growth relative to other physicians** once supply exceeds demand, as in 2007–2014.
4. **Fewer openings for new graduates**, as in the mid-1990s and 2012–2015 [@rosenkrantz_2016; @pfeifer_2017]. In other
   AI-exposed occupations, early-career employment fell first while experienced workers were unaffected [@canaries_2025].
5. **Pressure on practicing radiologists.** Demand falls faster than attrition in some five-year window after 2035 in
   {{pct(x['displacement']['p_any_decline_faster_than_attrition_2035_2066'])}} of worlds, nearly all of them transformative. Because new
   graduates keep entering, a severe surplus ($R>1.25$) lasts five or more years in
   {{pct(x['displacement']['p_sustained_severe_surplus'])}} of worlds ({{pct(x['displacement']['p_sustained_severe_surplus_non_tai'])}}
   outside the transformative branch). As illustrative arithmetic, a 15% surplus could be absorbed entirely by about
   {{pct(x['surplus_arith']['hours_cut'])}} fewer hours each, or by halving new-graduate entry for about
   {{num(x['surplus_arith']['years_half_entry'], 0)}} years (entrants are about {{pct(x['surplus_arith']['entry_rate_2035'], 1)}} of the
   workforce a year), or by lower pay, most likely in some uneven mix.

**Who keeps AI's time savings?** This is a question of fee policy, analyzed below as a static pass-through readout without
feedback into supply or demand. If fees per exam stay fixed, a
radiologist whose time per exam falls by {{pct(x['time_saved']['2045']['p50'])}} (the 2045 median) can read
{{pct(1 / (1 - x['time_saved']['2045']['p50']) - 1)}} more per hour, which raises earnings per hour by the same amount if the work is
there. If fees fall in proportion, as when Medicare revalues codes whose work has shrunk, earnings per hour do not rise, and the
gain goes to payers. Competition among radiologists in a surplus pushes the same way. If AI automates mostly the routine parts of
the job, the remaining work becomes more expert, which tends to support pay but reduce headcount [@autor_thompson_2025].

**Fee revaluation readout (v2.0.1).** Medicare already revalues work: its 2026 fee schedule cut work RVUs and the matching
physician time by 2.5% for services not billed by time, an "efficiency adjustment" that falls heavily on imaging [@cms_pfs_2026],
and the 2027 final rule (November 2026) kept that adjustment in force [@sir_pfs_2027] while the conversion factor for
clinicians outside qualifying APMs fell 2.31% as the temporary 2026 increase expired [@ama_pfs_2027]. The readout makes the
arithmetic explicit for three shares of AI's time savings recaptured through fee cuts: no new uncertain inputs, no feedback into
supply or demand, and no use of the relative-pay readout above, which already responds to supply ÷ demand. With $P$ the work per
radiologist-hour relative to 2026, the fee per unit of work is $1-\pi(1-1/P)$ for a pass-through share $\pi$; holding income
constant takes 1 / fee times the 2026 daily volume and 1 / (fee × $P$) times the 2026 hours; and revenue per radiologist at 2026
hours is fee × $P$ × min(1, $R_{2026}/R$) (corrected in v2.0.2): at 2026 hours a radiologist can complete $P$ times the 2026
work, and a surplus caps that at the work available. In a market as tight as 2026's, fixed fees therefore earn $P$ and full
pass-through earns exactly the 2026 revenue.
Medians, stall–fast futures / all futures:

{{fee_md()}}

With fees fixed, AI lets radiologists read the same volume in {{num(lab['fees_non_tai']['0.0']['2045']['hours']['p50'])}} /
{{num(lab['fees']['0.0']['2045']['hours']['p50'])}} of their 2026 hours by 2045; with full pass-through, hours stay where they are and
the same income needs {{num(lab['fees_non_tai']['1.0']['2045']['volume']['p50'])}} / {{num(lab['fees']['1.0']['2045']['volume']['p50'])}}
times the 2026 daily volume, the workload-intensity margin that fee policy, not headcount, would move first. Revenue per
radiologist at 2026 hours in 2045 is {{num(lab['fees_non_tai']['0.0']['2045']['revenue']['p50'])}} / {{num(lab['fees']['0.0']['2045']['revenue']['p50'])}} of its 2026 level with fixed fees and
{{num(lab['fees_non_tai']['1.0']['2045']['revenue']['p50'])}} / {{num(lab['fees']['1.0']['2045']['revenue']['p50'])}} with full pass-through: who captures AI's time savings matters more to earnings than the surplus cap,
which binds only where supply outruns demand. The readout splits savings strictly between radiologists and payers; in practice, AI vendor software fees (per-study SaaS or separate Medicare SaaS payments) and corporate or private-equity consolidation represent a third claim that can compress radiologist net income before headcount or Medicare fees change.

{{anchor('signposts')}}
### 9.3 What would make the forecast more optimistic or pessimistic

{{signposts_md()}}

†Futures with many new AI uses are mostly fast-AI futures, where AI also saves more time, so they show *more* oversupply despite the extra imaging; these are signals, not levers.

* **Pessimistic signals:** prospective multi-site evidence of ≥15% real-world time savings from generative reporting by about
  2030; FDA authorization of autonomous reads for any U.S. exam class [@fda_ai_2026]; payment for AI-only reads or liability
  safe harbors [@mello_2024]; per-capita imaging flattening under payer cost pressure (Medicare's Hospital Insurance trust fund, which pays hospitals
  under Part A, is projected to be depleted in 2033 [@trustees_2026]; physician and outpatient imaging is paid under Part B,
  which has no such date, so this is a sign of budget pressure, not a scheduled cut); DR positions passing about 1,400 a year; frontier AI reliably completing multi-day clinical reasoning
  tasks [@metr_2026]; further Medicare efficiency adjustments or RVU revaluations aimed at high-volume CT and MR codes, which
  recapture AI's time savings before headcount moves [@cms_pfs_2026]; multi-site real-world drafting time savings of 15% or more
  for CT under assistive (radiologist-in-the-loop) clearance, which needs no autonomous FDA label.
* **Optimistic signals:** real-world AI time savings staying in single digits [@wenderott_2024; @liu_2026]; autonomous
  products stalling at FDA, liability or payment; continued strong CT growth [@rosenkrantz_2025]; screening and opportunistic
  imaging scaling with radiologists in the loop [@bandi_2024; @lee_2026]; AI creating paid radiologist-led services.

---

{{anchor('limits')}}
## 10. Limitations

* **National aggregate.** The model has no geography, subspecialty mix, practice type or teleradiology. The shortage is local
  and uneven [@rula_2026; @zamani_2026].
* **Supply is a pooled workforce.** Stock, entrants and the supply projection describe diagnostic, interventional and
  nuclear-medicine radiologists together, while the pipeline response is modeled for DR positions only; IR and NM positions are held
  at their 2024 level (relaxed in the `ir_growth` sensitivity, §8.4). The model also omits the ABR Alternate Pathway for international medical graduates, which can add experienced radiologists on a faster clock than domestic residencies. The fitted age structure balances supply-history sources that disagree (§6.3). A DR-only model would need
  DR-only counts of stock, exits and demand, which the sources do not publish.
* **The hiring series is a weak proxy.** The ACR surveys' hires include radiologists moving between jobs as well as new
  graduates' first jobs, and some years' values are hiring plans rather than realized hires. Refitting the market without that series gives a 2045 oversupply
  probability of {{pct(rb['structures']['market_no_hires']['2045']['p_over'])}} (§8.4); the shift in each fitted quantity when any one
  series is left out is in `outputs/market_fit.json` (leave_one_out).
* **The transformative branch is our mapping, not the panel's forecast.** The panel gave probabilities for general AI
  scenarios; turning its rapid-progress scenario into a radiology branch with lifted task ceilings, high eventual AI-first
  uptake and shorter institutional lags is our judgment, and that branch supplies
  {{pct(x['tai_split']['2045']['share_of_oversupply_from_tai'])}} of 2045 oversupply. Holding the within-branch risks fixed, the 2045
  oversupply probability for a branch weight $w$ is about
  {{num(x['tai_split']['2045']['p_over_other'], 3)}} + {{num(x['tai_split']['2045']['p_over_tai'] - x['tai_split']['2045']['p_over_other'], 3)}}$\,w$.
* **Pay is a readout, not an equilibrium.** $R$ drives a pay index calibrated on history (§9.2), but pay does not feed back into
  supply or demand, and hours are not modeled separately. Fee policy (who keeps AI's time savings) is analyzed as a static
  pass-through readout (§9.2), without behavioral feedback into supply or demand.
* **The headline depends on surpluses being absorbed.** The market adjustment's speed and limit are bounded by history only from
  below (§4.7, §6.3), so the posteriors of $b_{\text{down}}$ and $b_{\text{up}}$ largely reflect their uniform priors above roughly 0.1. The surplus-side limit's upper end comes from a physical cap, and that side rests mostly on one
  transition (2013–2018), even though modern non-radiologist Medicare imaging is concentrated in specialty-owned modalities (echocardiography, OB/GYN ultrasound, bedside POCUS, office MSK) unlikely to return to radiologists (in 2025 the non-cardiac part was {{pct(cl['room']['noncardiac'])}} of radiologists' work, and the measured shift between specialties since 2010 was about half the fitted one or less, §6.4). Moreover, assistive AI could accelerate scope shift to non-radiologists before autonomous readiness (`early_scope_shift` in §8.4). If surpluses are not absorbed, the 2045 oversupply probability is
  {{pct(rb['structures']['shortage_only']['2045']['p_over'])}} instead of {{pct(sm[2045]['p_oversupply'])}} (§8.4). Applying limits learned from
  imbalances of about ±15% to AI-driven shifts several times larger is an extrapolation.
* **Baseline capacity and software-vendor fee capture are unmodeled.** Scanner and technologist capacity caps AI-induced exam growth (`G_pot` in §4.4) but does not cap baseline per-capita utilization growth (`B(t)`). And the fee readout (§9.2) splits time savings solely between radiologists and payers, omitting AI vendor SaaS fees and practice-level margin capture.
* **Pay rests on few, mild imbalances.** The pay response is estimated from six single years with imbalances of a few percent,
  is capped beyond ±5%, and depends on two judgments (the drift speed and the normal level).
* **The starting point is inferred, not measured.** The 2026 ratio (median {{num(mkt['main']['ratio2026']['p50'])}}) comes from the
  market history fit (§6.3), which for recent years rests mainly on measured pay and on the growth drivers. A milder starting shortage (0.97) raises the 2045 oversupply probability
  from about {{pct(sm[2045]['p_oversupply'])}} to {{pct(tor["Today's shortage (2026 S/D)"]['pOver2045_high'])}}.
* **Regulatory timing and conditioning.** Tier-1 capability is dated 2022–2023, matching the European evidence; for that to be
  consistent with no U.S. autonomous authorization by late 2026, the validation, FDA and payment lags need heavier tails than v1.9
  assumed, and conditioning keeps {{pct(n_sims / n_drawn)}} of the simulated futures. The archived FDA and payment predictions (§10.1)
  test those tails. All results drop the futures already contradicted by events (an FDA-authorized autonomous radiology read before
  late October 2026, year 2026.8 in the model); the effective transformative-AI weight is {{pct(rg['Transformative']['weight'])}}.
* **Partial equilibrium inside the transformative branch.** Residency pipelines, Medicare fees and pay relative to other
  physicians are the setting of this model; in a world of very rapid general AI progress they are unlikely to stay as they are,
  and other cognitive specialties would be disrupted at the same time. Results are therefore also reported without that branch.
* **Structure is only partly tested.** §8.4 tests {{len([k for k, v in rb['structures'].items() if k != 'base' and not v['counterfactual']])}} alternative structures; others are untested.
* **The shortage feedback is a one-step approximation** of a coupled system, with a subjective strength.
* **The regimes are coarse.** The transformative branch is a stylization of a world far stranger than any parameter change
  can capture.
* **Subjective parameters dominate the spread** (§8.3).
* **Data definitions differ** (Medicare-enrolled radiologists vs AAMC counts; exams vs RVUs).
* **Limited validation.** The history test (§6.3) rests on {{mkt['n_obs']}} measurements and four start years; the occupation
  backtest (§6.2) on three cases over nine years, applying today's AI-regime weights to a 2016 information set. Averaged over start
  years the structural forecasts lost to assuming a balanced market, winning only from
  {{" and ".join([o for o in mkt['backtest']['by_origin'] if mkt['backtest']['by_origin'][o]['model'] > mkt['backtest']['by_origin'][o]['balanced']])}}. The forecast runs 40 years; prospectively recorded forecasts (§10.1) would be stronger evidence.
* **Sharp swings are underfitted.** Growth rates held constant within eras cannot turn as fast as the 1998–2000 market did, so
  the model may understate how quickly imbalances open; the main forecast puts a shortage worse than 10% at
  {{pct(sm[2035]['p_shortage_10'])}} in 2035.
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
tables below are rendered from the archive file for release {{_fj['extra']['predictions_release']}}, and a unit test fails if the
model changes without a new release. Earlier releases' files are kept unchanged for scoring; drafts labelled v1.4 were revised
before publication and are kept for transparency.
Like every result in this report, they are conditioned on what is already known
({{x['predictions_meta']['conditioned_on']}}), state how they will be resolved, and will be scored by {{x['predictions_meta']['scoring']}}. This release's are:

{{predictions_md()}}

{{anchor('repro')}}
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
{{mkt['n_obs']}} measurements linked to the imbalance by stated equations, fitted by MCMC; separate shortage- and surplus-side
limits, the surplus side capped by the imaging non-radiologists read; productivity era split at 2003/2004 where measured; speed,
limits, today's balance and adjustment state drawn jointly; pay response estimated in the same fit; rolling-origin backtest with
refits (§6.3, §4.7, §9.2). *Adoption:* half-time fitted to four precedents, 4.4 years instead of 5.5 (§4.3). *AI regimes:*
weights from the Longitudinal Expert AI Panel, 26/40/13/21 instead of 15/55/18/12 (§4.6); prior sets for mid-2025
superforecasters and the AI Futures Project. Together these raise the 2045 oversupply probability from 17% to 27%, mostly
through the regime weights. v1.9 (November 2026): fixes from an external review (GPT 6.2 Astra; `audit/`). The market fit now runs
{{mkt['main']['ensembles']}} independently started ensembles with a {{f"{mkt['main']['burn']:,}"}}-step burn-in and checks convergence across them
(the earlier fit had not converged: the median adjustment speed fell from about 0.23 to {{num(mkt['main']['lam']['p50'])}}); the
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

<!-- REFERENCES -->

---

<a name="appendix-a"></a>
## Appendix A. Full parameter table

E = empirical, A = anchored, S = subjective. Loadings are on $z_{AI}$ (AI progress), $z_{reg}$ (regulatory friction) and
$z_{dem}$ (appetite for imaging).

{{params_md()}}

Task-share Dirichlet (concentration 80): interpretation 0.42, drafting/measurement 0.18, consultation 0.13, administration
0.15, procedures 0.12 [@langlotz_2025; @dhanoa_2013].
