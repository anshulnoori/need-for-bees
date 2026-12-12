from pathlib import Path

import numpy as np
from scipy.optimize import minimize

data = Path(__file__).parents[2] / "data"

# Prado et al. 2020

k_d, T_d, y_d = np.loadtxt(data / "prado2020_bee_days.csv", delimiter=",", skiprows=1).T


def ell(c: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    h_d = (c[0] + c[1] * (T_d - 65)) / (1 + np.exp(-(k_d - c[2]) / c[3]))
    return float(np.sum(y_d * np.log(h_d) + (1 - y_d) * np.log(1 - h_d)))


def neg_ell(c: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    return -ell(c)


c_0, c_1, k_0, s = minimize(neg_ell, np.array([0.09, 0.003, 15, 2.5]), method="Nelder-Mead").x


def h_w(k: int, T_i: float) -> float:
    return float((c_0 + c_1 * (T_i - 65)) / (1 + np.exp(-(k - k_0) / s)))


# Huang and Robinson 1996

r_c, y_c = np.loadtxt(data / "huang1996_fig2.csv", delimiter=",", skiprows=1).T / 100
beta_3, alpha = np.polyfit(r_c, np.log(y_c), 1)
r_bar = 1 / (1 + 2.3)
