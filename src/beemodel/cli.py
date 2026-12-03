"""`uv run bees`: run the model and write the report figures.

Each step is skipped with a message until the functions it calls are written.
"""

import traceback

from beemodel import plotting
from beemodel.parameters import ALMOND, FIELD_ACRES, Parameters
from beemodel.pollination import hives_needed
from beemodel.sensitivity import elasticities
from beemodel.transient import foragers_on_day, peak_adults, simulate

# Inputs for the sensitivity analysis, by their names in Parameters. Elasticity scales
# an input by 1 +/- step, which does not suit every input:
#   - survival rates S near 1 (S_pupae = 0.999) would go above 1; mortality m = 1 - S
#     scales without that problem, so consider elasticities of m instead;
#   - drone_frac has base value 0, and n_egg..n_forager must be whole days;
#     vary those over a range of values instead.
SENSITIVITY_INPUTS = ["E0", "p", "alpha", "R_LH_healthy", "R_FH_healthy"]

# Day of year whose forager count is used for the hive estimate. May 1 matches the
# parameter table's example; choose the bloom date of the crop you model.
BLOOM_DAY = 121


def _missing(error: NotImplementedError) -> str:
    """Name of the function that raised NotImplementedError."""
    return traceback.extract_tb(error.__traceback__)[-1].name


def main() -> None:
    p = Parameters()

    try:
        sim = simulate(p)
        print(f"Peak adults: {peak_adults(sim):,.0f}")
        print(f"Wrote {plotting.save(plotting.plot_populations(sim), 'populations')}")
    except NotImplementedError as e:
        print(f"Skipped the population run: {_missing(e)}() is not written yet.")
        return

    try:
        values = elasticities(lambda q: peak_adults(simulate(q)), SENSITIVITY_INPUTS, p=p)
        fig = plotting.plot_elasticities(values, "peak adults")
        print(f"Wrote {plotting.save(fig, 'elasticities')}")
    except NotImplementedError as e:
        print(f"Skipped the sensitivity analysis: {_missing(e)}() is not written yet.")

    try:
        hives = hives_needed(
            foragers_per_hive=foragers_on_day(sim, BLOOM_DAY),
            flowers_per_acre=ALMOND.flowers_per_acre,
            acres=FIELD_ACRES,
            visits_per_flower=ALMOND.visits_per_flower,
            bloom_days=ALMOND.bloom_days,
            flowers_per_forager_day=2_400,
            rho=0.25,
            weather=1.0,
        )
        low, high = ALMOND.guideline_hives_per_acre
        print(
            f"Hives for {FIELD_ACRES} acres of {ALMOND.name}: {hives} "
            f"(guideline {low * FIELD_ACRES:.0f}-{high * FIELD_ACRES:.0f})"
        )
    except NotImplementedError as e:
        print(f"Skipped the hive count: {_missing(e)}() is not written yet.")
