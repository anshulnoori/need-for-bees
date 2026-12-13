import numpy as np
from numpy.typing import NDArray

from beemodel import config, start
from beemodel.weather import T

# Egg-laying rate


def D(n: NDArray[np.int_]) -> NDArray[np.float64]:
    delta_n = np.arcsin(
        0.39795 * np.cos(0.2163108 + 2 * np.arctan(0.9671396 * np.tan(0.0086 * (n % 365 - 185))))
    )
    D_n: NDArray[np.float64] = 24 - 24 / np.pi * np.arccos(
        (np.sin(np.radians(0.8333)) + np.sin(np.radians(config.lat)) * np.sin(delta_n))
        / (np.cos(np.radians(config.lat)) * np.cos(delta_n))
    )
    return D_n


def E(n: int) -> float:
    D_n = float(D(np.array([n]))[0])
    return float(
        2000
        * min(1, max(0, -0.0006 * T(n) ** 2 + 0.05 * T(n) + 0.021))
        * min(1, max(0, 7.889 * np.log10(0.1 * (D_n + 0.3))))
    )


# Eggs


def e_0(days: int) -> NDArray[np.float64]:
    if config.manual:
        return np.concatenate([start.e_0_before(), [E(n) for n in range(1, days)]])
    return np.array([E(n) for n in range(-(config.t_e + config.t_l + config.t_p), days)])


def N_e(days: int) -> NDArray[np.float64]:
    x = e_0(days)
    return np.convolve(x, config.S_e ** np.arange(config.t_e))[: x.size][-days:]


def l_0(days: int) -> NDArray[np.float64]:
    x = e_0(days)
    return np.convolve(x, np.r_[np.zeros(config.t_e), config.S_e**config.t_e])[: x.size]


# Larvae


def N_l(days: int) -> NDArray[np.float64]:
    x = l_0(days)
    return np.convolve(x, config.S_l ** np.arange(config.t_l))[: x.size][-days:]


def p_0(days: int) -> NDArray[np.float64]:
    x = l_0(days)
    return np.convolve(x, np.r_[np.zeros(config.t_l), config.S_l**config.t_l])[: x.size]


# Pupae


def N_p(days: int) -> NDArray[np.float64]:
    x = p_0(days)
    return np.convolve(x, config.S_p ** np.arange(config.t_p))[: x.size][-days:]


def w_0(days: int) -> NDArray[np.float64]:
    x = p_0(days)
    return np.convolve(x, np.r_[np.zeros(config.t_p), config.S_p**config.t_p])[: x.size][-days:]
