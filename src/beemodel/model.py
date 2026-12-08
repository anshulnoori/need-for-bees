import csv
from pathlib import Path
from typing import Final

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize


def E(i: int) -> float:
    return 1500.0 if i >= 0 else 0.0


S_e: Final = 0.97
t_e: Final = 3


def P_e(i: int) -> float:
    return sum(E(i - k) * S_e**k for k in range(t_e))


S_l: Final = 0.99
t_l: Final = 5


def P_l(i: int) -> float:
    return sum(E(i - t_e - k) * S_e**t_e * S_l**k for k in range(t_l))


S_p: Final = 0.999
t_p: Final = 12


def P_p(i: int) -> float:
    return sum(E(i - t_e - t_l - k) * S_e**t_e * S_l**t_l * S_p**k for k in range(t_p))


S_w: Final = 0.985
k_d, T_d, y_d = np.loadtxt(
    Path(__file__).parents[2] / "data" / "colin2022_bee_days.csv",
    delimiter=",",
    skiprows=1,
).T


def ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    z_d = beta[0] + beta[1] * k_d + beta[2] * T_d
    return float(np.sum(y_d * z_d - np.log1p(np.exp(z_d))))


def neg_ell(beta: np.ndarray[tuple[int], np.dtype[np.float64]]) -> float:
    return -ell(beta)


beta: Final = minimize(neg_ell, np.zeros(3)).x


def h_w(k: int, T_i: float) -> float:
    return float(1 / (1 + np.exp(-(beta[0] + beta[1] * k + beta[2] * T_i))))


def w_0(i: int) -> float:
    return E(i - t_e - t_l - t_p) * S_e**t_e * S_l**t_l * S_p**t_p


def w_i(w: list[float], i: int) -> tuple[list[float], float]:
    stay = [S_w * (1 - h_w(k + 1, T(i))) * x for k, x in enumerate(w)]
    move = [S_w * h_w(k + 1, T(i)) * x for k, x in enumerate(w)]
    return [w_0(i), *stay], sum(move)


S_f: Final = 1 - 1 / 7.4
T_min: Final = 50.0


def S_f_i(i: int) -> float:
    return S_f if T(i) >= T_min else S_w


def t_f(i: int) -> int:
    return 42 if T(i) >= T_min else 179


def f_i(f: list[float], f_0: float, i: int) -> list[float]:
    f = [f_0, *(S_f_i(i) * x for x in f)]
    return f[: t_f(i)]


def P_w_P_f(days: int) -> tuple[list[float], list[float]]:
    w: list[float] = []
    f: list[float] = []
    P_w: list[float] = []
    P_f: list[float] = []
    for i in range(days):
        w, f_0 = w_i(w, i)
        f = f_i(f, f_0, i)
        P_w.append(sum(w))
        P_f.append(sum(f))
    return P_w, P_f


def delta(i: int) -> float:
    return 0.0


S_d: Final = 1.0
t_d: Final = 54


def P_d(i: int) -> float:
    return sum(delta(i - k) * E(i - k) * S_d**k for k in range(t_d))


with open(Path(__file__).parents[2] / "data" / "USC00130200.csv") as file:
    F: Final[list[float]] = [
        float(r["DLY-TAVG-NORMAL"]) for r in csv.DictReader(file) if r["DATE"] != "02-29"
    ]
H: Final = 1
X: Final[NDArray[np.complex128]] = np.fft.rfft(F)
a: Final[NDArray[np.float64]] = 2 * X.real / 365
b: Final[NDArray[np.float64]] = -2 * X.imag / 365


def T(i: int) -> float:
    return float(
        a[0] / 2
        + sum(
            a[n] * np.cos(2 * np.pi * n * i / 365) + b[n] * np.sin(2 * np.pi * n * i / 365)
            for n in range(1, H + 1)
        )
    )
