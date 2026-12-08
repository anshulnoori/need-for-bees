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


def test_fit_solves_the_logistic_score_equations():
    # At the maximum of ell, sum(y - h) = sum((y - h) k) = sum((y - h) T) = 0.
    # 509 of the 10,814 Colin et al. (2022) bee-days are foraging starts.
    h = np.array([model.h_w(int(k), T) for k, T in zip(model.k_d, model.T_d, strict=True)])
    assert model.y_d.sum() == 509 and len(model.y_d) == 10_814
    for x in (np.ones_like(h), model.k_d, model.T_d):
        assert abs(np.sum((model.y_d - h) * x)) < 0.01 * np.sum(model.y_d * x)


def test_each_worker_age_class_splits_into_stayers_and_new_foragers(monkeypatch):
    # S_w = 0.985 and h_w = 1/4 at every age: 100 and 200 workers survive as 98.5 and 197,
    # a quarter of each becomes a forager, three quarters stay and age one day.
    monkeypatch.setattr(model, "h_w", lambda k, T_i: 0.25)
    w, f_0 = model.w_i([100.0, 200.0], 50)
    assert w == pytest.approx([model.w_0(50), 0.75 * 98.5, 0.75 * 197])
    assert f_0 == pytest.approx(0.25 * (98.5 + 197))


def test_full_forager_bucket_is_a_geometric_sum(monkeypatch):
    # Every day warm, f_0 = 1000: 1000 (1 + S_f + ... + S_f^41) = 1000 (1 - S_f^42) / (1 - S_f),
    # with S_f = 1 - 1/7.4 (Rueppell 2009 mean flight span).
    monkeypatch.setattr(model, "T_min", -100)
    f: list[float] = []
    for i in range(200):
        f = model.f_i(f, 1000.0, i)
    S_f = 1 - 1 / 7.4
    assert sum(f) == pytest.approx(1000 * (1 - S_f**42) / (1 - S_f))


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
