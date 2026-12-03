"""Time-dependent colony, Torres et al. (2015) Section 2.

The state is the 55 daily age classes B_1..B_55 plus the food reserve f in grams.
Eq 13 moves bees from each age class to the next at the survival rate S_i; Eq 19
updates f. The paper solves them with Euler's method (Eqs 29-31).
"""

from dataclasses import dataclass

import numpy as np

from beemodel.castes import Castes, caste_totals
from beemodel.parameters import Parameters


@dataclass(frozen=True)
class Simulation:
    """Output of one run, one row per time step."""

    p: Parameters
    t: np.ndarray  # day of year at each step (counts past 365 in a run that crosses New Year)
    B: np.ndarray  # shape (steps, 55): B_i at each step
    f: np.ndarray  # food reserve, g

    def castes(self) -> Castes:
        return caste_totals(self.B, self.p)


def initial_state(p: Parameters) -> tuple[np.ndarray, float]:
    """B_1..B_55 and f on day p.t0: p.H_init hive bees and p.f_init grams of food.

    How to spread the hive bees over the hive ages is an assumption; state it.
    """
    raise NotImplementedError


def derivatives(t: float, B: np.ndarray, f: float, p: Parameters) -> tuple[np.ndarray, float]:
    """dB_i/dt for every age class (Eq 13) and df/dt (Eq 19) on day t.

    The parts of the paper to decide on, in the order they act:
      1. B0(t) feeds B_1; winter stops laying and foraging.
      2. Survival rates S_i by caste (Table 3), with winter hive-bee survival.
      3. Larval survival times r**alpha when nurses are short (Eqs 8-9).
      4. Survival times S_L, S_H, S_F when food runs short (Section 2.2).
      5. Hive-bee maturation sped up or slowed by a_i (pheromones, Eqs 22-28).
      6. Food: foragers bring in p grams each, castes eat C grams each (Eq 19).
    Start with 1, 2 and 6; add the others one at a time and check each.
    """
    raise NotImplementedError


def simulate(p: Parameters | None = None, **changes: float) -> Simulation:
    """Run from day p.t0 for p.days days with time step p.dt.

    `simulate()` uses the defaults; `simulate(S_forager=0.9)` changes one input.
    """
    raise NotImplementedError


def peak_adults(sim: Simulation) -> float:
    """Largest adult population (H + F) in the run."""
    raise NotImplementedError


def foragers_on_day(sim: Simulation, day: float) -> float:
    """Foragers F on a given day of year, such as the first day of bloom."""
    raise NotImplementedError
