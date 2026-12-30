from dojo.bugs.payal_phougat import mean


def test_mean_of_three():
    assert mean([2, 4, 6]) == 4.0


def test_mean_of_one():
    assert mean([5]) == 5.0
