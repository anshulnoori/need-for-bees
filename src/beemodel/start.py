import math

import numpy as np
from numpy.typing import NDArray

from beemodel import config

# Day-0 totals


def N_w_0() -> float:
    return config.N_w_0 if config.manual else (1 - config.r_bar) * config.N_a_0


def N_f_0() -> float:
    return config.N_f_0 if config.manual else config.r_bar * config.N_a_0


def N_d_0() -> float:
    return config.N_d_0 if config.manual else 0.0


# Spread over ages


def x_k_0(N: float, S: float, t: int) -> NDArray[np.float64]:
    S_k = S ** np.arange(t, dtype=np.float64)
    x: NDArray[np.float64] = N * S_k / S_k.sum()
    return x


def K(N: float, S: float) -> int:
    return math.floor(math.log(max(1.0, N * (1 - S))) / -math.log(S)) + 1


# Workers and foragers


def w_k_0() -> list[float]:
    return list(x_k_0(N_w_0(), config.S_w, K(N_w_0(), config.S_w)))


def f_k_0() -> list[float]:
    return list(x_k_0(N_f_0(), config.S_f, K(N_f_0(), config.S_f)))


# Brood and drones, back-dated to the day each was laid


def e_0_before() -> NDArray[np.float64]:
    S_e, S_l, S_p = config.S_e, config.S_l, config.S_p
    t_e, t_l, t_p = config.t_e, config.t_l, config.t_p
    return np.concatenate(
        [
            (x_k_0(config.N_p_0, S_p, t_p) / (S_e**t_e * S_l**t_l * S_p ** np.arange(t_p)))[::-1],
            (x_k_0(config.N_l_0, S_l, t_l) / (S_e**t_e * S_l ** np.arange(t_l)))[::-1],
            (x_k_0(config.N_e_0, S_e, t_e) / S_e ** np.arange(t_e))[::-1],
        ]
    )


def d_0_before() -> NDArray[np.float64]:
    return (x_k_0(N_d_0(), config.S_d, config.t_d) / config.S_d ** np.arange(config.t_d))[::-1]
