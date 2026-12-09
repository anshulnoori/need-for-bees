from pathlib import Path
from typing import Final

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.stats import norm

data: Final = Path(__file__).parents[2] / "data"

# Brood development times

mu_e: Final = 72.93
sigma_e: Final = 2.04
mu_l: Final = 114.5
sigma_l: Final = 4.3
t_r, n_r = np.loadtxt(data / "oddie2018_table1.csv", delimiter=",", skiprows=1).T
mu_p: Final = float(np.sum(n_r * (t_r + 4)) / np.sum(n_r))
sigma_p: Final = float(np.sqrt(np.sum(n_r * (t_r + 4 - mu_p) ** 2) / np.sum(n_r)))


def h(mu: float, sigma: float) -> NDArray[np.float64]:
    Phi = norm.cdf((24 * (np.arange(17) - 0.5) - mu) / sigma)
    h_x: NDArray[np.float64] = np.divide(
        Phi[1:] - Phi[:-1], 1 - Phi[:-1], out=np.ones(16), where=Phi[:-1] < 1
    )
    return h_x


h_e: Final = h(mu_e, sigma_e)
h_l: Final = h(mu_l, sigma_l)
h_p: Final = h(mu_p, sigma_p)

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
