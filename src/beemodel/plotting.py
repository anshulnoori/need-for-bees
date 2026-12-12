from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from beemodel.fitting import T_d, beta_4, beta_5, h_w, k_d, r_bar, r_c, y_c, y_d
from beemodel.temperature import T, T_tilde

# Figures for report/figures/

figures = Path(__file__).parents[2] / "report" / "figures"
months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

plt.rcParams.update(
    {
        "figure.figsize": (6.5, 3.5),
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.bbox": "tight",
    }
)


def save(fig: Figure, name: str) -> Path:
    figures.mkdir(exist_ok=True)
    path = figures / f"{name}.pdf"
    fig.savefig(path)
    plt.close(fig)
    return path


# Fitted curves


def plot_h_w() -> Figure:
    fig, ax = plt.subplots()
    ages = np.arange(41)
    for (lo, hi), color in zip(((50, 64), (64, 69), (69, 88)), ("C0", "C2", "C3"), strict=True):
        m = (T_d >= lo) & (T_d < hi)
        n = np.array([np.sum(m & (k_d == a)) for a in ages])
        rate = np.array(
            [y_d[m & (k_d == a)].mean() if c else np.nan for a, c in zip(ages, n, strict=True)]
        )
        ax.scatter(ages[n >= 30], rate[n >= 30], s=10, color=color, alpha=0.6)
        T = float(T_d[m].mean())
        ax.plot(
            ages,
            [h_w(a, T, r_bar) for a in range(41)],
            color=color,
            label=f"{lo}–{hi} °F (fit at {T:.0f} °F)",
        )
    ax.set_xlabel("Age $k$ (days)")
    ax.set_ylabel("Share starting to forage that day")
    ax.legend(frameon=False)
    return fig


def plot_huang() -> Figure:
    fig, ax = plt.subplots()
    r = np.linspace(0, 0.4, 100)
    ax.scatter(r_c, y_c, s=14, color="C0", label="Huang and Robinson, Fig. 2")
    ax.plot(r, np.exp(beta_5 + beta_4 * r), color="C0", label=r"$e^{\beta_5+\beta_4 r}$")
    ax.set_xlabel("Share of old bees $r_c$")
    ax.set_ylabel("Share of young bees that\nstarted foraging $y_c$")
    ax.legend(frameon=False)
    return fig


def plot_T() -> Figure:
    fig, ax = plt.subplots()
    i = np.arange(365)
    ax.scatter(i, T_tilde, s=4, color="0.6", label=r"NOAA daily normals $\tilde T_i$")
    ax.plot(i, [T(d) for d in range(365)], color="C3", label="Fit $T_i$")
    ax.set_xticks([0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334], months)
    ax.set_xlim(0, 364)
    ax.set_ylabel("Temperature (°F)")
    ax.legend(frameon=False)
    return fig
