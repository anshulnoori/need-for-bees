"""Requirement 3: how many hives a 20-acre field needs.

Spec: parameter table, section f ("Plausibility check for 20 acres") and the
"Suggested model specification", section 5.
"""


def hives_needed(
    foragers_per_hive: float,
    flowers_per_acre: float,
    acres: float,
    visits_per_flower: float,
    bloom_days: float,
    flowers_per_forager_day: float,
    rho: float,
    weather: float,
) -> int:
    """Whole number of hives whose foragers supply the flower visits the field needs.

    needed per day = flowers in the field x visits per flower / bloom days
    one hive per day = share of foragers on the crop (rho) x foragers
                       x flowers per forager per day x share of good-weather days
    """
    raise NotImplementedError
