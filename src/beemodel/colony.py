"""Our colony model (the whiteboard model), simulated one day at a time.

Bees move through buckets: eggs -> larvae -> pupae -> workers -> foragers -> death.
Each bucket is split into daily age classes, as on the whiteboard (e_0, e_1, e_2, ...):
`eggs[k]` is the number of eggs that are k days old. Every day, each age class moves
one place along and is multiplied by that stage's daily survival rate S. Bees in the
oldest age class move on to the next bucket. The death rate is D = 1 - S.

One change from the whiteboard: a pupa bucket between larvae and workers. Without it,
an egg becomes an adult after t_e + t_l = 8 days instead of about 21. Set t_p = 0 to
get the whiteboard's four buckets exactly.

Values marked [Torres] come from Torres, Ricoy & Roybal (2015), PLoS ONE 10(7):
e0130966: stage lengths from Table 2, survival rates from Table 3 (set I), the
seasonal egg curve from Eq 32, and the winter rules from Section 3.
"""

from dataclasses import dataclass, replace

import numpy as np

from beemodel.season import s

WORKER_MAX_AGE = 400  # age classes kept for workers; winter workers can live ~180 days


@dataclass(frozen=True)
class ColonyParams:
    # Days spent in each stage (fixed). [Torres Table 2]
    t_e: int = 3  # egg
    t_l: int = 5  # larva
    t_p: int = 12  # pupa (added; 0 = whiteboard's four buckets)
    t_f: int = 14  # longest a forager lives before dying of old age

    # Worker-to-forager age, fixed for now. [Torres Table 2, n_hive]
    # The group is still deciding how t_w should depend on the colony.
    t_w: int = 21

    # Daily survival rates S (death rate D = 1 - S). [Torres Table 3, set I]
    S_e: float = 0.97
    S_l: float = 0.99
    S_p: float = 0.999
    S_w: float = 0.985
    S_w_winter: float = 0.99  # winter workers live longer [Torres Section 3]
    S_f: float = 0.955

    # Eggs laid per day: E_i = E_max * s(i). [Torres Eq 32, from HoPoMo]
    E_max: float = 1_600
    x: tuple[float, float, float, float, float] = (385, 30, 36, 155, 30)
    seasonal: bool = True  # False: E_i = E_max every day and no winter

    # Winter, Sep 17 (day 260) to Mar 5 (day 64): no eggs, no new foragers. [Torres Sec. 3]
    winter_start: int = 260
    winter_end: int = 64

    # Start: Mar 1 with 8,000 workers [Torres Section 3]; run one year.
    start_day: int = 60
    days: int = 365
    W_init: float = 8_000

    def with_changes(self, **changes) -> "ColonyParams":
        """Copy with some values changed, e.g. p.with_changes(S_f=0.9)."""
        return replace(self, **changes)


@dataclass(frozen=True)
class ColonyRun:
    """One value per simulated day for each bucket (P_e, P_l, P_p, P_w, P_f)."""

    day: np.ndarray  # day of year; counts past 365 after New Year
    E: np.ndarray  # eggs laid that day
    P_e: np.ndarray
    P_l: np.ndarray
    P_p: np.ndarray
    P_w: np.ndarray
    P_f: np.ndarray

    @property
    def adults(self) -> np.ndarray:
        return self.P_w + self.P_f

    @property
    def brood(self) -> np.ndarray:
        return self.P_e + self.P_l + self.P_p


def is_winter(day: int, p: ColonyParams) -> bool:
    d = day % 365
    return p.seasonal and (d >= p.winter_start or d <= p.winter_end)


def eggs_laid(day: int, p: ColonyParams) -> float:
    """E_i: eggs the queen lays on day i (no drones: we count all eggs as workers)."""
    if not p.seasonal:
        return p.E_max
    if is_winter(day, p):
        return 0.0
    return p.E_max * s(day, p.x)


def simulate(p: ColonyParams | None = None, **changes) -> ColonyRun:
    """Run the colony day by day from p.start_day for p.days days."""
    p = (p or ColonyParams()).with_changes(**changes)

    # One array per bucket; index k = bees that are k days into that stage.
    eggs = np.zeros(p.t_e)
    larvae = np.zeros(p.t_l)
    pupae = np.zeros(p.t_p)
    workers = np.zeros(WORKER_MAX_AGE)
    foragers = np.zeros(p.t_f)
    # Assumption: the starting workers are spread evenly over ages 0..t_w-1.
    workers[: p.t_w] = p.W_init / p.t_w

    out = {k: [] for k in ("day", "E", "P_e", "P_l", "P_p", "P_w", "P_f")}

    for day in range(p.start_day, p.start_day + p.days + 1):
        winter = is_winter(day, p)
        E_i = eggs_laid(day, p)
        S_w = p.S_w_winter if winter else p.S_w

        # Each stage: the oldest class survives one more day and leaves for the next
        # stage; everyone else gets one day older and survives with rate S; the new
        # arrivals become age 0. `advance` returns (new bucket, number leaving).
        eggs, hatched = advance(eggs, E_i, p.S_e)  # hatched = P_e(t_e - 1) * S_e
        larvae, pupated = advance(larvae, hatched, p.S_l)
        pupae, emerged = advance(pupae, pupated, p.S_p)
        workers, _ = advance(workers, emerged, S_w)  # leaving = died of old age

        # Workers aged t_w or more become foragers (not in winter: they stay home).
        if winter:
            recruits = 0.0
        else:
            recruits = workers[p.t_w :].sum()
            workers[p.t_w :] = 0.0
        foragers, _ = advance(foragers, recruits, p.S_f)  # leaving = old-age death

        for key, value in (
            ("day", day),
            ("E", E_i),
            ("P_e", eggs.sum()),
            ("P_l", larvae.sum()),
            ("P_p", pupae.sum()),
            ("P_w", workers.sum()),
            ("P_f", foragers.sum()),
        ):
            out[key].append(value)

    return ColonyRun(**{k: np.array(v) for k, v in out.items()})


def advance(bucket: np.ndarray, arrivals: float, S: float) -> tuple[np.ndarray, float]:
    """Move a bucket forward one day.

    Yesterday's class k becomes today's class k + 1 after surviving one day (times S).
    Yesterday's oldest class, after surviving one day, leaves the bucket. Today's
    class 0 is the arrivals, counted before any death in this stage.

    A bucket of length 0 (a stage that takes no time) passes arrivals straight on.
    """
    if len(bucket) == 0:
        return bucket, arrivals
    leaving = bucket[-1] * S
    new = np.empty_like(bucket)
    new[0] = arrivals
    new[1:] = bucket[:-1] * S
    return new, leaving
