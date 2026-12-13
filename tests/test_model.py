import numpy as np
import pytest

from beemodel import adults, brood, config, drones, fitting, hives, start, weather
from beemodel.brood import E, N_e, N_l, N_p


def step_buckets(days):
    # Age every class one day at a time, no convolution.
    buckets = [(config.S_e, config.t_e), (config.S_l, config.t_l), (config.S_p, config.t_p)]
    ages = [[0.0] * t for _, t in buckets]
    totals = []
    for n in range(-sum(t for _, t in buckets), days):
        new = E(n)
        for b, (S, _) in enumerate(buckets):
            old = ages[b]
            ages[b] = [new] + [S * x for x in old[:-1]]
            new = S * old[-1]
        if n >= 0:
            totals.append((*(sum(a) for a in ages), new))
    return totals


def test_convolutions_match_day_by_day_steps():
    steps = step_buckets(120)
    for x, got in enumerate((N_e(120), N_l(120), N_p(120), brood.w_0(120))):
        assert got == pytest.approx([t[x] for t in steps])


def test_first_workers_emerge_on_day_20():
    # 3 + 5 + 12 = 20 days: E_n S_e^3 S_l^5 S_p^12 eggs laid on day n become workers on day n + 20.
    # Before day 0 the queen lays what E_n gives for the same date a year earlier.
    assert E(-1) == E(364)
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
    assert f.h_w(0, 18, config.r_bar) < 0.001
    k_half = int(round(-f.beta_0 / f.beta_1))
    assert f.h_w(k_half, 18, config.r_bar) == pytest.approx((f.beta_2 + 18 * f.beta_3) / 2, rel=0.1)
    assert f.h_w(60, 27, config.r_bar) == pytest.approx(f.beta_2 + 27 * f.beta_3, rel=1e-6)


def test_fewer_foragers_raise_h_w_by_e_to_the_beta_4_delta_r():
    # beta_4 = -7.07: dropping r by 0.1 below normal multiplies h_w by e^0.707, about 2.03.
    # At Davis's warmest T_n with no foragers, h_w is still below 1.
    f = fitting
    assert f.beta_4 == pytest.approx(-7.07, abs=0.01)
    ratio = f.h_w(30, 21, config.r_bar - 0.1) / f.h_w(30, 21, config.r_bar)
    assert ratio == pytest.approx(np.exp(0.1 * 7.067), rel=1e-3)
    assert f.h_w(60, max(weather.T(i) for i in range(365)), 0.0) < 1


def test_each_worker_age_class_splits_into_stayers_and_new_foragers(monkeypatch):
    # S_w = 0.985 and h_w = 1/4 at every age: 100 and 200 workers survive as 98.5 and 197,
    # a quarter of each becomes a forager, three quarters stay and age one day.
    monkeypatch.setattr(adults, "h_w", lambda k, T, r: 0.25)
    w, f_0 = adults.w_n([100.0, 200.0], 1000.0, 50, 0.3)
    assert w == pytest.approx([1000.0, 0.75 * 98.5, 0.75 * 197])
    assert f_0 == pytest.approx(0.25 * (98.5 + 197))


def test_full_forager_bucket_is_a_geometric_sum(monkeypatch):
    # Every day warm, f_0 = 1000 for 200 days: 1000 (1 + S_f + ... + S_f^199)
    # = 1000 (1 - S_f^200) / (1 - S_f),
    # with S_f = 1 - 1/7.4 (Rueppell 2009 mean flight span).
    monkeypatch.setattr(config, "T_min", -100)
    monkeypatch.setattr(adults, "R", lambda n: 0.0)
    f: list[float] = []
    for n in range(200):
        f = adults.f_n(f, 1000.0, n)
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
    D = brood.D(np.array([171, 354]))
    assert D[0] == pytest.approx(14.85, abs=0.05)
    assert D[1] == pytest.approx(9.46, abs=0.05)


def test_fourier_coefficients_match_their_sums():
    # a_m = (2/365) sum T~_n cos(2 pi m n / 365), b_m = (2/365) sum T~_n sin(2 pi m n / 365);
    # a_0 / 2 is the mean.
    T_tilde = np.array(weather.T_tilde)
    w = 2 * np.pi * np.arange(365) / 365
    assert weather.a[0] / 2 == pytest.approx(T_tilde.mean())
    assert weather.a[1] == pytest.approx(2 / 365 * (T_tilde * np.cos(w)).sum())
    assert weather.b[1] == pytest.approx(2 / 365 * (T_tilde * np.sin(w)).sum())
    assert weather.b[0] == pytest.approx(0)


def test_temperature_repeats_yearly_and_matches_davis():
    assert weather.T(400) == pytest.approx(weather.T(35))
    # NOAA normals, Davis 2 WSW Exp Farm: 8.2 C on Jan 15 (day 14), 24.2 C on Jul 16 (day 196).
    assert weather.T(14) == pytest.approx(8.2, abs=2)
    assert weather.T(196) == pytest.approx(24.2, abs=2)


def test_foragers_get_hive_survival_on_cold_days():
    # Davis normals: 8.2 C on Jan 15 (day 14), 24.2 C and no rain on Jul 16 (day 196).
    assert adults.S_f_n(14) == config.S_w
    assert adults.S_f_n(196) == config.S_f


def test_rain_probability_matches_noaa_and_repeats_yearly():
    # NOAA normals, Davis 2 WSW Exp Farm, >= 0.10 in: 21.8% on Jan 1 (day 0), 23.4% on
    # Feb 15 (day 45), -9999 (missing) on Jul 16 (day 196), read as 0.
    assert weather.R(0) == pytest.approx(0.218)
    assert weather.R(45) == pytest.approx(0.234)
    assert weather.R(196) == 0
    assert weather.R(365) == weather.R(0)
    assert all(0 <= x <= 1 for x in weather.R_n) and len(weather.R_n) == 365


def test_rain_mixes_forager_and_hive_survival_on_warm_days():
    # Feb 15 (day 45): T_n = 10.6 C >= T_min and R_n = 0.234, so
    # S_f,n = (1 - 0.234) S_f + 0.234 S_w.
    assert weather.T(45) >= config.T_min
    assert adults.S_f_n(45) == pytest.approx((1 - 0.234) * config.S_f + 0.234 * config.S_w)


def test_area_is_the_visit_budget_on_dry_warm_days_and_zero_on_cold_days():
    # Day 196 (mid-July): T_n >= 10 and R_n = 0, so A_n = 0.995 * 2400 * 4000 / (2e6 * 2).
    assert weather.R(196) == 0 and weather.T(196) >= config.T_min
    assert hives.A(196, 4000) == pytest.approx(0.995 * 2400 * 4000 / 4e6)
    # Day 0 (Jan 1): T_n < 10, so no flying.
    assert weather.T(0) < config.T_min
    assert hives.A(0, 4000) == 0
    # Day 45 (Feb 15): warm, R_n = 0.234, so the area shrinks by 1 - R_n.
    assert hives.A(45, 4000) == pytest.approx((1 - 0.234) * hives.A(196, 4000))


def test_hives_divide_the_field_by_the_mean_bloom_area():
    N_f = [4000.0] * 400
    days = range(40, 69)
    A_bar = sum(hives.A(n, 4000) for n in days) / len(days)
    assert hives.A_bar(N_f, 40, 68) == pytest.approx(A_bar)
    assert hives.N_h(N_f, 40, 68) == int(np.ceil(20 / A_bar))
    # 4200 foragers need 10.3 hives' worth of area, so 11 hives, not 10.
    assert 20 / hives.A_bar([4200.0] * 400, 40, 68) == pytest.approx(10.27, abs=0.01)
    assert hives.N_h([4200.0] * 400, 40, 68) == 11


def test_changing_config_changes_the_model_without_reloading(monkeypatch):
    # Sensitivity runs set config values and call the model again.
    monkeypatch.setattr(config, "S_w", 0.9)
    assert adults.S_f_n(14) == 0.9
    monkeypatch.setattr(config, "H", 0)
    assert weather.T(0) == weather.T(196)
    monkeypatch.setattr(config, "A_0", 40.0)
    assert hives.N_h([4200.0] * 400, 40, 68) == 21


def test_total_mode_splits_adults_by_r_bar_and_starts_brood_from_E(monkeypatch):
    # 12,500 adults: 30.3% foragers, the rest workers, no drones.
    N_w, N_f = adults.N_w_N_f(1)
    assert N_w[0] == pytest.approx((1 - config.r_bar) * 12_500)
    assert N_f[0] == pytest.approx(config.r_bar * 12_500)
    assert drones.N_d(1)[0] == 0
    # Laying 1000 a day forever gives the steady state 1000 (1 + S_e + S_e^2) eggs on day 0.
    monkeypatch.setattr(brood, "E", lambda n: 1000.0)
    assert brood.N_e(1)[0] == pytest.approx(1000 * (1 + 0.97 + 0.97**2))
    monkeypatch.setattr(config, "N_a_0", 20_000.0)
    assert adults.N_w_N_f(1)[1][0] == pytest.approx(config.r_bar * 20_000)


def test_K_stops_at_the_last_age_class_with_at_least_one_bee():
    for N, S in ((8_712.0, config.S_w), (3_788.0, config.S_f)):
        K = start.K(N, S)
        assert N * (1 - S) * S ** (K - 1) >= 1 > N * (1 - S) * S**K
        assert start.x_k_0(N, S, K).sum() == pytest.approx(N)
        assert start.x_k_0(N, S, K)[1] / start.x_k_0(N, S, K)[0] == pytest.approx(S)


def test_manual_mode_sets_every_bucket_on_day_0_and_ages_it_after(monkeypatch):
    values = {"N_e_0": 300.0, "N_l_0": 500.0, "N_p_0": 1200.0}
    values |= {"N_w_0": 8000.0, "N_f_0": 3000.0, "N_d_0": 540.0}
    monkeypatch.setattr(config, "manual", True)
    for name, value in values.items():
        monkeypatch.setattr(config, name, value)
    N_w, N_f = adults.N_w_N_f(2)
    assert (brood.N_e(2)[0], brood.N_l(2)[0], brood.N_p(2)[0]) == pytest.approx((300, 500, 1200))
    assert (N_w[0], N_f[0], drones.N_d(2)[0]) == pytest.approx((8000, 3000, 540))
    # Day 1: new eggs E_1, plus day-0 eggs of ages 0 and 1 that survive one more day.
    e_k_0 = start.x_k_0(300, 0.97, 3)
    assert brood.N_e(2)[1] == pytest.approx(E(1) + 0.97 * (e_k_0[0] + e_k_0[1]))
    # Day 1: the oldest pupae emerge as w_0,1 = S_p p_11,0.
    p_k_0 = start.x_k_0(1200, 0.999, 12)
    assert brood.w_0(2)[1] == pytest.approx(0.999 * p_k_0[11])
    # Drones: S_d = 1, so all 540 are still there on day 1, minus the 10 of age 53;
    # Z_1 = 0, so no new drone eggs.
    assert drones.N_d(2)[1] == pytest.approx(540 - 540 / 54)


def test_drone_eggs_on_day_n_use_Z_n_and_E_n():
    # d_0 starts on day -(t_d - 1); day 150 is entry t_d - 1 + 150.
    Z_n = drones.Z(200)[150]
    assert Z_n > 0
    assert drones.d_0(200)[config.t_d - 1 + 150] == pytest.approx(Z_n / (1 - Z_n) * E(150))
