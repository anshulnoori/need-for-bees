import numpy as np
import pytest

from beemodel import model
from beemodel.model import E, P_e, P_l, P_p


def step_buckets(days):
    """Age every class one day at a time with S (1 - h) and S h, no convolution."""
    buckets = [(model.S_e, model.h_e), (model.S_l, model.h_l), (model.S_p, model.h_p)]
    ages = [[0.0] * 16 for _ in buckets]
    totals = []
    for i in range(days):
        new = E(i)
        for b, (S, h) in enumerate(buckets):
            old = ages[b]
            moved = sum(S * h[k] * old[k - 1] for k in range(1, 16))
            ages[b] = [new] + [S * (1 - h[k]) * old[k - 1] for k in range(1, 16)]
            new = moved
        totals.append((*(sum(a) for a in ages), new))
    return totals


def test_convolutions_match_day_by_day_steps():
    steps = step_buckets(120)
    for x, got in enumerate((P_e(120), P_l(120), P_p(120), model.w_0(120))):
        assert got == pytest.approx([t[x] for t in steps])


@pytest.mark.parametrize("x", ["e", "l", "p"])
def test_days_in_bucket_are_a_normal_time_rounded_to_the_nearest_day(x):
    # A bee entering at the start of day 0 and leaving t hours later moves on at the start of
    # the nearest day, so she spends round(t / 24) days in the bucket.
    mu, sigma = getattr(model, f"mu_{x}"), getattr(model, f"sigma_{x}")
    t = np.random.default_rng(0).normal(mu, sigma, 1_000_000)
    expected = np.bincount(np.floor(t / 24 + 0.5).astype(int), minlength=16)[:16] / len(t)
    h = getattr(model, f"h_{x}")
    stay = np.r_[1, np.cumprod(1 - h[1:])]
    leave = np.r_[0, h[1:] * stay[:-1]]
    assert leave == pytest.approx(expected, abs=2e-3)


def test_pupa_fit_matches_oddie_table_1():
    mids = np.array([268, 276, 284, 292, 300, 308])
    n = np.array([3, 84, 298, 272, 44, 4])
    assert model.mu_p == pytest.approx((n * mids).sum() / 705)
    assert model.sigma_p == pytest.approx(np.sqrt((n * (mids - model.mu_p) ** 2).sum() / 705))


def test_no_eggs_before_day_0():
    assert E(-1) == 0
    assert P_l(5)[1] < 1e-9 and model.w_0(30)[15] < 1e-3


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
    w, f_0 = model.w_i([100.0, 200.0], 1000.0, 50)
    assert w == pytest.approx([1000.0, 0.75 * 98.5, 0.75 * 197])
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
    P_e_before = P_e(101)
    monkeypatch.setattr(model, "delta", lambda i: 0.25)
    assert model.P_d(100) == pytest.approx(20_250)
    assert P_e(101) == pytest.approx(P_e_before)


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
