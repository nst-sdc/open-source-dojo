import pytest

from dojo.bugs.ishitasharma2490 import fizzbuzz

# Delete the next line once you've fixed the bug. It marks these tests as
# expected to fail, so they don't turn CI red while the bug is still here.
pytestmark = pytest.mark.xfail(reason="Quest 6: this bug is yours to fix")


def test_both():
    assert fizzbuzz(15) == "FizzBuzz"


def test_three_and_five():
    assert fizzbuzz(9) == "Fizz"
    assert fizzbuzz(10) == "Buzz"


def test_plain_number():
    assert fizzbuzz(7) == "7"
