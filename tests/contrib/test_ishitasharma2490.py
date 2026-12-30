import pytest

from dojo.contrib.ishitasharma2490 import to_binary


def test_to_binary_basic():
    assert to_binary(5) == "101"
    assert to_binary(10) == "1010"
    assert to_binary(15) == "1111"


def test_to_binary_zero():
    assert to_binary(0) == "0"


def test_to_binary_single_digit():
    assert to_binary(1) == "1"


def test_to_binary_large_number():
    assert to_binary(100) == "1100100"


def test_to_binary_negative_number():
    with pytest.raises(ValueError):
        to_binary(-5)
