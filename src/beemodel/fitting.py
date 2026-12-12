from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

data = Path(__file__).parents[2] / "data"

# Prado et al. 2020

k_d, T_d, y_d = np.loadtxt(data / "prado2020_bee_days.csv", delimiter=",", skiprows=1).T


def ell(p: NDArray[np.float64]) -> float:
    m_k, b_k, m_T, b_T = p
    h_d = (m_T * T_d + b_T) / (1 + np.exp(-(m_k * k_d + b_k)))
    return float(np.sum(y_d * np.log(h_d) + (1 - y_d) * np.log(1 - h_d)))


def neg_ell(p: NDArray[np.float64]) -> float:
    return -ell(p)


m_k, b_k, m_T, b_T = minimize(
    neg_ell, np.array([0.5, -6.0, 0.002, -0.03]), method="Nelder-Mead", options={"maxiter": 4000}
).x

# Huang and Robinson 1996

r_c, y_c = np.loadtxt(data / "huang1996_fig2.csv", delimiter=",", skiprows=1).T / 100
m_r, b_r = np.polyfit(r_c, np.log(y_c), 1)
r_bar = 1 / (1 + 2.3)

# Worker-to-forager curve


def g_T(T: float) -> float:
    return float(m_T * T + b_T)


def g_r(r: float) -> float:
    return float(np.exp(m_r * (r - r_bar)))


def h_w(k: int, T: float, r: float) -> float:
    return float(g_T(T) * g_r(r) / (1 + np.exp(-(m_k * k + b_k))))
