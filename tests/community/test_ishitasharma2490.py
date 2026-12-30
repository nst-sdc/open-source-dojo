from dojo.numbers import digit_sum, gcd, is_even, is_prime


def test_is_even():
    assert is_even(0)
    assert is_even(-4)
    assert not is_even(3)


def test_gcd_edge_cases():
    assert gcd(0, 5) == 5
    assert gcd(-12, 18) == 6
    assert gcd(0, 0) == 0


def test_digit_sum():
    assert digit_sum(123) == 6
    assert digit_sum(-123) == 6
    assert digit_sum(0) == 0


def test_is_prime_edge_cases():
    assert not is_prime(1)
    assert not is_prime(0)
    assert not is_prime(-5)
    assert is_prime(2)
