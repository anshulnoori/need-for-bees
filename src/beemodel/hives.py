import math

from beemodel import config
from beemodel.weather import R, T

# Area pollinated on day n (acres)


def A(n: int, N_f_n: float) -> float:
    return (
        config.phi * config.v * N_f_n * (1 - R(n)) / (config.rho * config.q)
        if T(n) >= config.T_min
        else 0.0
    )


# Hives needed


def A_bar(N_f: list[float], n_1: int, n_2: int) -> float:
    return sum(A(n, N_f[n]) for n in range(n_1, n_2 + 1)) / (n_2 - n_1 + 1)


def N_h(N_f: list[float], n_1: int, n_2: int) -> int:
    return math.ceil(config.A_0 / A_bar(N_f, n_1, n_2))
