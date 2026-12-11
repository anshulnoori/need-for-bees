"""Figures for the report. Each figure is saved as a PDF in report/figures/."""

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")  # write files only; no window

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from beemodel.fitting import (  # noqa: E402
    T_d,
    alpha,
    beta_0,
    beta_1,
    beta_2,
    beta_3,
    beta_4,
    k_d,
    q_d,
    r_c,
    y_c,
    y_d,
)
from beemodel.temperature import T, T_tilde  # noqa: E402

FIGURES_DIR = Path(__file__).resolve().parents[2] / "report" / "figures"

plt.rcParams.update(
    {
        "figure.figsize": (6.5, 3.5),  # full text width in the report
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "savefig.bbox": "tight",
    }
)


def save(fig: Figure, name: str) -> Path:
    """Save `fig` as report/figures/<name>.pdf, for \\includegraphics{figures/<name>}."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURES_DIR / f"{name}.pdf"
    fig.savefig(path)
    plt.close(fig)
    return path


# First day of each month (day of year, Jan 1 = 1), for month labels on the x-axis.
MONTH_STARTS = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
MONTH_NAMES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def month_axis(ax, day, every: int = 1) -> None:
    """Label the x-axis with months (every n-th month); days past 365 are next year."""
    ticks = [d + 365 * y for y in (0, 1) for d in MONTH_STARTS[::every]]
    ticks = [t for t in ticks if day[0] <= t <= day[-1]]
    ax.set_xticks(ticks, [MONTH_NAMES[MONTH_STARTS.index((t - 1) % 365 + 1)] for t in ticks])
    ax.set_xlim(day[0], day[-1])


def plot_elasticities(values: dict[str, float], metric_label: str) -> Figure:
    """Horizontal bar ("tornado") chart, largest effect at the top."""
    names = sorted(values, key=lambda n: abs(values[n]))
    fig, ax = plt.subplots(figsize=(6.5, 0.35 * len(names) + 1))
    ax.barh(names, [values[n] for n in names])
    ax.axvline(0, color="k", linewidth=0.8)
    ax.set_xlabel(f"Elasticity of {metric_label}")
    return fig


# Fitted curves


def plot_h_w() -> Figure:
    fig, ax = plt.subplots()
    for q, label, color in ((0, "Colin + Warren", "C0"), (1, "Prado", "C1")):
        k, T, y = k_d[q_d == q], T_d[q_d == q], y_d[q_d == q]
        ages = np.arange(41)
        n = np.array([np.sum(k == a) for a in ages])
        rate = np.array([y[k == a].mean() if m else np.nan for a, m in zip(ages, n, strict=True)])
        ax.scatter(ages[n >= 30], rate[n >= 30], s=12, color=color, label=f"{label}, data")
        z = beta_0 + beta_1 * ages + beta_2 * T.mean() + beta_4 * q
        ax.plot(ages, 1 / (1 + np.exp(-z)), color=color, label=f"{label}, fit at {T.mean():.0f} °F")
    ax.set_xlabel("Age $k$ (days)")
    ax.set_ylabel("Share starting to forage that day")
    ax.legend(frameon=False)
    return fig


def plot_huang() -> Figure:
    fig, ax = plt.subplots()
    r = np.linspace(0, 0.4, 100)
    ax.scatter(r_c, y_c, s=14, color="C0", label="Huang and Robinson, Fig. 2")
    ax.plot(r, np.exp(alpha + beta_3 * r), color="C0", label=r"$e^{\alpha+\beta_3 r}$")
    ax.set_xlabel("Share of old bees $r_c$")
    ax.set_ylabel("Share of young bees that\nstarted foraging $y_c$")
    ax.legend(frameon=False)
    return fig


def plot_T() -> Figure:
    fig, ax = plt.subplots()
    i = np.arange(365)
    ax.scatter(i, T_tilde, s=4, color="0.6", label=r"NOAA daily normals $\tilde T_i$")
    ax.plot(i, [T(d) for d in i], color="C3", label="Fit $T_i$")
    ax.set_xticks(np.array(MONTH_STARTS) - 1, MONTH_NAMES)
    ax.set_xlim(0, 364)
    ax.set_ylabel("Temperature (°F)")
    ax.legend(frameon=False)
    return fig
