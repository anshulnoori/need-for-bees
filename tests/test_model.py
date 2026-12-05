import pytest

from beemodel.model import P_e, P_l, P_p


def step_buckets(days):
    """Step every age class forward one day at a time (no formulas) for the test values."""
    E, S_e, t_e, S_l, t_l, S_p, t_p = 100, 0.9, 3, 0.8, 5, 0.95, 4
    eggs, larvae, pupae = [0.0] * t_e, [0.0] * t_l, [0.0] * t_p
    totals = []
    for _ in range(days):
        hatched, pupated = S_e * eggs[-1], S_l * larvae[-1]
        eggs = [E] + [S_e * x for x in eggs[:-1]]
        larvae = [hatched] + [S_l * x for x in larvae[:-1]]
        pupae = [pupated] + [S_p * x for x in pupae[:-1]]
        totals.append((sum(eggs), sum(larvae), sum(pupae)))
    return totals


def test_formulas_match_day_by_day_steps():
    for i, (eggs, larvae, pupae) in enumerate(step_buckets(20)):
        assert P_e(i) == pytest.approx(eggs)
        assert P_l(i) == pytest.approx(larvae)
        assert P_p(i) == pytest.approx(pupae)


def test_full_buckets():
    # 100(1 + 0.9 + 0.81) = 271
    assert P_e(10) == pytest.approx(271)
