"""`uv run bees`: run the model and write the report figures.

Each step is skipped with a message until the functions it calls are written.
"""

import traceback

from beemodel import plotting
from beemodel.colony import ColonyParams, simulate
from beemodel.parameters import ALMOND, FIELD_ACRES
from beemodel.pollination import hives_needed
from beemodel.sensitivity import elasticities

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
    p = ColonyParams()
    run = simulate(p)
    i = int(run.adults.argmax())
    print(f"Peak adults: {run.adults[i]:,.0f} on day {run.day[i]}")
    print(f"Adults at the end (day {run.day[-1]}): {run.adults[-1]:,.0f}")
    for name, fig in [
        ("populations", plotting.plot_populations(run)),
        ("stages", plotting.plot_stages(run)),
    ]:
        print(f"Wrote {plotting.save(fig, name)}")

    def peak_adults(q: ColonyParams) -> float:
        return float(simulate(q).adults.max())

    try:
        values = elasticities(peak_adults, SENSITIVITY_INPUTS, p=p)
        fig = plotting.plot_elasticities(values, "peak adults")
        print(f"Wrote {plotting.save(fig, 'elasticities')}")
    except NotImplementedError as e:
        print(f"Skipped the sensitivity analysis: {_missing(e)}() is not written yet.")

    try:
        hives = hives_needed(
            foragers_per_hive=float(run.P_f[list(run.day).index(BLOOM_DAY)]),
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
