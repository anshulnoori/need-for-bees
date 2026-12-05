"""Figures for the report. Each figure is saved as a PDF in report/figures/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files only; no window

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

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
