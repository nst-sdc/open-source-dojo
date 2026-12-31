"""Planted bug for @gauravrajput99 (Quest 6).

Bug report: `count_all_vowels("AEIOU")` returns 0, but those are five vowels.
Read the docstring: it says what the function *should* do.
"""


def count_all_vowels(text: str) -> int:
    """Count the vowels a, e, i, o, u in text, in any case."""
    return sum(1 for ch in text if ch.lower() in "aeiou")
