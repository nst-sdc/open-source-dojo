"""Text utilities contributed by Payal Phougat."""


def is_anagram(a: str, b: str) -> bool:
    """Return True if two strings are anagrams, ignoring case and spaces."""

    def normalize(text: str) -> list[str]:
        return sorted(text.replace(" ", "").lower())

    return normalize(a) == normalize(b)
