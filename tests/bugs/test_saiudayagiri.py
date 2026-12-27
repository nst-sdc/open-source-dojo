from dojo.bugs.saiudayagiri import count_vowels


def test_uppercase_vowels():
    assert count_vowels("AEIOU") == 5


def test_mixed_text():
    assert count_vowels("Open Source") == 5
