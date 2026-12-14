import numpy as np
from numpy.typing import NDArray

from beemodel import config
from beemodel.adults import colony
from beemodel.brood import D

# Drones


def Z(N_f: list[float]) -> NDArray[np.float64]:
    N_f_prev = np.r_[0.0, N_f[:-1]]
    Z_n: NDArray[np.float64] = (
        0.284
        * np.log10(np.maximum(1, 0.1 * D(np.arange(len(N_f)))))
        * 0.797
        * np.log10(np.maximum(1, 0.0006 * N_f_prev))
    )
    return Z_n


def d_0(days: int) -> NDArray[np.float64]:
    _, N_f, e_0 = colony(days)
    Z_n = Z(N_f)
    return Z_n / (1 - Z_n) * e_0


def N_d(days: int) -> NDArray[np.float64]:
    return np.convolve(d_0(days), config.S_d ** np.arange(config.t_d))[:days]
