from pathlib import Path

import numpy as np
from scipy.optimize import minimize

data = Path(__file__).parents[2] / "data"

# Colin et al. 2022, Warren et al. 2024, Prado et al. 2020

colin, warren, prado = (
    np.loadtxt(data / f"{name}_bee_days.csv", delimiter=",", skiprows=1)
    for name in ("colin2022", "warren2024", "prado2020")
)
k_d, T_d, y_d = np.r_[colin, warren, prado].T
q_d = np.r_[np.zeros(len(colin) + len(warren)), np.ones(len(prado))]


def ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    z_d = beta[0] + beta[1] * k_d + beta[2] * T_d + beta[3] * q_d + beta[4] * np.log(k_d + 1)
    return float(np.sum(y_d * z_d - np.logaddexp(0, z_d)))


def neg_ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    return -ell(beta)


beta_0, beta_1, beta_2, beta_4, beta_5 = minimize(neg_ell, np.zeros(5)).x

# Huang and Robinson 1996

r_c, y_c = np.loadtxt(data / "huang1996_fig2.csv", delimiter=",", skiprows=1).T / 100
beta_3, alpha = np.polyfit(r_c, np.log(y_c), 1)
r_bar = 1 / (1 + 2.3)


def h_w(k: int, T_i: float, r_i: float) -> float:
    z = beta_0 + beta_1 * k + beta_5 * np.log(k + 1) + beta_2 * T_i + beta_3 * (r_i - r_bar)
    return float(1 / (1 + np.exp(-z)))
