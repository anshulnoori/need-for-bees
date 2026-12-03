"""Seasonal egg laying, Torres et al. (2015) Eqs 14 and 32 (from Schmickl & Crailsheim)."""

from beemodel.parameters import Parameters


def s(t: float, x: tuple[float, float, float, float, float]) -> float:
    """Seasonal factor s(t), between 0 (no laying) and 1 (peak laying).

    t is the day of year, with t = 1 on Jan 1; it may run past 365, so wrap it.
    x holds the shape constants x1..x5.
    """
    raise NotImplementedError


def B0(t: float, p: Parameters) -> float:
    """Worker eggs laid per day on day t: E0 * s(t), less the drone share.

    With p.seasonal False, the rate is the constant E0 (as in Section 2.6 and Table 4).
    """
    raise NotImplementedError
