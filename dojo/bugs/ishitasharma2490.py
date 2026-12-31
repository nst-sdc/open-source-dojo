"""Planted bug for @ishitasharma2490 (Quest 6).

Bug report: `fizzbuzz(15)` returns "Fizz", but 15 should give "FizzBuzz".
Read the docstring: it says what the function *should* do.
"""


def fizzbuzz(n: int) -> str:
    """Return "Fizz" for multiples of 3, "Buzz" for 5, "FizzBuzz" for both, else the number."""
    if n % 3 == 0:
        return "Fizz"
    if n % 5 == 0:
        return "Buzz"
    if n % 15 == 0:
        return "FizzBuzz"
    return str(n)
