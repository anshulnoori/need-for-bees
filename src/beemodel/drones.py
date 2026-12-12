import numpy as np
from numpy.typing import NDArray

from beemodel.adults import N_w_N_f
from beemodel.brood import D, e_0

# Drones

S_d = 1.0
t_d = 54


def Z(days: int) -> NDArray[np.float64]:
    N_f = np.r_[0.0, N_w_N_f(days)[1][:-1]]
    Z_n: NDArray[np.float64] = (
        0.284
        * np.log10(np.maximum(1, 0.1 * D(np.arange(days))))
        * 0.797
        * np.log10(np.maximum(1, 0.0006 * N_f))
    )
    return Z_n


def d_0(days: int) -> NDArray[np.float64]:
    Z_n = Z(days)
    return Z_n / (1 - Z_n) * e_0(days)


def N_d(days: int) -> NDArray[np.float64]:
    return np.convolve(d_0(days), S_d ** np.arange(t_d))[:days]
