"""Castes as sums over daily age classes B_i, Torres et al. (2015) Table 7."""

from dataclasses import dataclass

import numpy as np

from beemodel.parameters import Parameters


@dataclass(frozen=True)
class Castes:
    """Bees in each caste. Values are numbers, or arrays with one entry per time step.

    N (nurses) and Q (processors, ages 31-41, Eq 16) are subsets of H.
    """

    E: np.ndarray | float  # eggs
    L: np.ndarray | float  # larvae
    P: np.ndarray | float  # pupae
    N: np.ndarray | float  # nursing bees
    Q: np.ndarray | float  # processing bees
    H: np.ndarray | float  # hive bees
    F: np.ndarray | float  # foragers

    @property
    def T(self) -> np.ndarray | float:
        """All bees, brood and adult: T = E + L + P + H + F."""
        return self.E + self.L + self.P + self.H + self.F

    @property
    def adults(self) -> np.ndarray | float:
        return self.H + self.F


def caste_totals(B: np.ndarray, p: Parameters) -> Castes:
    """Sum the age classes into castes.

    B holds B_1..B_55 along its last axis (B[..., 0] is B_1, eggs on their first day),
    so B may be one state or a whole run. The day ranges follow from n_egg..n_forager;
    take the N and Q ranges from Table 7 and Eq 16.
    """
    raise NotImplementedError
