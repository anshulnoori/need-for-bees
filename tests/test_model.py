import numpy as np
import pytest

from beemodel import adults, brood, config, drones, fitting, hives, weather
from beemodel.brood import E, N_e, N_l, N_p

e_0 = adults.colony(150)[2]


def step_buckets(days):
    # Age every class one day at a time, no convolution.
    buckets = [(config.S_e, config.t_e), (config.S_l, config.t_l), (config.S_p, config.t_p)]
    ages = [[0.0] * t for _, t in buckets]
    totals = []
    for n in range(days):
        new = e_0[n]
        for b, (S, _) in enumerate(buckets):
            old = ages[b]
            ages[b] = [new] + [S * x for x in old[:-1]]
            new = S * old[-1]
        totals.append((*(sum(a) for a in ages), new))
    return totals


def test_convolutions_match_day_by_day_steps():
    steps = step_buckets(120)
    for x, got in enumerate((N_e(e_0[:120]), N_l(e_0[:120]), N_p(e_0[:120]), brood.w_0(e_0[:120]))):
        assert got == pytest.approx([t[x] for t in steps])


def test_colony_loop_feeds_workers_from_the_pupae_convolution():
    # The day-by-day loop takes w_0,n = e_0,n-20 S_e^3 S_l^5 S_p^12; the bucket convolutions
    # must give the same new workers, so N_w on day n + 1 includes exactly w_0,n+1.
    N_w = adults.colony(150)[0]
    w_0 = brood.w_0(e_0)
    assert N_w[0] == pytest.approx(8000)
    assert w_0[149] > 0 and w_0[149] == pytest.approx(e_0[129] * 0.97**3 * 0.99**5 * 0.999**12)


def test_first_workers_emerge_on_day_20():
    # 3 + 5 + 12 = 20 days: E_n S_e^3 S_l^5 S_p^12 eggs laid on day n become workers on day n + 20.
    assert E(-1, 5000) == 0
    w_0 = brood.w_0(e_0)
    assert w_0[19] == 0
    assert w_0[120] == pytest.approx(e_0[100] * 0.97**3 * 0.99**5 * 0.999**12)


def test_forager_factor_of_beepop_scales_egg_laying():
    # BEEPOP Eq. 2: N_t = 0.672 log10(0.001 n + 1). No foragers lay no eggs; 1,000 foragers
    # give 0.672 log10(2) = 0.2023 of the rate set by temperature and day length; about
    # 29,700 foragers or more give the full rate.
    assert E(196, 0) == 0
    full = E(196, 1e6)
    assert E(196, 1000) == pytest.approx(0.672 * np.log10(2) * full)
    assert E(196, 29_700) == pytest.approx(full, rel=1e-3)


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
    monkeypatch.setattr(config, "epsilon_n", {})
    monkeypatch.setattr(adults, "R", lambda n: 0.0)
    f: list[float] = []
    for n in range(200):
        f = adults.f_n(f, 1000.0, n)
    S_f = 1 - 1 / 7.4
    assert sum(f) == pytest.approx(1000 * (1 - S_f**200) / (1 - S_f))


def test_drone_eggs_add_drones_without_changing_worker_eggs(monkeypatch):
    # d_0 = 0.25 * 1500 drone eggs a day, S_d = 0.985, t_d = 54:
    # N_d = 375 (1 + S_d + ... + S_d^53) = 375 (1 - 0.985^54) / 0.015 ≈ 13,947,
    # and the worker egg bucket is unchanged.
    N_e_before = N_e(adults.colony(101)[2])
    monkeypatch.setattr(drones, "d_0", lambda days: np.full(days, 0.25 * 1500))
    assert drones.N_d(100)[99] == pytest.approx(375 * (1 - 0.985**54) / 0.015)
    assert N_e(adults.colony(101)[2]) == pytest.approx(N_e_before)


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


def test_sudden_loss_cuts_adults_by_30_percent_on_day_90():
    # Day 89 to day 90: workers and foragers alive on day 89 keep 0.7 of what they would have.
    w, f_0 = adults.w_n([100.0], 0.0, 90, 0.3)
    w_normal, f_0_normal = adults.w_n([100.0], 0.0, 91, 0.3)
    assert sum(w) + f_0 == pytest.approx(0.7 * 100 * config.S_w)
    assert sum(w_normal) + f_0_normal == pytest.approx(100 * config.S_w)
    assert sum(adults.f_n([100.0], 0.0, 90)) == pytest.approx(0.7 * 100 * adults.S_f_n(90))


def test_colony_starts_with_8000_workers_spread_over_ages_0_to_20():
    N_w, N_f = adults.N_w_N_f(2)
    assert N_w[0] == pytest.approx(8000) and N_f[0] == 0


def test_sudden_loss_can_be_set_on_any_day_and_cuts_later_egg_laying(monkeypatch):
    # epsilon_100 = 0.5: half of every adult age class is lost on day 100. Eggs up to day 100
    # are unchanged; from day 101 the queen lays fewer, because fewer foragers are left.
    before = adults.colony(150)[2]
    monkeypatch.setitem(config.epsilon_n, 100, 0.5)
    w, f_0 = adults.w_n([100.0], 0.0, 100, 0.3)
    assert sum(w) + f_0 == pytest.approx(0.5 * 100 * config.S_w)
    after = adults.colony(150)[2]
    assert after[:101] == pytest.approx(before[:101])
    assert all(after[101:120] < before[101:120])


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
    assert hives.N_h(N_f, 40, 68) == pytest.approx(20 / A_bar)
    assert hives.N_h([4200.0] * 400, 40, 68) == pytest.approx(10.27, abs=0.01)


def test_changing_config_changes_the_model_without_reloading(monkeypatch):
    # Sensitivity runs set config values and call the model again.
    monkeypatch.setattr(config, "S_w", 0.9)
    assert adults.S_f_n(14) == 0.9
    monkeypatch.setattr(config, "H", 0)
    assert weather.T(0) == weather.T(196)
    monkeypatch.setattr(config, "A_0", 40.0)
    assert hives.N_h([4200.0] * 400, 40, 68) == pytest.approx(20.54, abs=0.01)


def test_oat_changes_are_undone():
    from beemodel import sensitivity

    before = (brood.E, config.S_e, config.S_w, config.T_min, dict(config.epsilon_n), config.r_bar)
    for _, change in sensitivity.params:
        with sensitivity.changed(change(1.1)):
            pass
    after = (brood.E, config.S_e, config.S_w, config.T_min, dict(config.epsilon_n), config.r_bar)
    assert after == before
