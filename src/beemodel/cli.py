from beemodel.plotting import plot_h_w, plot_huang, plot_T, save


def main() -> None:
    for name, plot in (("fit-h_w", plot_h_w), ("fit-huang", plot_huang), ("fit-T", plot_T)):
        print(f"Wrote {save(plot(), name)}")
