"""Model inputs, named after the variables of Torres, Ricoy & Roybal (2015).

Torres D.J., Ricoy U.M., Roybal S. "Modeling Honey Bee Populations." PLoS ONE 10(7):
e0130966. https://doi.org/10.1371/journal.pone.0130966 (Table 1 lists the variables.)

Defaults are the paper's values unless a comment says otherwise. Check each one
against the paper before relying on it, and cite it in the report's notation table.
Units are bees, grams, and days.
"""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Parameters:
    # Queen. Seasonal egg-laying rate B0(t) = E0 * s(t) (Eq 14; Section 2.5 uses 1600).
    # Table 4's steady state uses a constant E0 = 1500.
    E0: float = 1_600
    x: tuple[float, float, float, float, float] = (385, 30, 36, 155, 30)  # s(t), Eq 32
    # Share of eggs that are drones. Not in Torres et al., who count drones with hive bees;
    # added for requirement 2 (fertilized/unfertilized ratio). 0 reproduces the paper.
    drone_frac: float = 0.0

    # Days spent in each caste (Table 2). They add up to 55 age classes B_1..B_55.
    n_egg: int = 3
    n_larvae: int = 5
    n_pupae: int = 12
    n_hive: int = 21
    n_forager: int = 14

    # Daily survival rate in each caste, set I (Table 3). Mortality m = 1 - S.
    S_egg: float = 0.97
    S_larvae: float = 0.99
    S_pupae: float = 0.999
    S_hive: float = 0.985
    S_forager: float = 0.955

    # Winter, Sep 17 (day 260) to Mar 5 (day 64): no eggs, no foraging, hive-bee
    # mortality 0.01 (Section 3).
    winter_start: float = 260
    winter_end: float = 64
    S_hive_winter: float = 0.99

    # Food (Table 6 and Section 2.2), grams per bee per day.
    C_egg: float = 0.0
    C_larvae: float = 0.018
    C_pupae: float = 0.0
    C_hive: float = 0.007
    C_forager: float = 0.007
    p: float = 0.1  # food one forager brings in per day (Russell et al. 2013)
    S_min_H: float = 0.5  # lowest hive-bee survival factor when food runs out
    S_min_F: float = 0.67  # lowest forager survival factor when food runs out

    # Nurse bees and larvae (Eqs 8-9): larval survival is multiplied by r**alpha when
    # there are too few nurses per larva.
    R_LH_healthy: float = 2.0  # healthy hive bees per larva (Schmickl & Crailsheim)
    alpha: float = 0.25

    # Pheromones (Section 2.3): hive-bee maturation speeds up or slows down to keep
    # H/F near a healthy ratio. n_a = 0 switches this off.
    R_FH_healthy: float = 2.3
    n_a: int = 6  # oldest hive-bee days whose maturation can change

    # Run (Sections 2.4-2.5 and 3): start Mar 1 with 8,000 hive bees and 2,000 g of food.
    H_init: float = 8_000
    f_init: float = 2_000
    t0: float = 60  # day of year; 1 = Jan 1
    days: float = 365
    dt: float = 0.1  # Euler time step in days (2.4 h); the paper finds 0.25 or less is needed
    seasonal: bool = True  # False: constant egg rate E0 and no winter, as in Section 2.6

    @property
    def n_total(self) -> int:
        """Number of daily age classes, from the first egg day to the last forager day."""
        return self.n_egg + self.n_larvae + self.n_pupae + self.n_hive + self.n_forager

    def with_changes(self, **changes: float) -> "Parameters":
        """Return a copy with some values changed, e.g. p.with_changes(S_forager=0.9)."""
        return replace(self, **changes)


# The other survival sets of Table 3, for p.with_changes(**SURVIVAL_II).
SURVIVAL_II = dict(S_egg=0.94, S_larvae=0.917, S_pupae=0.985, S_hive=0.985, S_forager=0.9)
SURVIVAL_III = dict(S_egg=1.0, S_larvae=1.0, S_pupae=1.0, S_hive=1.0, S_forager=1.0)


@dataclass(frozen=True)
class Crop:
    """A crop in the 20-acre field (section f of the parameter table)."""

    name: str
    flowers_per_acre: float
    visits_per_flower: float  # visits each flower needs during its receptive period
    bloom_days: float  # days a flower is receptive
    guideline_hives_per_acre: tuple[float, float]  # extension recommendation, low and high


ALMOND = Crop("almond", 3_100_000, 2, 3, (2.0, 2.5))

FIELD_ACRES = 20  # the problem's parcel: 20 acres = 81,000 m^2
