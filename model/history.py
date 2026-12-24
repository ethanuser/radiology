"""Radiology's own history, 1995-2026: the growth drivers and the supply check.

The job-market reconstruction, the fit of the market adjustment, the pay response and the backtest are in
model/market_fit.py, which fits the drivers below jointly with measured job-market indicators (data/market_indicators.csv).
Through v1.7 this module fitted the same accounting to eight judgment-coded "episode bands"; v1.8 replaced them with the
measurements the bands were coded from.

Drivers. Supply ÷ demand evolves by accounting,
    ln R*(t) = ln R*(t-1) + [headcount growth + capacity per radiologist - demographics - per-person work] in year t,
with each era's growth rate a range set from published series (DRIVERS). The ranges were set in 2026 with the outcomes known.

Supply check. The model's cohort machinery, run backward, against measured headcount growth and exit rates.
"""
from __future__ import annotations

import numpy as np


Y0, Y1 = 1995, 2026
YH = np.arange(Y0, Y1 + 1)

# ------------------------------------------------------------------------------------------------ inputs (%/yr ranges)
# Year t's rate applies from t-1 to t. Ranges are uniform; one draw per era per future.
DRIVERS = {
    # population growth (≈1.2%/yr in the late 1990s falling to ≈0.5%/yr) plus aging (≈0.3-0.5%/yr more imaging work)
    "demo": [(1995, 1999, 1.3, 1.7), (2000, 2010, 1.1, 1.5), (2011, 2019, 0.9, 1.3), (2020, 2026, 0.7, 1.1)],
    # radiologist work per person (volume x complexity): Medicare radiologist volume +3.4%/yr 1998-2005 and +0.8%/yr
    # 2005-2008, with complexity adding ≈1.6%/yr; professional RVU rates fell 2009-2014; use stabilized by 2016; growth since
    "work": [(1995, 1999, 2.5, 6.0), (2000, 2005, 2.5, 6.5), (2006, 2008, -0.5, 2.0), (2009, 2014, -3.0, 0.0),
             (2015, 2019, 0.0, 2.5), (2020, 2021, -1.0, 1.0), (2022, 2026, 0.5, 3.0)],
    # work capacity per radiologist (PACS, voice recognition, teleradiology). Measured RVUs per FTE rose ≈4%/yr in 1992-2003
    # and ≈2.4%/yr in 2003-2007 (10% after 2002-03); work per hour rose ≈15% in 2000-2003 alone, with hours ≈+2%, which is how
    # the 2000 shortage eased (Sunshine and Meghea 2006). Eras split at those measured dates (v1.8). Flat 2018-2024.
    "prod": [(1995, 1999, 1.0, 3.5), (2000, 2003, 3.5, 6.0), (2004, 2008, 1.5, 3.5), (2009, 2017, 0.0, 2.0),
             (2018, 2026, -0.5, 1.0)],
    # practicing radiologists (FTE): +39% 1995-2011; +12% 2010-2022; recent pipeline growth
    "supply": [(1995, 2010, 1.5, 2.4), (2011, 2022, 0.5, 1.5), (2023, 2026, 0.6, 1.5)],
}
DRIVER_LABELS = {"demo": "Population and aging", "work": "Radiologist work per person",
                 "prod": "Work capacity per radiologist", "supply": "Practicing radiologists"}
DRIVER_SOURCES = {
    "demo": ["census_pop", "christensen_util"],
    "work": ["levin_2011", "bhargavan_2009", "levin_2017", "hong_2020", "christensen_util", "zamani_2026"],
    "prod": ["bhargavan_2009", "sunshine_meghea_2006", "zamani_2026"],
    "supply": ["rosenkrantz_2016", "malhotra_2026", "christensen_supply"],
}
# Supply check targets
HEADCOUNT = [dict(years=(1995, 2011), growth=0.392, split="train", source="rosenkrantz_2016"),
             dict(years=(2010, 2022), growth=0.12, split="validate", source="malhotra_2026")]
EXIT_RATES = [dict(year=2014, rate=0.011, split="train"), dict(year=2019, rate=0.020, split="train"),
              dict(year=2022, rate=0.025, split="validate")]  # Medicare radiologists' unadjusted exit rate (rula_2026)

HALF_LIFE = (6.0, 20.0)
SD_G0, SD_GINF, SD_PROD = 0.76, 0.5, 0.75  # v1.5 spreads: per-person + complexity growth now; long run; capacity (judgment)


# ------------------------------------------------------------------------------------------------ 1. supply check
def supply_check() -> dict:
    """Headcount growth, exit rates, career length and the flat-positions projection implied by the cohort machinery:
    v1.9's (flat entry before 1995, fixed hazard) and v2.0's (fitted in model/supply_fit.py, used by the forecast)."""
    from . import supply_fit as sf
    v19 = sf.evaluate(36.0, 0.004, 3.0, 1.0, 1980)
    v20 = sf.fit()
    rows = dict(headcount=[], exits=[])
    for k, h in enumerate(sf.HEADCOUNT):
        rows["headcount"].append(dict(years=h["years"], growth=h["growth"], source=h["source"],
                                      v19=v19["headcount"][k], v20=v20["headcount"][k]))
    for k, e in enumerate(sf.EXIT_RATES):
        rows["exits"].append(dict(year=e["year"], rate=e["rate"], v19=v19["exits"][k], v20=v20["exits"][k]))
    rows.update(career=dict(lo=sf.CAREER[0], hi=sf.CAREER[1], v19=v19["career"], v20=v20["career"]),
                flat_2055=dict(target=sf.CHRISTENSEN_FLAT_2055, v19=v19["flat_2055"], v20=v20["flat_2055"]),
                fit=v20["params"], loss=dict(v19=v19["loss"], v20=v20["loss"]), retire_hazard=sf.H_RET)
    return rows


def run() -> dict:
    sup = supply_check()
    return dict(supply=sup, drivers_meta={k: dict(label=DRIVER_LABELS[k], sources=DRIVER_SOURCES[k], eras=v)
                                          for k, v in DRIVERS.items()})
