import pytest

from dojo.bugs.payal_phougat import mean

# Delete the next line once you've fixed the bug. It marks these tests as
# expected to fail, so they don't turn CI red while the bug is still here.
pytestmark = pytest.mark.xfail(reason="Quest 6: this bug is yours to fix")


def test_mean_of_three():
    assert mean([2, 4, 6]) == 4.0


def test_mean_of_one():
    assert mean([5]) == 5.0
