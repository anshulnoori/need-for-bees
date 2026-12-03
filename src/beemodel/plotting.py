"""Figures for the report. Each figure is saved as a PDF in report/figures/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files only; no window

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

from beemodel.transient import Simulation  # noqa: E402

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


def plot_populations(sim: Simulation) -> Figure:
    """Eggs, larvae, pupae, hive bees, foragers, and all adults over the run."""
    c = sim.castes()
    fig, ax = plt.subplots()
    for values, label in [
        (c.E, "Eggs $E$"),
        (c.L, "Larvae $L$"),
        (c.P, "Pupae $P$"),
        (c.H, "Hive bees $H$"),
        (c.F, "Foragers $F$"),
    ]:
        ax.plot(sim.t, values, label=label)
    ax.plot(sim.t, c.adults, "k--", label="Adults $H+F$")
    ax.set_xlabel("Day of year")
    ax.set_ylabel("Bees")
    ax.legend(frameon=False)
    return fig


def plot_elasticities(values: dict[str, float], metric_label: str) -> Figure:
    """Horizontal bar ("tornado") chart, largest effect at the top."""
    names = sorted(values, key=lambda n: abs(values[n]))
    fig, ax = plt.subplots(figsize=(6.5, 0.35 * len(names) + 1))
    ax.barh(names, [values[n] for n in names])
    ax.axvline(0, color="k", linewidth=0.8)
    ax.set_xlabel(f"Elasticity of {metric_label}")
    return fig
