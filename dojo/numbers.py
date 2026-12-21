"""Small number helpers. Quest 4 asks you to add tests for these."""


def is_even(n: int) -> bool:
    """Return True when n is even."""
    return n % 2 == 0


def gcd(a: int, b: int) -> int:
    """Greatest common divisor of a and b, always non-negative."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def lcm(a: int, b: int) -> int:
    """Least common multiple of a and b; 0 when either is 0."""
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd(a, b)


def digit_sum(n: int) -> int:
    """Sum of the decimal digits of n, ignoring its sign."""
    return sum(int(d) for d in str(abs(n)))


def is_prime(n: int) -> bool:
    """Return True when n is a prime number."""
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True
