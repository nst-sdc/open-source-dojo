import pytest

from dojo.numbers import lcm
from dojo.text import truncate


def test_lcm_of_two_numbers():
    assert lcm(4, 6) == 12


def test_lcm_is_zero_when_either_is_zero():
    assert lcm(0, 5) == 0
    assert lcm(5, 0) == 0


def test_lcm_ignores_the_sign():
    assert lcm(-4, 6) == 12


def test_truncate_cuts_and_adds_the_suffix():
    assert truncate("open source dojo", 10) == "open so..."


def test_truncate_result_is_never_longer_than_the_limit():
    assert len(truncate("open source dojo", 10)) == 10


def test_truncate_rejects_a_limit_shorter_than_the_suffix():
    with pytest.raises(ValueError):
        truncate("open source dojo", 2)
