import numpy as np
from numpy.typing import NDArray

# Eggs

S_e = 0.97
t_e = 3


def E(i: int) -> float:
    return 1500.0 if i >= 0 else 0.0


def e_0(days: int) -> NDArray[np.float64]:
    return np.array([E(i) for i in range(days)])


def P_e(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), S_e ** np.arange(t_e))[:days]


def l_0(days: int) -> NDArray[np.float64]:
    return np.convolve(e_0(days), np.r_[np.zeros(t_e), S_e**t_e])[:days]


# Larvae

S_l = 0.99
t_l = 5


def P_l(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), S_l ** np.arange(t_l))[:days]


def p_0(days: int) -> NDArray[np.float64]:
    return np.convolve(l_0(days), np.r_[np.zeros(t_l), S_l**t_l])[:days]


# Pupae

S_p = 0.999
t_p = 12


def P_p(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), S_p ** np.arange(t_p))[:days]


def w_0(days: int) -> NDArray[np.float64]:
    return np.convolve(p_0(days), np.r_[np.zeros(t_p), S_p**t_p])[:days]
