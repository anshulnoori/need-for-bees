import numpy as np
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


def test_no_eggs_before_day_0():
    assert E(-1) == 0
    assert P_p(model.t_e + model.t_l - 1) == 0


def test_full_buckets_match_torres_table_4():
    # Torres et al. (2015) Table 4, row I, E_0 = 1500: eggs 7.3%, larvae 11.2%,
    # pupae 26.0% of T. T = 59,824 from summing all five castes (paper: ~60,000).
    T = 59_824
    assert 100 * P_e(100) / T == pytest.approx(7.3, abs=0.05)
    assert 100 * P_l(100) / T == pytest.approx(11.2, abs=0.05)
    assert 100 * P_p(100) / T == pytest.approx(26.0, abs=0.05)


def test_workers_match_torres_table_4():
    # Table 4, row I: hive bees 39.0% of T = 59,824.
    P_w, _ = model.P_w_P_f(200)
    assert 100 * P_w[-1] / 59_824 == pytest.approx(39.0, abs=0.05)


def test_full_forager_bucket_is_a_geometric_sum(monkeypatch):
    # Every day warm: f_0 * (1 + S_f + ... + S_f^41) = f_0 * (1 - S_f^42) / (1 - S_f),
    # with S_f = 1 - 1/7.4 (Rueppell 2009 mean flight span), about 7.38 days of f_0.
    monkeypatch.setattr(model, "T_min", -100)
    _, P_f = model.P_w_P_f(200)
    f_0 = 1500 * 0.97**3 * 0.99**5 * 0.999**12 * 0.985**21
    S_f = 1 - 1 / 7.4
    assert P_f[-1] == pytest.approx(f_0 * (1 - S_f**42) / (1 - S_f))


def test_shorter_t_w_moves_every_older_cohort_to_foragers(monkeypatch):
    monkeypatch.setattr(model, "T_min", -100)
    # t_w drops from 21 to 18 on day 99: workers aged 18-21 all become foragers that day,
    # and the foragers aged 41 yesterday reach t_f = 42 and are removed.
    _, P_f = model.P_w_P_f(99)
    monkeypatch.setattr(model, "t_w", lambda i: 21 if i < 99 else 18)
    P_w, P_f2 = model.P_w_P_f(100)
    w_0, S_w, S_f = model.w_0, model.S_w, model.S_f
    assert P_w[-1] == pytest.approx(sum(w_0(99 - k) * S_w**k for k in range(18)))
    joined = sum(w_0(99 - k) * S_w**k for k in range(18, 22))
    oldest = w_0(98 - 41 - 21) * S_w**21 * S_f**41
    assert P_f2[-1] == pytest.approx(S_f * (P_f[-1] - oldest) + joined)


def test_delta_adds_drones_without_changing_worker_eggs(monkeypatch):
    # delta = 0.25 drone eggs per worker egg, S_d = 1, t_d = 54:
    # P_d = 0.25 * 1500 * 54 = 20,250, and the worker egg bucket is unchanged.
    P_e_before = P_e(100)
    monkeypatch.setattr(model, "delta", lambda i: 0.25)
    assert model.P_d(100) == pytest.approx(20_250)
    assert P_e(100) == pytest.approx(P_e_before)


def test_fourier_coefficients_match_their_sums():
    # a_n = (2/365) sum F_i cos(2 pi n i / 365), b_n = (2/365) sum F_i sin(2 pi n i / 365);
    # a_0 / 2 is the mean.
    F = np.array(model.F)
    w = 2 * np.pi * np.arange(365) / 365
    assert model.a[0] / 2 == pytest.approx(F.mean())
    assert model.a[1] == pytest.approx(2 / 365 * (F * np.cos(w)).sum())
    assert model.b[1] == pytest.approx(2 / 365 * (F * np.sin(w)).sum())
    assert model.b[0] == pytest.approx(0)


def test_temperature_repeats_yearly_and_matches_ames():
    assert model.T(400) == pytest.approx(model.T(35))
    # NOAA normals, Ames 8 WSW: 20.0 F on Jan 15 (day 14), 74.2 F on Jul 16 (day 196).
    assert model.T(14) == pytest.approx(20.0, abs=3.6)
    assert model.T(196) == pytest.approx(74.2, abs=3.6)


def test_foragers_get_hive_survival_on_cold_days():
    # Ames normals: 20.0 F on Jan 15 (day 14), 74.2 F on Jul 16 (day 196).
    assert model.S_f_i(14) == model.S_w
    assert model.S_f_i(196) == model.S_f
    assert model.t_f(14) == 179
    assert model.t_f(196) == 42
