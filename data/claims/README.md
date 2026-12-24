# Medicare claims check: derived tables

Small tables behind `model/claims.py` (report §6.4), built from public CMS and AHRQ files by `tools/build_claims.py`. The raw
files (about 19 GB, streamed) are not kept in the repository. These tables do not feed the main forecast; they test three of
its inputs and supply the claims-based alternatives in §8.4.

| File | What it holds | Source |
|---|---|---|
| `imaging_by_reader.csv` | Medicare Part B fee-for-service imaging, 2010–2025, by modality and by reader (radiologist or other clinician): services, and work at 2025 RVUs in every year | Physician/Supplier Procedure Summary; fee-schedule RVU files |
| `medicare_by_year.csv` | Beneficiaries, an index of the work expected from their changing ages, radiologists' work for all services, and the cumulative shift in radiologists' share with modality or exam code held fixed | the same, and Medicare Monthly Enrollment |
| `advantage_vs_ffs.csv` | Imaging services per 1,000 people, Medicare Advantage against fee-for-service, 2016–2023 | CMS Program Statistics |
| `meps_work_per_person.csv`, `meps_trend.csv` | Age-standardized imaging work per person at office, outpatient and emergency visits, 2013–2023, and its trend with survey-design standard errors (200 bootstrap replicates) | Medical Expenditure Panel Survey |
| `paid_ai.csv` | Medicare services for AI tools with their own billing codes, and the exams they attach to | Physician/Supplier Procedure Summary |
| `constants.json` | Work RVUs per exam used to weight the survey, and the share of imaging work done for people 65 and over | derived |

Reading them:

* **Radiologist** means specialty 30 (diagnostic), 94 (interventional) or 36 (nuclear medicine). Technical-component lines are
  dropped, so each read counts once. Denied services are subtracted.
* **Privacy.** CMS withholds counts under 11 beneficiaries but not payments; those services (about 4% of payment, stable
  over time) are recovered at the code's average payment.
* **Fixed weights.** Every year is valued at 2025 work RVUs, so growth reflects more and different exams, not changed fees.
  Retired codes take the nearest year's value.
* **Coverage.** Fee-for-service only: 33 million people in 2013, 28 million in 2025. Medicare Advantage plans' imaging grew at least
  as fast (`advantage_vs_ffs.csv`), so the trend is not produced by who left.
* **MEPS** leaves out hospital stays, combines CT with MRI, and was redesigned in 2018, which may have raised reported visits.
  Trends are given with and without a level shift that year.
