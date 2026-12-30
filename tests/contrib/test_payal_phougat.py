"""Tests for Payal Phougat's text utilities."""

from dojo.contrib.payal_phougat import is_anagram


def test_basic_anagram():
    assert is_anagram("listen", "silent")


def test_anagram_ignores_case():
    assert is_anagram("Listen", "Silent")


def test_anagram_ignores_spaces():
    assert is_anagram("Dormitory", "Dirty room")


def test_non_anagram():
    assert not is_anagram("hello", "world")


def test_different_character_frequencies():
    assert not is_anagram("aabb", "ab")


def test_identical_strings():
    assert is_anagram("python", "python")


def test_empty_strings():
    assert is_anagram("", "")
