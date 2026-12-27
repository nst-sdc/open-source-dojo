import pytest

from dojo.bugs.saiudayagiri import count_vowels

# Delete the next line once you've fixed the bug. It marks these tests as
# expected to fail, so they don't turn CI red while the bug is still here.
pytestmark = pytest.mark.xfail(reason="Quest 6: this bug is yours to fix")


def test_uppercase_vowels():
    assert count_vowels("AEIOU") == 5


def test_mixed_text():
    assert count_vowels("Open Source") == 5
