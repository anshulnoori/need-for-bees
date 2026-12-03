"""Steady-state colony, Torres et al. (2015) Section 1, Eqs 1-6.

With a constant egg rate E0 and constant daily survival rates, each age class is the
one before it times a survival rate, so caste sizes are sums of geometric series.
"""

from beemodel.castes import Castes
from beemodel.parameters import Parameters


def steady_state(p: Parameters) -> Castes:
    """Long-run number of bees in each caste, without seasons, pheromones, or food limits."""
    raise NotImplementedError
