import math

from beemodel.adults import T_min
from beemodel.weather import R, T

# Crop: almond

phi = 0.995
v = 2400.0
rho = 2e6
q = 2.0
A_0 = 20.0

# Area pollinated on day n (acres)


def A(n: int, N_f_n: float) -> float:
    return phi * v * N_f_n * (1 - R(n)) / (rho * q) if T(n) >= T_min else 0.0


# Hives needed


def A_bar(N_f: list[float], n_1: int, n_2: int) -> float:
    return sum(A(n, N_f[n]) for n in range(n_1, n_2 + 1)) / (n_2 - n_1 + 1)


def N_h(N_f: list[float], n_1: int, n_2: int) -> int:
    return math.ceil(A_0 / A_bar(N_f, n_1, n_2))
