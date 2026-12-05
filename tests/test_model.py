import pytest

from beemodel import model
from beemodel.model import P_e, P_l, P_p


def step_buckets(days):
    """Step every age class forward one day at a time (no formulas)."""
    E, S_e, t_e = model.E, model.S_e, model.t_e
    S_l, t_l, S_p, t_p = model.S_l, model.t_l, model.S_p, model.t_p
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
    for i, (eggs, larvae, pupae) in enumerate(step_buckets(30)):
        assert P_e(i) == pytest.approx(eggs)
        assert P_l(i) == pytest.approx(larvae)
        assert P_p(i) == pytest.approx(pupae)


def test_full_buckets_match_torres_table_4():
    # Torres et al. (2015) Table 4, row I, E_0 = 1500: eggs 7.3%, larvae 11.2%,
    # pupae 26.0% of T. T = 59,824 from summing all five castes (paper: ~60,000).
    T = 59_824
    assert 100 * P_e(100) / T == pytest.approx(7.3, abs=0.05)
    assert 100 * P_l(100) / T == pytest.approx(11.2, abs=0.05)
    assert 100 * P_p(100) / T == pytest.approx(26.0, abs=0.05)
