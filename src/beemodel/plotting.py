from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from beemodel import config
from beemodel.fitting import T_d, beta_4, beta_5, h_w, k_d, r_c, y_c, y_d
from beemodel.weather import T, T_tilde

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
    fig = plt.figure(figsize=(6.5, 4.8))
    ax = fig.add_subplot(projection="3d")
    k, T = np.meshgrid(np.arange(41), np.linspace(10, 31, 43))
    h = np.vectorize(lambda k, T: h_w(int(k), T, config.r_bar))(k, T)
    ax.plot_surface(k, T, h, cmap="viridis", alpha=0.75, linewidth=0)
    for age in range(41):
        for lo in range(10, 31, 2):
            m = (k_d == age) & (T_d >= lo) & (T_d < lo + 2)
            if m.sum() >= 40:
                ax.scatter(age, lo + 1, y_d[m].mean(), color="k", s=6)
    ax.set_xlabel("Age $k$ (days)")
    ax.set_ylabel("Temperature $T$ (°C)")
    ax.set_zlabel(r"$h_w(k,T,\bar r)$", labelpad=10)
    ax.view_init(elev=22, azim=-125)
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
    n = np.arange(365)
    ax.scatter(n, T_tilde, s=4, color="0.6", label=r"NOAA daily normals $\tilde T_n$")
    ax.plot(n, [T(d) for d in range(365)], color="C3", label="Fit $T_n$")
    ax.set_xticks([0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334], months)
    ax.set_xlim(0, 364)
    ax.set_ylabel("Temperature (°C)")
    ax.legend(frameon=False)
    return fig
