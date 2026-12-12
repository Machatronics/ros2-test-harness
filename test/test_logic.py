"""Unit tests for scale_command."""
import pytest

from signal_demo.logic import scale_command


@pytest.mark.parametrize('value, expected_sign', [
    (0.0, 0),     # center
    (0.03, 0),    # inside deadzone
    (1.0, 1),     # positive edge
    (-1.0, -1),   # negative edge
])
def test_sign_and_deadzone(value, expected_sign):
    out = scale_command(value)
    assert (out > 0) - (out < 0) == expected_sign


def test_deadzone_boundary():
    assert scale_command(0.05) == pytest.approx(0.075)


def test_saturation():
    assert scale_command(5.0) == 1.0
    assert scale_command(-5.0) == -1.0
