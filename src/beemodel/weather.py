import csv

import numpy as np
from numpy.typing import NDArray

from beemodel.fitting import data

# NOAA 1991-2020 daily normals, Davis 2 WSW Exp Farm

with open(data / "USC00042294.csv") as file:
    T_tilde: list[float] = [
        (float(r["DLY-TAVG-NORMAL"]) - 32) * 5 / 9
        for r in csv.DictReader(file)
        if r["DATE"] != "02-29"
    ]

# Fourier fit

H = 3
X: NDArray[np.complex128] = np.fft.rfft(T_tilde)
a: NDArray[np.float64] = 2 * X.real / 365
b: NDArray[np.float64] = -2 * X.imag / 365


def T(n: int) -> float:
    return float(
        a[0] / 2
        + sum(
            a[m] * np.cos(2 * np.pi * m * n / 365) + b[m] * np.sin(2 * np.pi * m * n / 365)
            for m in range(1, H + 1)
        )
    )


# Rain probability, NOAA daily normals (>= 0.10 in, -9999 as 0)

with open(data / "USC00042294.csv") as file:
    R_n: list[float] = [
        max(0.0, float(r["DLY-PRCP-PCTALL-GE010HI"])) / 100
        for r in csv.DictReader(file)
        if r["DATE"] != "02-29"
    ]


def R(n: int) -> float:
    return R_n[n % 365]
