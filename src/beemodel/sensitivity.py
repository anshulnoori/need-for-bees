"""Requirement 2: which inputs change the colony size the most.

Torres et al. (2015) Section 3.1 varies one input at a time and plots the colony;
elasticities put those changes on one scale so the inputs can be ranked.
"""

from collections.abc import Callable, Iterable

from beemodel.parameters import Parameters

Metric = Callable[[Parameters], float]
"""A model output as a function of the inputs, e.g. lambda p: peak_adults(simulate(p))."""


def elasticity(metric: Metric, name: str, step: float = 0.1, p: Parameters | None = None) -> float:
    """Percent change in the metric per percent change in input `name`.

    Suggested definition (central difference): run the metric with the input at
    (1 + step) and (1 - step) times its base value, then
        elasticity = (M_up - M_down) / (2 * step * M_base).
    An elasticity of -1 means a 10% rise in the input lowers the output by about 10%.
    """
    raise NotImplementedError


def elasticities(
    metric: Metric, names: Iterable[str], step: float = 0.1, p: Parameters | None = None
) -> dict[str, float]:
    """Elasticity of the metric for each input in `names`, largest magnitude first."""
    raise NotImplementedError
