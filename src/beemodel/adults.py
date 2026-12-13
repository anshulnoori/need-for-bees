from beemodel import config
from beemodel.brood import w_0
from beemodel.fitting import h_w
from beemodel.weather import R, T

# Workers


def w_n(w: list[float], w_0: float, n: int, r_n: float) -> tuple[list[float], float]:
    stay = [config.S_w * (1 - h_w(k + 1, T(n), r_n)) * x for k, x in enumerate(w)]
    move = [config.S_w * h_w(k + 1, T(n), r_n) * x for k, x in enumerate(w)]
    return [w_0, *stay], sum(move)


# Foragers


def S_f_n(n: int) -> float:
    return (1 - R(n)) * config.S_f + R(n) * config.S_w if T(n) >= config.T_min else config.S_w


def f_n(f: list[float], f_0: float, n: int) -> list[float]:
    return [f_0, *(S_f_n(n) * x for x in f)]


# Workers and foragers, day by day


def N_w_N_f(days: int) -> tuple[list[float], list[float]]:
    w: list[float] = []
    f: list[float] = []
    N_w: list[float] = []
    N_f: list[float] = []
    w_0s = w_0(days)
    for n in range(days):
        r_n = sum(f) / (sum(w) + sum(f)) if sum(w) + sum(f) > 0 else config.r_bar
        w, f_0 = w_n(w, float(w_0s[n]), n, r_n)
        f = f_n(f, f_0, n)
        N_w.append(sum(w))
        N_f.append(sum(f))
    return N_w, N_f
