from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

data = Path(__file__).parents[2] / "data"

# Prado et al. 2020

k_d, T_d, y_d = np.loadtxt(data / "prado2020_bee_days.csv", delimiter=",", skiprows=1).T


def ell(p: NDArray[np.float64]) -> float:
    c_0, c_1, k_0, s = p
    h_d = (c_0 + c_1 * (T_d - 65)) / (1 + np.exp(-(k_d - k_0) / s))
    return float(np.sum(y_d * np.log(h_d) + (1 - y_d) * np.log(1 - h_d)))


def neg_ell(p: NDArray[np.float64]) -> float:
    return -ell(p)


c_0, c_1, k_0, s = minimize(neg_ell, np.array([0.09, 0.003, 15, 2.5]), method="Nelder-Mead").x

# Huang and Robinson 1996

r_c, y_c = np.loadtxt(data / "huang1996_fig2.csv", delimiter=",", skiprows=1).T / 100
c_2, alpha = np.polyfit(r_c, np.log(y_c), 1)
r_bar = 1 / (1 + 2.3)

# Worker-to-forager curve


def m_k(k: int) -> float:
    return float(1 / (1 + np.exp(-(k - k_0) / s)))


def m_T(T: float) -> float:
    return float(c_0 + c_1 * (T - 65))


def m_r(r: float) -> float:
    return float(np.exp(c_2 * (r - r_bar)))


def h_w(k: int, T: float, r: float) -> float:
    return min(1.0, m_k(k) * m_T(T) * m_r(r))
