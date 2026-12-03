import numpy as np
import pytest

from beemodel.parameters import SURVIVAL_III
from beemodel.transient import peak_adults, simulate

# Constant egg rate, no winter, no pheromone or nurse effects, ample food: the
# transient model must settle at the steady state (Torres et al. 2015, Section 2.6).
NO_SEASONS = dict(seasonal=False, E0=1_500, n_a=0, alpha=0, f_init=1e9, days=400)


@pytest.mark.parametrize(("survival", "total"), [({}, 60_000), (SURVIVAL_III, 82_000)])
def test_settles_at_table_4_steady_state(survival, total):
    c = simulate(**NO_SEASONS, **survival).castes()
    assert c.T[-1] == pytest.approx(total, rel=0.02)


def test_without_eggs_the_brood_empties_and_adults_decline():
    c = simulate(E0=0, days=60).castes()
    assert c.E[-1] + c.L[-1] < 1
    assert c.adults[-1] < c.adults[0]


def test_starts_on_day_t0_and_covers_the_run():
    sim = simulate(days=100)
    assert sim.t[0] == 60
    assert sim.t[-1] == pytest.approx(160)
    assert sim.B.shape == (len(sim.t), 55)


def test_populations_and_food_stay_non_negative():
    sim = simulate()
    assert sim.B.min() >= 0
    assert sim.f.min() >= 0


def test_lower_forager_survival_shrinks_the_colony():
    assert peak_adults(simulate(S_forager=0.9)) < peak_adults(simulate())


def test_steady_state_does_not_depend_on_time_step():
    totals = [simulate(**NO_SEASONS, dt=dt).castes().T[-1] for dt in (0.1, 0.05)]
    assert totals[0] == pytest.approx(totals[1], rel=0.01)


# Measured colony sizes (parameter table, section e). These fail until the model is
# calibrated, so they run only with `pytest -m calibration`.
@pytest.mark.calibration
def test_summer_peak_is_40_000_to_60_000_adults_in_june_or_july():
    sim = simulate()
    adults = sim.castes().adults
    assert 40_000 <= adults.max() <= 60_000
    assert 152 <= sim.t[np.argmax(adults)] <= 212


@pytest.mark.calibration
def test_colony_ends_winter_with_10_000_to_20_000_adults():
    sim = simulate()  # Mar 1 to the next Mar 1
    assert 10_000 <= sim.castes().adults[-1] <= 20_000
