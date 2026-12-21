from dojo.text import slugify, truncate


def test_slugify_basic():
    assert slugify("Hello, World!") == "hello-world"


def test_truncate_short_text_is_unchanged():
    assert truncate("hi", 10) == "hi"
