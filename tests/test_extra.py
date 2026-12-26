import pytest

from mpc.extra import holm


def test_holm_steps_down_and_never_decreases():
    adj = holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adj == {"a": pytest.approx(0.03), "c": pytest.approx(0.06), "b": pytest.approx(0.06)}


def test_holm_is_capped_at_one():
    assert holm({"a": 0.9, "b": 0.8})["a"] == 1.0
