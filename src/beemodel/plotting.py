from datetime import date, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.typing import NDArray

from beemodel import config, hives
from beemodel.adults import N_w_N_f
from beemodel.fitting import (
    T_d,
    beta_0,
    beta_1,
    beta_2,
    beta_3,
    beta_4,
    beta_5,
    ell,
    h_w,
    k_d,
    r_c,
    y_c,
    y_d,
)
from beemodel.hives import A
from beemodel.sensitivity import days, eta_mean, eta_n, ranked
from beemodel.weather import R_n, T, T_tilde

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


def R2(y: NDArray[np.float64], y_fit: NDArray[np.float64]) -> float:
    return float(1 - np.sum((y - y_fit) ** 2) / np.sum((y - y.mean()) ** 2))


def R2_McFadden() -> float:
    y = y_d.mean()
    ell_0 = np.sum(y_d * np.log(y) + (1 - y_d) * np.log(1 - y))
    return float(1 - ell(np.array([beta_0, beta_1, beta_2, beta_3])) / ell_0)


def plot_h_w() -> Figure:
    fig = plt.figure(figsize=(3.4, 3.2))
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
    ax.text2D(0.02, 0.95, f"McFadden $R^2 = {R2_McFadden():.4f}$", transform=ax.transAxes)
    return fig


def plot_huang() -> Figure:
    fig, ax = plt.subplots(figsize=(3.4, 3.2))
    r = np.linspace(0, 0.4, 100)
    ax.scatter(r_c, y_c, s=14, color="C0", label="Huang and Robinson, Fig. 2")
    R2_huang = R2(np.log(y_c), beta_5 + beta_4 * r_c)
    ax.plot(
        r,
        np.exp(beta_5 + beta_4 * r),
        color="C0",
        label=rf"$e^{{\beta_5+\beta_4 r}}$, $R^2 = {R2_huang:.4f}$",
    )
    ax.set_xlabel("Share of old bees $r_c$")
    ax.set_ylabel("Share of young bees that\nstarted foraging $y_c$")
    ax.set_ylim(0, 0.85)
    ax.legend(frameon=False, loc="upper right")
    return fig


def plot_T() -> Figure:
    fig, ax = plt.subplots(figsize=(5.0, 2.6))
    n = np.arange(365)
    ax.scatter(n, T_tilde, s=4, color="C0", label=r"NOAA daily normals $\tilde T_n$")
    T_n = np.array([T(d) for d in range(365)])
    ax.plot(n, T_n, color="C3", label=f"Fit $T_n$, $R^2 = {R2(np.array(T_tilde), T_n):.4f}$")
    ax.set_xticks([0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334], months)
    ax.set_xlim(0, 364)
    ax.set_ylabel("Temperature (°C)")
    ax.legend(frameon=False)
    return fig


def plot_R() -> Figure:
    fig, ax = plt.subplots(figsize=(4.0, 2.5))
    n = np.arange(365)
    ax.axvspan(config.n_1, config.n_2, color="0.92", linewidth=0)
    ax.text(
        (config.n_1 + config.n_2) / 2, 0.02, "Almond\nbloom", ha="center", fontsize=8, color="0.3"
    )
    X = np.fft.rfft(R_n)
    a, b = 2 * X.real / 365, -2 * X.imag / 365
    fit = a[0] / 2 + sum(
        a[m] * np.cos(2 * np.pi * m * n / 365) + b[m] * np.sin(2 * np.pi * m * n / 365)
        for m in range(1, config.H + 1)
    )
    ax.scatter(n, R_n, s=4, color="C0", label=r"NOAA daily normals $R_n$")
    ax.plot(
        n,
        fit,
        color="0.2",
        linestyle=":",
        linewidth=1.5,
        label=f"Fourier fit, $H={config.H}$ (not used)",
    )
    ax.set_xticks([0, 59, 120, 181, 243, 304], months[::2])
    ax.set_xlim(0, 364)
    ax.set_ylabel(r"Probability of $\geq 0.10$ in of rain $R_n$")
    ax.legend(frameon=False, loc="upper center", fontsize=8)
    return fig


# Sensitivity analysis

up, down = "#257de0", "#f47230"
series = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
labels = {
    "E_n": "$E_n$",
    "1 - S_e": "$1-S_e$",
    "1 - S_l": "$1-S_l$",
    "1 - S_p": "$1-S_p$",
    "1 - S_w": "$1-S_w$",
    "1 - S_f": "$1-S_f$",
    "T_min": r"$T_{\min}$",
    "epsilon_90": r"$\varepsilon_{90}$",
    "r_bar": r"$\bar r$",
}


def plot_tornado() -> Figure:
    fig, ax = plt.subplots(figsize=(3.4, 3.8))
    names = ranked()[::-1]
    y = np.arange(len(names))
    eta_up, eta_down = zip(*(eta_mean(x) for x in names), strict=True)
    ax.barh(y + 0.19, eta_up, height=0.36, color=up, label="+10%")
    ax.barh(y - 0.19, eta_down, height=0.36, color=down, label="−10%")
    for k, (a, b) in enumerate(zip(eta_up, eta_down, strict=True)):
        for v, dy in ((a, 0.19), (b, -0.19)):
            ax.text(
                v + (0.02 if v >= 0 else -0.02),
                k + dy,
                f"{v + 0:.2f}" if round(v, 2) != 0 else "0.00",
                va="center",
                ha="left" if v >= 0 else "right",
                fontsize=7,
                color="0.25",
            )
    ax.axvline(0, color="0.3", linewidth=0.8)
    ax.set_yticks(y, [labels[x] for x in names])
    ax.set_xlim(-0.65, 1.2)
    ax.set_xlabel("Sensitivity $\\eta$ of mean adults $\\bar N_a$ over two years")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    return fig


def plot_eta_n() -> Figure:
    fig, ax = plt.subplots(figsize=(3.4, 3.8))
    n = np.arange(1, days)
    for name, color in zip(ranked()[:5], series, strict=True):
        eta = eta_n(name)[1:]
        ax.plot(n, eta, color=color, linewidth=1.5, label=labels[name])
    ax.axhline(0, color="0.3", linewidth=0.8)
    ax.set_xlim(0, days)
    ax.set_xticks([0, 182, 365, 547, 730], ["Jan", "Jul\nYear 1", "Jan", "Jul\nYear 2", "Jan"])
    ax.set_ylabel("Sensitivity $\\eta$ of adults $N_{a,n}$")
    ax.legend(frameon=False, ncols=3, loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=8)
    return fig


# Sudden loss


def loss_runs(n_end: int = 181) -> dict[str, tuple[list[float], list[float]]]:
    epsilon_n = config.epsilon_n
    runs = {}
    try:
        for name, eps in (("30% loss", epsilon_n), ("baseline", {})):
            config.epsilon_n = eps
            runs[name] = N_w_N_f(n_end)
    finally:
        config.epsilon_n = epsilon_n
    return runs


loss_ticks = ([0, 31, 59, 90, 120, 151, 180], ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"])


def plot_loss() -> Figure:
    fig, ax = plt.subplots(figsize=(3.4, 2.8))
    for (name, (N_w, N_f)), style in zip(loss_runs().items(), ("-", "--"), strict=True):
        ax.plot(np.add(N_w, N_f), color="C0", linestyle=style, label=f"Adults, {name}")
        ax.plot(N_f, color="C3", linestyle=style, label=f"Foragers, {name}")
    ax.axvline(90, color="0.3", linewidth=0.8)
    ax.set_xlim(0, 180)
    ax.set_xticks(*loss_ticks)
    ax.set_ylabel("Bees")
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    return fig


def plot_loss_hives() -> Figure:
    fig, ax = plt.subplots(figsize=(3.4, 2.8))
    n = np.arange(76, 105)
    for (name, (_, N_f)), style in zip(loss_runs().items(), ("-", "--"), strict=True):
        A_n = np.array([A(int(d), N_f[d]) for d in n])
        ax.plot(
            n,
            np.where(A_n > 0, config.A_0 / np.where(A_n > 0, A_n, 1), np.nan),
            color="C2",
            linestyle=style,
            label=name,
        )
    ax.axvline(90, color="0.3", linewidth=0.8)
    ax.set_xlim(76, 104)
    ax.set_xticks([76, 90, 104], [day_label(d) for d in (76, 90, 104)])
    ax.set_ylabel("Hives needed $A_0/A_n$")
    ax.legend(frameon=False, loc="upper right", fontsize=8)
    return fig


# Hives needed


def day_label(n: int) -> str:
    d = date(2001, 1, 1) + timedelta(days=n % 365)
    return f"{months[d.month - 1]} {d.day}"


def plot_hives() -> Figure:
    fig, axes = plt.subplots(2, 2, figsize=(6.5, 4.4), sharex="col", sharey="row")
    _, N_f = loss_runs(config.n_2 + 366)["baseline"]
    for year, (top, bottom) in enumerate(axes.T, start=1):
        n_1, n_2 = config.n_1 + 365 * (year - 1), config.n_2 + 365 * (year - 1)
        n = np.arange(n_1, n_2 + 1)
        A_bar = hives.A_bar(N_f, n_1, n_2)
        N_h = hives.N_h(N_f, n_1, n_2)
        top.plot(n, [N_f[k] for k in n], color=series[0], linewidth=2)
        top.set_ylim(bottom=0)
        top.set_title(f"Year {year}: $N_h$ = {N_h:.2f}")
        bottom.bar(n, [A(int(k), N_f[k]) for k in n], width=0.8, color=series[0])
        bottom.axhline(A_bar, color="0.3", linestyle="--", linewidth=1)
        bottom.text(n_2 + 1.2, A_bar, r"$\bar A$", va="center", fontsize=9, color="0.25")
        bottom.text(
            0.5,
            -0.3,
            rf"$N_h=A_0/\bar A={config.A_0:g}/{A_bar:.3f}={N_h:.2f}$"
            "\n"
            rf"$N_h/A_0={N_h:.2f}/{config.A_0:g}={N_h / config.A_0:.2f}$ hives per acre",
            transform=bottom.transAxes,
            ha="center",
            va="top",
            linespacing=1.6,
        )
        mid = (n_1 + n_2) // 2
        bottom.set_xticks([n_1, mid, n_2], [day_label(k) for k in (n_1, mid, n_2)])
    axes[0, 0].set_ylabel("Foragers per hive $N_{f,n}$")
    axes[1, 0].set_ylabel("Acres per day $A_n$")
    fig.tight_layout()
    return fig
