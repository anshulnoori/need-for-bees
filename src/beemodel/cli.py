"""`uv run bees`: run the model and write the report figures.

Each step is skipped with a message until the functions it calls are written.
"""

import traceback

# Inputs for the sensitivity analysis, by their names in Parameters. Elasticity scales
# an input by 1 +/- step, which does not suit every input:
#   - survival rates S near 1 (S_p = 0.999) would go above 1; the death rate D = 1 - S
#     scales without that problem, so consider elasticities of D instead;
#   - stage lengths t_e, t_l, ... must be whole days; vary those over a range instead.
SENSITIVITY_INPUTS = ["E_max", "S_e", "S_l", "S_w", "S_f"]

# Day of year whose forager count is used for the hive estimate. May 1 matches the
# parameter table's example; choose the bloom date of the crop you model.
BLOOM_DAY = 121


def _missing(error: NotImplementedError) -> str:
    """Name of the function that raised NotImplementedError."""
    return traceback.extract_tb(error.__traceback__)[-1].name


def main() -> None:
    from beemodel.plotting import plot_h_w, plot_huang, plot_T, save

    for name, plot in (("fit-h_w", plot_h_w), ("fit-huang", plot_huang), ("fit-T", plot_T)):
        print(f"Wrote {save(plot(), name)}")
