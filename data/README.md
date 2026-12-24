# Measured inputs

The Medicare claims tables, which check the model but do not feed the main forecast, are in [`claims/`](claims/README.md).

Every number the model is fitted to, one row per number, with its source key (see `model/references.py`) and how it was read.
`python -m model.calibrate` turns these files into `model/calibration.json`; a test fails if a file changes without a refit.

## `market_indicators.csv`: radiology's job market, 1995–2025

Fitted by `model/market_fit.py` to the unobserved imbalance x = ln(demand ÷ supply) of radiologist FTEs.

| Series | Why it is included | Link to x | Error and why |
|---|---|---|---|
| Job listings per job seeker, ACR placement service (1995–2008) | The only long series that measures both sides of the market: vacancies and seekers. It tracked total jobs available (r = 0.76) and relative income in 1990–1998 (sunshine_2002). | Beveridge curve: V − U = x and V·U = f², so ln(V/U) = 2 asinh(x / 2f). One parameter, f, the share of positions open (and of radiologists looking) at balance. | 0.25 in logs: one placement service at one annual meeting; 0.30 where the value is a range or comes from article text rather than an abstract. |
| Desired workload, ACR surveys (2003, 2007) | The only direct measure in FTE units: how much more or less work radiologists wanted if income moved in proportion. It sets the scale of every other series. | Measures ln(supply ÷ demand) directly. | 1.2 points: survey sampling plus the assumption that desired hours reveal the imbalance. |
| Job advertisements in AJR and Radiology (1998–2002) | A vacancy count over the turn into and out of the 2000 shortage, where the listings series has a gap (2001). | ln ads = a + ln(V ÷ f) + ln(workforce). | 0.15 in logs. Later years are excluded: print ads moved online and the academic share rose, so the index drifts for unrelated reasons. |
| Hires per graduate, ACR workforce surveys (2011–2018) | Covers the 2012–13 surplus and the 2015–2018 recovery, which no other series measures. | ln(hires ÷ 1,200) = c + 0.5 ln(V ÷ U): a graduate's job-finding rate rises with tightness with elasticity ≈ 0.5, the standard matching-function estimate. c is fitted. | 0.12 in logs for reported hires (the surveys extrapolate from about a third of practices); 0.15–0.20 for derived or projected values. |
| Relative pay growth (2006, 2010, 2014, 2022, 2024, 2025) | The only quantitative signal for the current shortage, and the basis of the pay readout. | Radiologists' pay growth minus comparison physicians' = β × x(previous year). | 2 points: survey sampling and a comparison group that changes between sources. |

Not used, and why: academic vacancies per department (academia had its own persistent shortage, so it measures a segment);
NRMP fill rates (they respond to students' perceptions with a lag and only fall in a surplus); ACR job-board listings after
2010 (their growth mostly reflects the board's adoption); surveys reporting the share of practices "understaffed" (no stable
link to an FTE gap).

Derived rows are marked in the notes: 1998 and 2000 advertisements, 2015 hires, and the 1990s minimum of listings per seeker,
whose year the papers do not state (read as the minimum over 1995–1997).

## `diffusion.csv`: how fast paid technologies spread

Fitted by `model/diffusion.py` to set hospital adoption of AI-first reading after it becomes permitted and paid for.

| Technology | Clock starts | Why it is in the reference class |
|---|---|---|
| CAD for screening mammography | Medicare payment, April 2001 | Software added to a radiologist's read, paid separately: the closest precedent for a paid AI tool. |
| Hospital EHRs | HITECH Act, February 2009 | Software adopted under a federal subsidy and later a penalty: an upper bound on speed under strong policy push. |
| Breast tomosynthesis | Category I CPT code, January 2015 | Imaging technology paid extra, partly software, partly capital. |
| Digital mammography | Medicare payment codes, 2002 | Capital equipment replacing film: a lower bound on speed. |

Points with uncertain denominators or read from slides have wider errors. The two capital-equipment cases spread out the class;
AI-first reading is software, but unlike all four it takes billable work from the radiologists who would adopt it.

## `ai_forecasts.csv`: AI-progress forecasts

The Forecasting Research Institute's Longitudinal Expert AI Panel: probabilities of slow, moderate and rapid AI progress by the
end of 2030. The model's regime weights average the latest wave's experts and superforecasters and map slow → stall,
rapid → transformative, and moderate → trend and fast in a 55:18 split (a judgment). The public's forecasts and the earlier wave
are kept for comparison; the earlier wave's superforecasters are one of the alternative prior sets in report §8.4.
