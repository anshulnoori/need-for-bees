import numpy as np
from numpy.typing import NDArray

from beemodel.adults import N_w_N_f
from beemodel.brood import e_0

# Drones

S_d = 1.0
t_d = 54
lat = np.radians(38.5350)


def D(i: NDArray[np.int_]) -> NDArray[np.float64]:
    delta_i = np.arcsin(
        0.39795 * np.cos(0.2163108 + 2 * np.arctan(0.9671396 * np.tan(0.0086 * (i % 365 - 185))))
    )
    D_i: NDArray[np.float64] = 24 - 24 / np.pi * np.arccos(
        (np.sin(np.radians(0.8333)) + np.sin(lat) * np.sin(delta_i))
        / (np.cos(lat) * np.cos(delta_i))
    )
    return D_i


def Z(days: int) -> NDArray[np.float64]:
    N_f = np.r_[0.0, N_w_N_f(days)[1][:-1]]
    Z_i: NDArray[np.float64] = (
        0.284
        * np.log10(np.maximum(1, 0.1 * D(np.arange(days))))
        * 0.797
        * np.log10(np.maximum(1, 0.0006 * N_f))
    )
    return Z_i


def d_0(days: int) -> NDArray[np.float64]:
    Z_i = Z(days)
    return Z_i / (1 - Z_i) * e_0(days)


def N_d(days: int) -> NDArray[np.float64]:
    return np.convolve(d_0(days), S_d ** np.arange(t_d))[:days]
