"""Small text helpers. Quest 4 asks you to add tests for these."""

import re


def slugify(text: str) -> str:
    """Turn text into a lowercase, hyphen-separated slug.

    >>> slugify("Hello, World!")
    'hello-world'
    """
    words = re.findall(r"[a-z0-9]+", text.lower())
    return "-".join(words)


def word_count(text: str) -> int:
    """Count the words in text, where a word is any run of non-space characters."""
    return len(text.split())


def truncate(text: str, limit: int, suffix: str = "...") -> str:
    """Shorten text to at most `limit` characters, ending with `suffix` when cut.

    Raises ValueError when the limit is shorter than the suffix.
    """
    if limit < len(suffix):
        raise ValueError("limit must be at least as long as the suffix")
    if len(text) <= limit:
        return text
    return text[: limit - len(suffix)] + suffix


def initials(name: str) -> str:
    """Return the uppercase initials of a name: 'ada lovelace' -> 'AL'."""
    return "".join(part[0].upper() for part in name.split())
