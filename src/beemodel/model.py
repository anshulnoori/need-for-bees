import math

E_max, x1, x2, x3, x4, x5, i_0 = 1600, 385, 30, 36, 155, 30, 60
S_e, t_e = 0.97, 3


def s(i):
    d = i % 365
    return 1 - max(
        1 - 1 / (1 + x1 * math.exp(-2 * d / x2)), 1 / (1 + x3 * math.exp(-2 * (d - x4) / x5))
    )


def E(i):
    return E_max * s(i) if i >= i_0 else 0.0


def P_e(i):
    return sum(E(i - k) * S_e**k for k in range(t_e))


S_l, t_l = 0.99, 5


def P_l(i):
    return sum(E(i - t_e - k) * S_e**t_e * S_l**k for k in range(t_l))


S_p, t_p = 0.999, 12


def P_p(i):
    return sum(E(i - t_e - t_l - k) * S_e**t_e * S_l**t_l * S_p**k for k in range(t_p))
