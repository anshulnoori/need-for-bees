import pytest

from beemodel.parameters import Parameters
from beemodel.season import B0, s

X = Parameters().x


# Days count from 1 = Jan 1 (Torres et al. 2015, Section 2.5). Expected eggs/day at
# E0 = 1600 are from the same curve as listed in section a of the parameter table.
@pytest.mark.parametrize(
    ("day", "eggs"),
    [(1, 4), (60, 199), (121, 1428), (152, 1564), (182, 1370), (213, 687), (274, 20)],
)
def test_season_matches_published_curve(day, eggs):
    assert 1_600 * s(day, X) == pytest.approx(eggs, abs=5)


def test_season_wraps_into_next_year():
    assert s(152 + 365, X) == pytest.approx(s(152, X))


def test_drone_eggs_are_not_counted_as_workers():
    p = Parameters(drone_frac=0.25)
    assert B0(152, p) == pytest.approx(0.75 * 1_600 * s(152, X))


def test_constant_rate_without_seasons():
    assert B0(10, Parameters(seasonal=False, E0=1_500)) == 1_500
