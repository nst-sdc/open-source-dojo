from dojo.numbers import digit_sum, gcd, is_even, is_prime
from dojo.text import initials, slugify, word_count


def test_is_even_with_positive_and_negative_numbers():
    assert is_even(8) is True
    assert is_even(7) is False
    assert is_even(-4) is True


def test_gcd_of_coprime_numbers():
    assert gcd(8, 15) == 1


def test_gcd_with_negative_numbers():
    assert gcd(-18, 12) == 6


def test_digit_sum_of_large_number():
    assert digit_sum(123456) == 21


def test_digit_sum_ignores_negative_sign():
    assert digit_sum(-456) == 15


def test_is_prime_with_small_numbers():
    assert is_prime(2) is True
    assert is_prime(1) is False
    assert is_prime(9) is False


def test_slugify_removes_special_characters():
    assert slugify("Hello, World!") == "hello-world"


def test_slugify_handles_multiple_spaces():
    assert slugify("Open   Source   Dojo") == "open-source-dojo"


def test_word_count_handles_extra_whitespace():
    assert word_count("  Hello   Open Source  ") == 3


def test_word_count_empty_string():
    assert word_count("") == 0


def test_initials_of_full_name():
    assert initials("Payal Phougat") == "PP"


def test_initials_handles_extra_spaces():
    assert initials("  Payal   Phougat  ") == "PP"
