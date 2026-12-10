from pathlib import Path

import numpy as np
from scipy.optimize import minimize

data = Path(__file__).parents[2] / "data"

# Colin et al. 2022

k_d, T_d, y_d = np.loadtxt(data / "colin2022_bee_days.csv", delimiter=",", skiprows=1).T


def ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    z_d = beta[0] + beta[1] * k_d + beta[2] * T_d
    return float(np.sum(y_d * z_d - np.log1p(np.exp(z_d))))


def neg_ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    return -ell(beta)


beta = minimize(neg_ell, np.zeros(3)).x

# Huang and Robinson 1996

x_c, y_c = np.loadtxt(data / "huang1996_fig2.csv", delimiter=",", skiprows=1).T / 100
beta_3, alpha = np.polyfit(x_c, np.log(y_c), 1)
x_bar = 1 / (1 + 2.3)


def h_w(k: int, T_i: float, x_i: float) -> float:
    z = beta[0] + beta[1] * k + beta[2] * T_i + beta_3 * (x_i - x_bar)
    return float(1 / (1 + np.exp(-z)))
