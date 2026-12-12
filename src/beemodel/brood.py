import numpy as np
from numpy.typing import NDArray

from beemodel.temperature import T

# Egg-laying rate

lat = np.radians(38.5350)


def D(n: NDArray[np.int_]) -> NDArray[np.float64]:
    delta_n = np.arcsin(
        0.39795 * np.cos(0.2163108 + 2 * np.arctan(0.9671396 * np.tan(0.0086 * (n % 365 - 185))))
    )
    D_n: NDArray[np.float64] = 24 - 24 / np.pi * np.arccos(
        (np.sin(np.radians(0.8333)) + np.sin(lat) * np.sin(delta_n))
        / (np.cos(lat) * np.cos(delta_n))
    )
    return D_n


def E(n: int) -> float:
    if n < 0:
        return 0.0
    D_n = float(D(np.array([n]))[0])
    return float(
        2000
        * min(1, max(0, -0.0006 * T(n) ** 2 + 0.05 * T(n) + 0.021))
        * min(1, max(0, 7.889 * np.log10(0.1 * (D_n + 0.3))))
    )


# Eggs

S_e = 0.97
t_e = 3


def e_0(days: int) -> NDArray[np.float64]:
    return np.array([E(n) for n in range(days)])


def N_e(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), S_e ** np.arange(t_e))[:days]


def l_0(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), np.r_[np.zeros(t_e), S_e**t_e])[:days]


# Larvae

S_l = 0.99
t_l = 5


def N_l(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), S_l ** np.arange(t_l))[:days]


def p_0(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), np.r_[np.zeros(t_l), S_l**t_l])[:days]


# Pupae

S_p = 0.999
t_p = 12


def N_p(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), S_p ** np.arange(t_p))[:days]


def w_0(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), np.r_[np.zeros(t_p), S_p**t_p])[:days]
