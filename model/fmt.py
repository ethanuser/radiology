"""Formatting shared by figures and tables."""
from __future__ import annotations

import numpy as np


def largest_remainder(shares) -> list[int]:
    """Whole percentages that sum to 100 (largest-remainder rounding), so a figure's legend and a table's column agree
    and add up: e.g. 26.50 / 39.66 / 13.06 / 20.78 -> 26 / 40 / 13 / 21."""
    x = np.asarray(shares, dtype=float)
    x = 100 * x / x.sum()
    base = np.floor(x).astype(int)
    for i in np.argsort(-(x - base))[: 100 - base.sum()]:
        base[i] += 1
    return base.tolist()
