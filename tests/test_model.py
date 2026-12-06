import pytest

from beemodel import model
from beemodel.model import E, P_e, P_l, P_p


def step_buckets(days):
    """Step every age class forward one day at a time (no sums), from day 0."""
    S_e, t_e, S_l, t_l = model.S_e, model.t_e, model.S_l, model.t_l
    S_p, t_p = model.S_p, model.t_p
    eggs, larvae, pupae = [0.0] * t_e, [0.0] * t_l, [0.0] * t_p
    totals = []
    for i in range(days):
        hatched, pupated = S_e * eggs[-1], S_l * larvae[-1]
        eggs = [E(i)] + [S_e * v for v in eggs[:-1]]
        larvae = [hatched] + [S_l * v for v in larvae[:-1]]
        pupae = [pupated] + [S_p * v for v in pupae[:-1]]
        totals.append((sum(eggs), sum(larvae), sum(pupae)))
    return totals


def test_sums_match_day_by_day_steps():
    for i, (eggs, larvae, pupae) in enumerate(step_buckets(250)):
        assert P_e(i) == pytest.approx(eggs)
        assert P_l(i) == pytest.approx(larvae)
        assert P_p(i) == pytest.approx(pupae)


@pytest.mark.parametrize(("i", "eggs"), [(121, 1428), (152, 1564), (182, 1370), (213, 687)])
def test_laying_curve(i, eggs):
    # 1600 s(i) at May 1, Jun 1, Jul 1, Aug 1 (Torres Eq 32 with x = 385, 30, 36, 155, 30)
    assert E(i) == pytest.approx(eggs, abs=1)


def test_no_eggs_before_the_run_starts():
    assert E(model.i_0 - 1) == 0
    assert P_p(model.i_0 + model.t_e + model.t_l - 1) == 0


def test_constant_laying_matches_torres_table_4(monkeypatch):
    # Torres et al. (2015) Table 4, row I, E_0 = 1500: eggs 7.3%, larvae 11.2%,
    # pupae 26.0% of T. T = 59,824 from summing all five castes (paper: ~60,000).
    monkeypatch.setattr(model, "E", lambda i: 1500.0 if i >= 0 else 0.0)
    T = 59_824
    assert 100 * P_e(100) / T == pytest.approx(7.3, abs=0.05)
    assert 100 * P_l(100) / T == pytest.approx(11.2, abs=0.05)
    assert 100 * P_p(100) / T == pytest.approx(26.0, abs=0.05)
