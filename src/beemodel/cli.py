from beemodel import config, hives
from beemodel.plotting import (
    loss_runs,
    plot_eta_n,
    plot_h_w,
    plot_hives,
    plot_huang,
    plot_loss,
    plot_loss_hives,
    plot_R,
    plot_T,
    plot_tornado,
    save,
)


def main() -> None:
    for name, plot in (
        ("fit-h_w", plot_h_w),
        ("fit-huang", plot_huang),
        ("fit-T", plot_T),
        ("rain-R", plot_R),
        ("sensitivity-tornado", plot_tornado),
        ("sensitivity-time", plot_eta_n),
        ("sudden-loss", plot_loss),
        ("sudden-loss-hives", plot_loss_hives),
        ("hives-bloom", plot_hives),
    ):
        print(f"Wrote {save(plot(), name)}")
    _, N_f = loss_runs(config.n_2 + 366)["baseline"]
    for year in (1, 2):
        n_1, n_2 = config.n_1 + 365 * (year - 1), config.n_2 + 365 * (year - 1)
        print(f"N_h (year {year}) = {hives.N_h(N_f, n_1, n_2):.2f}")
