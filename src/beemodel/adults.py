from beemodel.brood import w_0
from beemodel.fitting import h_w
from beemodel.temperature import T

# Workers

S_w = 0.985


def w_i(w: list[float], w_0: float, i: int, x_i: float) -> tuple[list[float], float]:
    stay = [S_w * (1 - h_w(k + 1, T(i), x_i)) * x for k, x in enumerate(w)]
    move = [S_w * h_w(k + 1, T(i), x_i) * x for k, x in enumerate(w)]
    return [w_0, *stay], sum(move)


# Foragers

S_f = 1 - 1 / 7.4
T_min = 50.0


def S_f_i(i: int) -> float:
    return S_f if T(i) >= T_min else S_w


def t_f(i: int) -> int:
    return 42 if T(i) >= T_min else 179


def f_i(f: list[float], f_0: float, i: int) -> list[float]:
    f = [f_0, *(S_f_i(i) * x for x in f)]
    return f[: t_f(i)]


# Workers and foragers, day by day


def P_w_P_f(days: int) -> tuple[list[float], list[float]]:
    w: list[float] = []
    f: list[float] = []
    P_w: list[float] = []
    P_f: list[float] = []
    w_0s = w_0(days)
    for i in range(days):
        x_i = sum(f) / (sum(w) + sum(f)) if sum(w) + sum(f) > 0 else 0.0
        w, f_0 = w_i(w, float(w_0s[i]), i, x_i)
        f = f_i(f, f_0, i)
        P_w.append(sum(w))
        P_f.append(sum(f))
    return P_w, P_f
