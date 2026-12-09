from typing import Final

import numpy as np
from numpy.typing import NDArray

from beemodel.fitting import h_e, h_l, h_p

# Convolution weights


def stay(S: float, h_x: NDArray[np.float64]) -> NDArray[np.float64]:
    k = np.arange(len(h_x))
    s_x: NDArray[np.float64] = S**k * np.r_[1.0, np.cumprod(1 - h_x[1:])]
    return s_x


def move(S: float, h_x: NDArray[np.float64]) -> NDArray[np.float64]:
    m_x: NDArray[np.float64] = np.r_[0.0, S * h_x[1:] * stay(S, h_x)[:-1]]
    return m_x


# Eggs

S_e: Final = 0.97


def E(i: int) -> float:
    return 1500.0 if i >= 0 else 0.0


def e_0(days: int) -> NDArray[np.float64]:
    return np.array([E(i) for i in range(days)])


def P_e(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), stay(S_e, h_e))[:days]


def l_0(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), move(S_e, h_e))[:days]


# Larvae

S_l: Final = 0.99


def P_l(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), stay(S_l, h_l))[:days]


def p_0(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), move(S_l, h_l))[:days]


# Pupae

S_p: Final = 0.999


def P_p(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), stay(S_p, h_p))[:days]


def w_0(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), move(S_p, h_p))[:days]
