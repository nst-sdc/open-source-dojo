"""Quest 6 bug templates: a small function with one realistic bug, plus tests.

The planted test file starts with an xfail marker, so CI stays green while the
bug is there. The contributor fixes the code, deletes the marker line, and the
tests must then pass for real; the quest bot refuses a PR that keeps the marker.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Bug:
    key: str
    issue: str  # what the user sees going wrong, written like a real bug report
    code: str
    tests: str


BUGS: list[Bug] = [
    Bug(
        "mean",
        "`mean([2, 4, 6])` returns 6.0, but the average of 2, 4 and 6 is 4.0.",
        '''def mean(values: list[float]) -> float:
    """Return the arithmetic mean of a non-empty list."""
    return sum(values) / (len(values) - 1)
''',
        """def test_mean_of_three():
    assert mean([2, 4, 6]) == 4.0


def test_mean_of_one():
    assert mean([5]) == 5.0
""",
    ),
    Bug(
        "is_leap_year",
        "`is_leap_year(2000)` returns False, but 2000 was a leap year.",
        '''def is_leap_year(year: int) -> bool:
    """Return True for leap years in the Gregorian calendar."""
    return year % 4 == 0 and year % 100 != 0
''',
        """def test_century_divisible_by_400_is_leap():
    assert is_leap_year(2000)


def test_plain_century_is_not_leap():
    assert not is_leap_year(1900)


def test_ordinary_leap_year():
    assert is_leap_year(2024)
""",
    ),
    Bug(
        "clamp",
        "`clamp(15, 0, 10)` returns 0. A value above the range should become 10.",
        '''def clamp(value: float, low: float, high: float) -> float:
    """Limit value to the range [low, high]."""
    return max(high, min(low, value))
''',
        """def test_above_range():
    assert clamp(15, 0, 10) == 10


def test_below_range():
    assert clamp(-3, 0, 10) == 0


def test_inside_range():
    assert clamp(4, 0, 10) == 4
""",
    ),
    Bug(
        "count_vowels",
        '`count_vowels("AEIOU")` returns 0, but those are five vowels.',
        '''def count_vowels(text: str) -> int:
    """Count the vowels a, e, i, o, u in text, in any case."""
    return sum(1 for ch in text if ch in "aeiou")
''',
        """def test_uppercase_vowels():
    assert count_vowels("AEIOU") == 5


def test_mixed_text():
    assert count_vowels("Open Source") == 5
""",
    ),
    Bug(
        "fizzbuzz",
        '`fizzbuzz(15)` returns "Fizz", but 15 should give "FizzBuzz".',
        '''def fizzbuzz(n: int) -> str:
    """Return "Fizz" for multiples of 3, "Buzz" for 5, "FizzBuzz" for both, else the number."""
    if n % 3 == 0:
        return "Fizz"
    if n % 5 == 0:
        return "Buzz"
    if n % 15 == 0:
        return "FizzBuzz"
    return str(n)
''',
        """def test_both():
    assert fizzbuzz(15) == "FizzBuzz"


def test_three_and_five():
    assert fizzbuzz(9) == "Fizz"
    assert fizzbuzz(10) == "Buzz"


def test_plain_number():
    assert fizzbuzz(7) == "7"
""",
    ),
    Bug(
        "factorial",
        "`factorial(5)` returns 24, but 5! is 120.",
        '''def factorial(n: int) -> int:
    """Return n! for n >= 0."""
    result = 1
    for i in range(1, n):
        result *= i
    return result
''',
        """def test_factorial_of_five():
    assert factorial(5) == 120


def test_factorial_of_zero():
    assert factorial(0) == 1
""",
    ),
    Bug(
        "reverse_words",
        '`reverse_words("open source rocks")` returns "skcor ecruos nepo"; ' 'it should give "rocks source open".',
        '''def reverse_words(sentence: str) -> str:
    """Return the words of sentence in reverse order."""
    return sentence[::-1]
''',
        """def test_three_words():
    assert reverse_words("open source rocks") == "rocks source open"


def test_one_word():
    assert reverse_words("hello") == "hello"
""",
    ),
    Bug(
        "median",
        "`median([3, 1, 2])` returns 1, but the middle value of 1, 2 and 3 is 2.",
        '''def median(values: list[float]) -> float:
    """Return the median of a non-empty list."""
    mid = len(values) // 2
    if len(values) % 2:
        return values[mid]
    return (values[mid - 1] + values[mid]) / 2
''',
        """def test_unsorted_odd():
    assert median([3, 1, 2]) == 2


def test_unsorted_even():
    assert median([4, 1, 3, 2]) == 2.5
""",
    ),
    Bug(
        "celsius_to_fahrenheit",
        "`celsius_to_fahrenheit(100)` returns 237.6, but water boils at 212 °F.",
        '''def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return (celsius + 32) * 9 / 5
''',
        """def test_boiling_point():
    assert celsius_to_fahrenheit(100) == 212


def test_freezing_point():
    assert celsius_to_fahrenheit(0) == 32
""",
    ),
    Bug(
        "is_palindrome",
        '`is_palindrome("Racecar")` returns False, but case should be ignored.',
        '''def is_palindrome(text: str) -> bool:
    """Return True when text reads the same backwards, ignoring case and spaces."""
    cleaned = text.replace(" ", "")
    return cleaned == cleaned[::-1]
''',
        """def test_mixed_case():
    assert is_palindrome("Racecar")


def test_with_spaces():
    assert is_palindrome("never odd or even")


def test_not_a_palindrome():
    assert not is_palindrome("open source")
""",
    ),
]


def pick(login: str) -> Bug:
    """The same login always gets the same bug, and logins spread across all bugs."""
    digest = hashlib.sha256(login.lower().encode()).digest()
    return BUGS[int.from_bytes(digest[:4], "big") % len(BUGS)]


def render(login: str, module: str) -> tuple[str, str]:
    """Return (module source, test source) for a contributor's planted bug."""
    bug = pick(login)
    code = (
        f'"""Planted bug for @{login} (Quest 6).\n\n'
        f"Bug report: {bug.issue}\n"
        'Read the docstring: it says what the function *should* do.\n"""\n\n\n' + bug.code
    )
    name = bug.code.split("(")[0].replace("def ", "").strip()
    tests = (
        "import pytest\n\n"
        f"from dojo.bugs.{module} import {name}\n\n"
        "# Delete the next line once you've fixed the bug. It marks these tests as\n"
        "# expected to fail, so they don't turn CI red while the bug is still here.\n"
        'pytestmark = pytest.mark.xfail(reason="Quest 6: this bug is yours to fix")\n\n\n'
        + bug.tests
    )
    return code, tests
