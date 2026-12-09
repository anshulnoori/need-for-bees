from pathlib import Path
from typing import Final

import numpy as np
from scipy.optimize import minimize

data: Final = Path(__file__).parents[2] / "data"

# Age at first foraging

k_d, T_d, y_d = np.loadtxt(data / "colin2022_bee_days.csv", delimiter=",", skiprows=1).T


def ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    z_d = beta[0] + beta[1] * k_d + beta[2] * T_d
    return float(np.sum(y_d * z_d - np.log1p(np.exp(z_d))))


def neg_ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    return -ell(beta)


beta: Final = minimize(neg_ell, np.zeros(3)).x


def h_w(k: int, T_i: float) -> float:
    return float(1 / (1 + np.exp(-(beta[0] + beta[1] * k + beta[2] * T_i))))
