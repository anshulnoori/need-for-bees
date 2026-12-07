import csv
from pathlib import Path

import numpy as np


def E(i):
    return 1500 if i >= 0 else 0


S_e, t_e = 0.97, 3


def P_e(i):
    return sum(E(i - k) * S_e**k for k in range(t_e))


S_l, t_l = 0.99, 5


def P_l(i):
    return sum(E(i - t_e - k) * S_e**t_e * S_l**k for k in range(t_l))


S_p, t_p = 0.999, 12


def P_p(i):
    return sum(E(i - t_e - t_l - k) * S_e**t_e * S_l**t_l * S_p**k for k in range(t_p))


S_w = 0.985


def t_w(i):
    return 21


def w_0(i):
    return E(i - t_e - t_l - t_p) * S_e**t_e * S_l**t_l * S_p**t_p


def w_i(w, i):
    w = [w_0(i)] + [S_w * x for x in w]
    return w[: t_w(i)], sum(w[t_w(i) :])


S_f, T_min = 0.955, 10


def S_f_i(i):
    return S_f if T(i) >= T_min else S_w


def t_f(i):
    return 14


def f_i(f, f_0, i):
    f = [f_0] + [S_f_i(i) * x for x in f]
    return f[: t_f(i)]


def P_w_P_f(days):
    w, f, P_w, P_f = [], [], [], []
    for i in range(days):
        w, f_0 = w_i(w, i)
        f = f_i(f, f_0, i)
        P_w.append(sum(w))
        P_f.append(sum(f))
    return P_w, P_f


def delta(i):
    return 0


S_d, t_d = 1, 54


def P_d(i):
    return sum(delta(i - k) * E(i - k) * S_d**k for k in range(t_d))


F = [
    float(r["DLY-TAVG-NORMAL"])
    for r in csv.DictReader(open(Path(__file__).parents[2] / "data" / "USC00130200.csv"))
    if r["DATE"] != "02-29"
]
T_bar = (np.array(F) - 32) * 5 / 9
N, H = 365, 1
X = np.fft.rfft(T_bar)
a, b = 2 * X.real / N, -2 * X.imag / N


def T(i):
    return a[0] / 2 + sum(
        a[n] * np.cos(2 * np.pi * n * i / N) + b[n] * np.sin(2 * np.pi * n * i / N)
        for n in range(1, H + 1)
    )
