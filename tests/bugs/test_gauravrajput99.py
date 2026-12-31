from dojo.bugs.gauravrajput99 import count_all_vowels


def test_uppercase_vowels():
    assert count_all_vowels("AEIOU") == 5


def test_mixed_text():
    assert count_all_vowels("Gaurav rajput") == 5
