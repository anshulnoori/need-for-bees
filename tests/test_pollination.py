import pytest

from beemodel.pollination import hives_needed

ALMOND_EXAMPLE = dict(
    foragers_per_hive=2_305,
    flowers_per_acre=3_100_000,
    acres=20,
    visits_per_flower=2,
    bloom_days=3,
    flowers_per_forager_day=2_400,
    rho=0.25,
    weather=1.0,
)


def test_almond_example_from_the_parameter_table():
    # 3.1e6 * 20 * 2 / 3 = 41.3 million visits/day; one hive gives 0.25 * 2,305 * 2,400
    # = 1.38 million; 41.3 / 1.38 = 29.9, rounded up to whole hives.
    assert hives_needed(**ALMOND_EXAMPLE) == 30


def test_rounds_up_to_whole_hives():
    # Exactly 1.5 hives' worth of visits needs 2 hives, not 1.
    one_hive = 0.25 * 2_305 * 2_400
    acres = 1.5 * one_hive * 3 / (3_100_000 * 2)
    assert hives_needed(**{**ALMOND_EXAMPLE, "acres": acres}) == 2


@pytest.mark.parametrize(("name", "factor"), [("acres", 2), ("rho", 0.5), ("weather", 0.5)])
def test_hives_scale_with_demand_and_supply(name, factor):
    changed = {**ALMOND_EXAMPLE, name: ALMOND_EXAMPLE[name] * factor}
    assert hives_needed(**changed) in (59, 60)
