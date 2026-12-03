import pytest

from beemodel.parameters import SURVIVAL_II, SURVIVAL_III, Parameters
from beemodel.steady_state import steady_state

# Torres et al. (2015) Table 4: E0 = 1500, caste shares of T in percent, and T.
TABLE_4 = [
    ({}, (7.3, 11.2, 26.0, 39.0, 16.5), 60_000),
    (SURVIVAL_II, (12.3, 15.3, 26.0, 35.5, 11.0), 34_000),
    (SURVIVAL_III, (5.5, 9.1, 21.8, 38.2, 25.5), 82_000),
]


@pytest.mark.parametrize(("survival", "shares", "total"), TABLE_4)
def test_reproduces_table_4(survival, shares, total):
    c = steady_state(Parameters(E0=1_500, **survival))
    assert c.T == pytest.approx(total, rel=0.02)
    got = [100 * x / c.T for x in (c.E, c.L, c.P, c.H, c.F)]
    assert got == pytest.approx(shares, abs=0.15)
