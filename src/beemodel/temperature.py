import csv
from typing import Final

import numpy as np
from numpy.typing import NDArray

from beemodel.fitting import data

# NOAA 1991-2020 daily normals, Ames 8 WSW

with open(data / "USC00130200.csv") as file:
    F: Final[list[float]] = [
        float(r["DLY-TAVG-NORMAL"]) for r in csv.DictReader(file) if r["DATE"] != "02-29"
    ]

# Fourier fit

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
