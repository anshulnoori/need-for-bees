import numpy as np
import pytest

from beemodel import adults, brood, drones, fitting, temperature
from beemodel.brood import E, N_e, N_l, N_p


def step_buckets(days):
    # Age every class one day at a time, no convolution.
    buckets = [(brood.S_e, brood.t_e), (brood.S_l, brood.t_l), (brood.S_p, brood.t_p)]
    ages = [[0.0] * t for _, t in buckets]
    totals = []
    for i in range(days):
        new = E(i)
        for b, (S, _) in enumerate(buckets):
            old = ages[b]
            ages[b] = [new] + [S * x for x in old[:-1]]
            new = S * old[-1]
        totals.append((*(sum(a) for a in ages), new))
    return totals


def test_convolutions_match_day_by_day_steps():
    steps = step_buckets(120)
    for x, got in enumerate((N_e(120), N_l(120), N_p(120), brood.w_0(120))):
        assert got == pytest.approx([t[x] for t in steps])


def test_first_workers_emerge_on_day_20():
    # 3 + 5 + 12 = 20 days: E_i S_e^3 S_l^5 S_p^12 eggs laid on day i become workers on day i + 20.
    assert E(-1) == 0
    w_0 = brood.w_0(130)
    assert w_0[19] == 0
    assert w_0[120] == pytest.approx(E(100) * 0.97**3 * 0.99**5 * 0.999**12)


def test_fit_is_the_maximum_of_ell():
    # 1,621 of Prado et al.'s 56,661 bee-days are foraging starts. Moving any of
    # beta_0, beta_1, beta_2, beta_3 by 1% in either direction lowers ell.
    f = fitting
    assert f.y_d.sum() == 1_621 and len(f.y_d) == 56_661
    p = np.array([f.beta_0, f.beta_1, f.beta_2, f.beta_3])
    for n in range(4):
        for step in (0.99, 1.01):
            moved = p.copy()
            moved[n] *= step
            assert f.ell(moved) < f.ell(p)


def test_h_w_is_zero_when_young_and_levels_off_at_the_temperature_line():
    f = fitting
    assert f.h_w(0, 65, f.r_bar) < 0.001
    k_half = int(round(-f.beta_0 / f.beta_1))
    assert f.h_w(k_half, 65, f.r_bar) == pytest.approx((f.beta_2 + 65 * f.beta_3) / 2, rel=0.1)
    assert f.h_w(60, 80, f.r_bar) == pytest.approx(f.beta_2 + 80 * f.beta_3, rel=1e-6)


def test_fewer_foragers_raise_h_w_by_e_to_the_beta_4_delta_r():
    # beta_4 = -7.07: dropping r by 0.1 below normal multiplies h_w by e^0.707, about 2.03.
    # At Davis's warmest T_i with no foragers, h_w is still below 1.
    f = fitting
    assert f.beta_4 == pytest.approx(-7.07, abs=0.01)
    ratio = f.h_w(30, 70, f.r_bar - 0.1) / f.h_w(30, 70, f.r_bar)
    assert ratio == pytest.approx(np.exp(0.1 * 7.067), rel=1e-3)
    assert f.h_w(60, max(temperature.T(i) for i in range(365)), 0.0) < 1


def test_each_worker_age_class_splits_into_stayers_and_new_foragers(monkeypatch):
    # S_w = 0.985 and h_w = 1/4 at every age: 100 and 200 workers survive as 98.5 and 197,
    # a quarter of each becomes a forager, three quarters stay and age one day.
    monkeypatch.setattr(adults, "h_w", lambda k, T, r: 0.25)
    w, f_0 = adults.w_i([100.0, 200.0], 1000.0, 50, 0.3)
    assert w == pytest.approx([1000.0, 0.75 * 98.5, 0.75 * 197])
    assert f_0 == pytest.approx(0.25 * (98.5 + 197))


def test_full_forager_bucket_is_a_geometric_sum(monkeypatch):
    # Every day warm, f_0 = 1000 for 200 days: 1000 (1 + S_f + ... + S_f^199)
    # = 1000 (1 - S_f^200) / (1 - S_f),
    # with S_f = 1 - 1/7.4 (Rueppell 2009 mean flight span).
    monkeypatch.setattr(adults, "T_min", -100)
    f: list[float] = []
    for i in range(200):
        f = adults.f_i(f, 1000.0, i)
    S_f = 1 - 1 / 7.4
    assert sum(f) == pytest.approx(1000 * (1 - S_f**200) / (1 - S_f))


def test_drone_eggs_add_drones_without_changing_worker_eggs(monkeypatch):
    # d_0 = 0.25 * 1500 drone eggs a day, S_d = 1, t_d = 54:
    # N_d = 0.25 * 1500 * 54 = 20,250, and the worker egg bucket is unchanged.
    N_e_before = N_e(101)
    monkeypatch.setattr(drones, "d_0", lambda days: np.full(days, 0.25 * 1500))
    assert drones.N_d(100)[99] == pytest.approx(20_250)
    assert N_e(101) == pytest.approx(N_e_before)


def test_day_length_matches_almanac_at_davis():
    # Sunrise to sunset at 38.535 N (Davis, California), from the astral package:
    # 14.85 h on June 21 (day 171) and 9.46 h on December 21 (day 354).
    D = drones.D(np.array([171, 354]))
    assert D[0] == pytest.approx(14.85, abs=0.05)
    assert D[1] == pytest.approx(9.46, abs=0.05)


def test_fourier_coefficients_match_their_sums():
    # a_n = (2/365) sum T~_i cos(2 pi n i / 365), b_n = (2/365) sum T~_i sin(2 pi n i / 365);
    # a_0 / 2 is the mean.
    T_tilde = np.array(temperature.T_tilde)
    w = 2 * np.pi * np.arange(365) / 365
    assert temperature.a[0] / 2 == pytest.approx(T_tilde.mean())
    assert temperature.a[1] == pytest.approx(2 / 365 * (T_tilde * np.cos(w)).sum())
    assert temperature.b[1] == pytest.approx(2 / 365 * (T_tilde * np.sin(w)).sum())
    assert temperature.b[0] == pytest.approx(0)


def test_temperature_repeats_yearly_and_matches_davis():
    assert temperature.T(400) == pytest.approx(temperature.T(35))
    # NOAA normals, Davis 2 WSW Exp Farm: 46.7 F on Jan 15 (day 14), 75.5 F on Jul 16 (day 196).
    assert temperature.T(14) == pytest.approx(46.7, abs=3.6)
    assert temperature.T(196) == pytest.approx(75.5, abs=3.6)


def test_foragers_get_hive_survival_on_cold_days():
    # Davis normals: 46.7 F on Jan 15 (day 14), 75.5 F on Jul 16 (day 196).
    assert adults.S_f_i(14) == adults.S_w
    assert adults.S_f_i(196) == adults.S_f
