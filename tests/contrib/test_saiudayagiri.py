import pytest

from dojo.contrib.saiudayagiri import to_roman


def test_single_numerals():
    assert to_roman(1) == "I"
    assert to_roman(5) == "V"
    assert to_roman(1000) == "M"


def test_subtractive_pairs():
    assert to_roman(4) == "IV"
    assert to_roman(9) == "IX"
    assert to_roman(40) == "XL"
    assert to_roman(900) == "CM"


def test_a_full_year():
    assert to_roman(1994) == "MCMXCIV"
    assert to_roman(2026) == "MMXXVI"


def test_the_largest_number():
    assert to_roman(3999) == "MMMCMXCIX"


def test_zero_and_negatives_are_rejected():
    with pytest.raises(ValueError):
        to_roman(0)
    with pytest.raises(ValueError):
        to_roman(-3)


def test_numbers_over_3999_are_rejected():
    with pytest.raises(ValueError):
        to_roman(4000)
