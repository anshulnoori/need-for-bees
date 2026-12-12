from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

data = Path(__file__).parents[2] / "data"

# Prado et al. 2020

k_d, T_d, y_d = np.loadtxt(data / "prado2020_bee_days.csv", delimiter=",", skiprows=1).T


def ell(p: NDArray[np.float64]) -> float:
    beta_0, beta_1, beta_2, beta_3 = p
    h_d = 1 / (1 + np.exp(-(beta_0 + beta_1 * k_d))) * (beta_2 + beta_3 * T_d)
    return float(np.sum(y_d * np.log(h_d) + (1 - y_d) * np.log(1 - h_d)))


def neg_ell(p: NDArray[np.float64]) -> float:
    return -ell(p)


beta_0, beta_1, beta_2, beta_3 = minimize(
    neg_ell, np.array([-6.0, 0.5, -0.03, 0.002]), method="Nelder-Mead", options={"maxiter": 4000}
).x

# Huang and Robinson 1996

r_c, y_c = np.loadtxt(data / "huang1996_fig2.csv", delimiter=",", skiprows=1).T / 100
beta_4, beta_5 = np.polyfit(r_c, np.log(y_c), 1)
r_bar = 1 / (1 + 2.3)

# Worker-to-forager curve


def h_w(k: int, T: float, r: float) -> float:
    return float(
        1
        / (1 + np.exp(-(beta_0 + beta_1 * k)))
        * (beta_2 + beta_3 * T)
        * np.exp(beta_4 * (r - r_bar))
    )
