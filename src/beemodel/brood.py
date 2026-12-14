import numpy as np
from numpy.typing import NDArray

from beemodel import config
from beemodel.weather import T

# Day length


def D(n: NDArray[np.int_]) -> NDArray[np.float64]:
    delta_n = np.arcsin(
        0.39795 * np.cos(0.2163108 + 2 * np.arctan(0.9671396 * np.tan(0.0086 * (n % 365 - 185))))
    )
    D_n: NDArray[np.float64] = 24 - 24 / np.pi * np.arccos(
        (np.sin(np.radians(0.8333)) + np.sin(np.radians(config.lat)) * np.sin(delta_n))
        / (np.cos(np.radians(config.lat)) * np.cos(delta_n))
    )
    return D_n


# Egg-laying rate


def E(n: int, N_f: float) -> float:
    if n < 0:
        return 0.0
    D_n = float(D(np.array([n]))[0])
    return float(
        config.E_max
        * min(1, max(0, -0.0006 * T(n) ** 2 + 0.05 * T(n) + 0.021))
        * min(1, max(0, 7.889 * np.log10(0.1 * (D_n + 0.3))))
        * min(1, max(0, 0.672 * np.log10(0.001 * N_f + 1)))
    )


# Eggs


def N_e(e_0: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.convolve(e_0, config.S_e ** np.arange(config.t_e))[: len(e_0)]


def l_0(e_0: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.convolve(e_0, np.r_[np.zeros(config.t_e), config.S_e**config.t_e])[: len(e_0)]


# Larvae


def N_l(e_0: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.convolve(l_0(e_0), config.S_l ** np.arange(config.t_l))[: len(e_0)]


def p_0(e_0: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.convolve(l_0(e_0), np.r_[np.zeros(config.t_l), config.S_l**config.t_l])[: len(e_0)]


# Pupae


def N_p(e_0: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.convolve(p_0(e_0), config.S_p ** np.arange(config.t_p))[: len(e_0)]


def w_0(e_0: NDArray[np.float64]) -> NDArray[np.float64]:
    return np.convolve(p_0(e_0), np.r_[np.zeros(config.t_p), config.S_p**config.t_p])[: len(e_0)]
