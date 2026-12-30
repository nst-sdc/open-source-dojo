from dojo.text import initials, word_count


def test_word_count_basic():
    assert word_count("open source dojo") == 3


def test_word_count_empty_and_whitespace():
    assert word_count("") == 0
    assert word_count("   \t\n  ") == 0


def test_word_count_multiple_spaces():
    assert word_count("  hello   world\tfrom\npython  ") == 4


def test_word_count_keeps_punctuation_with_word():
    assert word_count("hello, world! foo-bar") == 3


def test_initials_basic():
    assert initials("ada lovelace") == "AL"


def test_initials_single_name_and_empty():
    assert initials("vamsi") == "V"
    assert initials("") == ""
    assert initials("   ") == ""


def test_initials_mixed_case_and_extra_spaces():
    assert initials("  grace   brewster  Hopper ") == "GBH"
