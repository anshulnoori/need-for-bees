import numpy as np
from numpy.typing import NDArray

from beemodel import brood, config
from beemodel.fitting import h_w
from beemodel.weather import R, T

# Workers


def w_n(w: list[float], w_0: float, n: int, r_n: float) -> tuple[list[float], float]:
    stay = [
        (1 - config.epsilon_n.get(n, 0)) * config.S_w * (1 - h_w(k + 1, T(n), r_n)) * x
        for k, x in enumerate(w)
    ]
    move = [
        (1 - config.epsilon_n.get(n, 0)) * config.S_w * h_w(k + 1, T(n), r_n) * x
        for k, x in enumerate(w)
    ]
    return [w_0, *stay], sum(move)


# Foragers


def S_f_n(n: int) -> float:
    return (1 - R(n)) * config.S_f + R(n) * config.S_w if T(n) >= config.T_min else config.S_w


def f_n(f: list[float], f_0: float, n: int) -> list[float]:
    return [f_0, *((1 - config.epsilon_n.get(n, 0)) * S_f_n(n) * x for x in f)]


# Eggs, workers, and foragers, day by day


def colony(days: int) -> tuple[list[float], list[float], NDArray[np.float64]]:
    w = [8000 / 21] * 21
    f: list[float] = []
    N_w = [sum(w)]
    N_f = [0.0]
    e_0 = [brood.E(0, 0.0)]
    t = config.t_e + config.t_l + config.t_p
    S = config.S_e**config.t_e * config.S_l**config.t_l * config.S_p**config.t_p
    for n in range(1, days):
        e_0.append(brood.E(n, N_f[n - 1]))
        r_n = sum(f) / (sum(w) + sum(f)) if sum(w) + sum(f) > 0 else config.r_bar
        w, f_0 = w_n(w, e_0[n - t] * S if n >= t else 0.0, n, r_n)
        f = f_n(f, f_0, n)
        N_w.append(sum(w))
        N_f.append(sum(f))
    return N_w, N_f, np.array(e_0)


def N_w_N_f(days: int) -> tuple[list[float], list[float]]:
    N_w, N_f, _ = colony(days)
    return N_w, N_f
