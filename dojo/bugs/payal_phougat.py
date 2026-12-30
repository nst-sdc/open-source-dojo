"""Planted bug for @Payal-Phougat (Quest 6).

Bug report: `mean([2, 4, 6])` returns 6.0, but the average of 2, 4 and 6 is 4.0.
Read the docstring: it says what the function *should* do.
"""


def mean(values: list[float]) -> float:
    """Return the arithmetic mean of a non-empty list."""
    return sum(values) / (len(values) - 1)
