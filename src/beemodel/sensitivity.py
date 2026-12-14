import csv
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from types import ModuleType

import numpy as np
from numpy.typing import NDArray

from beemodel import adults, brood, config

# Total adults, N_a

days = 730
n_k = list(range(50, days, 50))
years = [(0, 365), (365, 730)]


def N_a(days: int) -> NDArray[np.float64]:
    N_w, N_f = adults.N_w_N_f(days)
    N_a_n: NDArray[np.float64] = np.array(N_w) + np.array(N_f)
    return N_a_n


def measures(N_a_n: NDArray[np.float64]) -> list[float]:
    return [
        *(float(N_a_n[n]) for n in n_k),
        *(float(N_a_n[a:b].min()) for a, b in years),
        *(float(N_a_n[a:b].max()) for a, b in years),
    ]


# Parameters

E = brood.E
r_bar = config.r_bar
T_min = config.T_min
epsilon_90 = config.epsilon_n[90]


def mortality(
    module: ModuleType, name: str
) -> Callable[[float], list[tuple[ModuleType, str, object]]]:
    S = float(getattr(module, name))
    return lambda f: [(module, name, 1 - f * (1 - S))]


params: list[tuple[str, Callable[[float], list[tuple[ModuleType, str, object]]]]] = [
    ("E_n", lambda f: [(brood, "E", lambda n, N_f: f * E(n, N_f))]),
    ("1 - S_e", mortality(config, "S_e")),
    ("1 - S_l", mortality(config, "S_l")),
    ("1 - S_p", mortality(config, "S_p")),
    ("1 - S_w", lambda f: [*mortality(config, "S_w")(f), *mortality(config, "S_d")(f)]),
    ("1 - S_f", mortality(config, "S_f")),
    ("T_min", lambda f: [(config, "T_min", f * T_min)]),
    ("epsilon_90", lambda f: [(config, "epsilon_n", {90: f * epsilon_90})]),
    ("r_bar", lambda f: [(config, "r_bar", f * r_bar)]),
]


@contextmanager
def changed(changes: list[tuple[ModuleType, str, object]]) -> Iterator[None]:
    old = [getattr(module, name) for module, name, _ in changes]
    for module, name, value in changes:
        setattr(module, name, value)
    try:
        yield
    finally:
        for (module, name, _), value in zip(changes, old, strict=True):
            setattr(module, name, value)


# One at a time, up and down 10%

f_pm = ((1.1, "+10%"), (0.9, "-10%"))


@cache
def runs() -> tuple[NDArray[np.float64], dict[str, tuple[NDArray[np.float64], ...]]]:
    N_base = N_a(days)
    N_changed: dict[str, tuple[NDArray[np.float64], ...]] = {}
    for name, change in params:
        out = []
        for f, _ in f_pm:
            with changed(change(f)):
                out.append(N_a(days))
        N_changed[name] = tuple(out)
    return N_base, N_changed


def eta(x: float, y: float, f: float) -> float:
    return (y / x - 1) / (f - 1)


def eta_mean(name: str) -> tuple[float, float]:
    N_base, N_changed = runs()
    up, down = (
        eta(N_base.mean(), N_f.mean(), f) for N_f, (f, _) in zip(N_changed[name], f_pm, strict=True)
    )
    return up, down


def eta_n(name: str) -> NDArray[np.float64]:
    N_base, N_changed = runs()
    eta_f = [
        (N_f / N_base - 1) / (f - 1) for N_f, (f, _) in zip(N_changed[name], f_pm, strict=True)
    ]
    eta_avg: NDArray[np.float64] = (eta_f[0] + eta_f[1]) / 2
    return eta_avg


def ranked() -> list[str]:
    return sorted((name for name, _ in params), key=lambda x: -sum(map(abs, eta_mean(x))))


def oat() -> list[list[str]]:
    N_base, N_changed = runs()
    base = measures(N_base)
    return [
        [
            "variable",
            "change",
            *(f"N_a_{n}" for n in n_k),
            *(f"min_{y}" for y in (1, 2)),
            *(f"max_{y}" for y in (1, 2)),
            "mean_2yr",
        ],
        ["baseline", "", *(f"{x:.0f}" for x in base), f"{N_base.mean():.0f}"],
        *(
            [
                name,
                label,
                *(
                    f"{eta(x, y, f):.3f}".replace("-0.000", "0.000")
                    for x, y in zip(base, measures(N_f), strict=True)
                ),
                f"{eta_bar:.2f}".replace("-0.00", "0.00"),
            ]
            for name in ranked()
            for (f, label), N_f, eta_bar in zip(f_pm, N_changed[name], eta_mean(name), strict=True)
        ),
    ]


def latex(rows: list[list[str]]) -> str:
    """Body rows of the appendix table, one parameter change per row."""
    from beemodel.plotting import labels

    lines = []
    for name, change, *values in rows[1:]:
        cells = [labels.get(name, name.capitalize()), change.replace("%", r"\%"), *values]
        lines.append(" & ".join(cells) + r" \\")
    return "\n".join(lines) + "\n\\hline\n"


def main() -> None:
    rows = oat()
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    for row in rows:
        print("  ".join(x.rjust(w) for x, w in zip(row, widths, strict=True)))
    out = Path(__file__).parents[2] / "report" / "tables" / "sensitivity-oat.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as file:
        csv.writer(file).writerows(rows)
    out.with_suffix(".tex").write_text(latex(rows))
    print(f"Wrote {out} and {out.with_suffix('.tex')}")


if __name__ == "__main__":
    main()
