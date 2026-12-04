"""Seasonal egg laying, Torres et al. (2015) Eqs 14 and 32 (from Schmickl & Crailsheim)."""

import math

from beemodel.parameters import Parameters


def s(t: float, x: tuple[float, float, float, float, float]) -> float:
    """Seasonal factor s(t), between 0 (no laying) and 1 (peak laying).

    t is the day of year, with t = 1 on Jan 1; it may run past 365, so it is wrapped.
    x holds the shape constants x1..x5.
    """
    x1, x2, x3, x4, x5 = x
    d = t % 365
    # Spring rise: 1 - rising = falls from 1 toward 0 as spring goes on.
    # It is near 1 in January and near 0 by May.
    spring = 1 - 1 / (1 + x1 * math.exp(-2 * d / x2))
    # Autumn fall: near 0 until summer, rises to 1 after about day x4 (early June).
    autumn = 1 / (1 + x3 * math.exp(-2 * (d - x4) / x5))
    # Laying is low whenever either "winter-like" term is large.
    return 1 - max(spring, autumn)


def B0(t: float, p: Parameters) -> float:
    """Worker eggs laid per day on day t: E0 * s(t), less the drone share.

    With p.seasonal False, the rate is the constant E0 (as in Section 2.6 and Table 4).
    """
    base = p.E0 * s(t, p.x) if p.seasonal else p.E0
    return base * (1 - p.drone_frac)
