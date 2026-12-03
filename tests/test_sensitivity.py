import pytest

from beemodel.parameters import Parameters
from beemodel.sensitivity import elasticities, elasticity


def test_elasticity_of_a_power_law_is_its_exponent():
    # M = E0^2: the central difference gives exactly 2 at any step size.
    assert elasticity(lambda q: q.E0**2, "E0") == pytest.approx(2.0)


def test_elasticity_is_negative_when_the_output_falls():
    assert elasticity(lambda q: 1 / q.p, "p", step=0.01) == pytest.approx(-1.0, abs=1e-3)


def test_unused_input_has_zero_elasticity():
    assert elasticity(lambda q: q.E0, "p") == 0


def test_uses_the_given_base_parameters():
    base = Parameters(E0=2_000, p=0.2)
    assert elasticity(lambda q: q.E0 * q.p, "E0", p=base) == pytest.approx(1.0)


def test_largest_effect_comes_first():
    values = elasticities(lambda q: q.E0**3 / q.p, ["p", "E0", "alpha"])
    assert list(values) == ["E0", "p", "alpha"]
