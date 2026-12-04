import numpy as np
import pytest

from beemodel.colony import ColonyParams, simulate

# Constant laying, no winter: the setting of Torres et al. (2015) Table 4.
NO_SEASONS = dict(seasonal=False, E_max=1_500, W_init=0, days=400)


def test_eggs_match_whiteboard_sum():
    # P_e,i = sum over k = 0..t_e-1 of E_(i-k) * S_e^k
    p = ColonyParams()
    run = simulate(p)
    for i in range(10, 200):
        expected = sum(run.E[i - k] * p.S_e**k for k in range(p.t_e))
        assert run.P_e[i] == pytest.approx(expected)


def test_larvae_match_whiteboard_recursion():
    # L_i = L_(i-1) S_l - E_(i-t_e-t_l) S_e^t_e S_l^t_l + E_(i-t_e) S_e^t_e
    p = ColonyParams()
    run = simulate(p)

    def E(j):  # no eggs before the run starts
        return run.E[j] if j >= 0 else 0.0

    L = 0.0
    for i in range(len(run.day)):
        L = (
            L * p.S_l
            - E(i - p.t_e - p.t_l) * p.S_e**p.t_e * p.S_l**p.t_l
            + E(i - p.t_e) * p.S_e**p.t_e
        )
        assert run.P_l[i] == pytest.approx(L, abs=1e-6)


@pytest.mark.parametrize("t_p", [12, 0])
def test_first_adults_emerge_after_the_brood_stages(t_p):
    p = ColonyParams(t_p=t_p, **NO_SEASONS)
    run = simulate(p)
    first_worker_day = int(np.argmax(run.P_w > 0))
    assert first_worker_day == p.t_e + p.t_l + t_p


# Torres et al. (2015) Table 4, E0 = 1500: total bees T and caste shares in percent.
@pytest.mark.parametrize(
    ("survival", "total", "shares"),
    [
        ({}, 60_000, (7.3, 11.2, 26.0, 39.0, 16.5)),
        (
            dict(S_e=1.0, S_l=1.0, S_p=1.0, S_w=1.0, S_f=1.0),
            82_000,
            (5.5, 9.1, 21.8, 38.2, 25.5),
        ),
    ],
)
def test_settles_at_torres_table_4(survival, total, shares):
    run = simulate(**NO_SEASONS, **survival)
    parts = [run.P_e[-1], run.P_l[-1], run.P_p[-1], run.P_w[-1], run.P_f[-1]]
    T = sum(parts)
    assert T == pytest.approx(total, rel=0.01)
    assert [100 * x / T for x in parts] == pytest.approx(shares, abs=0.15)


def test_no_new_foragers_in_winter():
    run = simulate(start_day=280, days=60)  # Oct 7 to Dec 6
    assert run.P_f[-1] == 0
    assert run.P_w[-1] > 0


# Measured colony sizes (parameter table, section e). These fail until the model is
# calibrated, so they run only with `pytest -m calibration`.
@pytest.mark.calibration
def test_summer_peak_is_40_000_to_60_000_adults_in_june_or_july():
    run = simulate()
    assert 40_000 <= run.adults.max() <= 60_000
    assert 152 <= run.day[np.argmax(run.adults)] <= 212


@pytest.mark.calibration
def test_colony_ends_winter_with_10_000_to_20_000_adults():
    run = simulate()  # Mar 1 to the next Mar 1
    assert 10_000 <= run.adults[-1] <= 20_000
