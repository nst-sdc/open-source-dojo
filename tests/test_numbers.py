from dojo.numbers import gcd, is_prime


def test_gcd_basic():
    assert gcd(12, 18) == 6


def test_is_prime_small():
    assert is_prime(7)
    assert not is_prime(8)
