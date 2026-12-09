import csv
from pathlib import Path
from typing import Final

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
from scipy.stats import norm


def E(i: int) -> float:
    return 1500.0 if i >= 0 else 0.0


u: Final = (np.arange(24) + 0.5) / 24


def h(G: NDArray[np.float64]) -> NDArray[np.float64]:
    left = np.r_[0.0, G[:-1]]
    h_x: NDArray[np.float64] = np.divide(G - left, 1 - left, out=np.ones_like(G), where=left < 1)
    return h_x


def P_x(x_0: NDArray[np.float64], S: float, h_x: NDArray[np.float64]) -> NDArray[np.float64]:
    k = np.arange(len(h_x))
    stay = S**k * np.r_[1.0, np.cumprod(1 - h_x[1:])]
    return np.convolve(x_0, stay)[: len(x_0)]


def x_0(x_0: NDArray[np.float64], S: float, h_x: NDArray[np.float64]) -> NDArray[np.float64]:
    k = np.arange(len(h_x))
    stay = S**k * np.r_[1.0, np.cumprod(1 - h_x[1:])]
    return np.convolve(x_0, np.r_[0.0, S * h_x[1:] * stay[:-1]])[: len(x_0)]


S_e: Final = 0.97
mu_e: Final = 72.93
sigma_e: Final = 2.04
h_e: Final = h(np.array([norm.cdf((24 * (k + 1 - u) - mu_e) / sigma_e).mean() for k in range(16)]))


def e_0(days: int) -> NDArray[np.float64]:
    return np.array([E(i) for i in range(days)])


def P_e(days: int) -> NDArray[np.float64]:
    return P_x(e_0(days), S_e, h_e)


def l_0(days: int) -> NDArray[np.float64]:
    return x_0(e_0(days), S_e, h_e)


S_l: Final = 0.99
mu_l: Final = 114.5
sigma_l: Final = 4.3
h_l: Final = h(np.array([norm.cdf((24 * (k + 1 - u) - mu_l) / sigma_l).mean() for k in range(16)]))


def P_l(days: int) -> NDArray[np.float64]:
    return P_x(l_0(days), S_l, h_l)


def p_0(days: int) -> NDArray[np.float64]:
    return x_0(l_0(days), S_l, h_l)


S_p: Final = 0.999
hours, n_p = np.loadtxt(
    Path(__file__).parents[2] / "data" / "oddie2018_table1.csv",
    delimiter=",",
    skiprows=1,
).T
D_p: Final = np.r_[0.0, np.cumsum(n_p)] / n_p.sum()
h_p: Final = h(
    np.array(
        [np.interp(24 * (k + 1 - u), np.r_[hours, hours[-1] + 8], D_p).mean() for k in range(16)]
    )
)


def P_p(days: int) -> NDArray[np.float64]:
    return P_x(p_0(days), S_p, h_p)


def w_0(days: int) -> NDArray[np.float64]:
    return x_0(p_0(days), S_p, h_p)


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


def w_i(w: list[float], w_0: float, i: int) -> tuple[list[float], float]:
    stay = [S_w * (1 - h_w(k + 1, T(i))) * x for k, x in enumerate(w)]
    move = [S_w * h_w(k + 1, T(i)) * x for k, x in enumerate(w)]
    return [w_0, *stay], sum(move)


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
    w_0s = w_0(days)
    for i in range(days):
        w, f_0 = w_i(w, float(w_0s[i]), i)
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
