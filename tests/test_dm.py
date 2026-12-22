import numpy as np

from src.eval.dm import dm_hac, dm_nonoverlap

RNG = np.random.default_rng(0)


def ma(n, h):
    """MA(h-1) noise, like overlapping h-step forecast errors."""
    return np.convolve(RNG.normal(size=n + h), np.ones(h) / h, mode="valid")[:n]


def test_equal_accuracy_not_rejected():
    d = ma(5000, 60)
    assert dm_hac(d, 60)[1] > 0.05
    assert dm_nonoverlap(d, 60)[1] > 0.05


def test_clear_difference_rejected():
    d = ma(5000, 10) - 0.5
    stat, p, _ = dm_hac(d, 10)
    assert stat < 0 and p < 0.01


def test_hac_wider_than_naive_for_autocorrelated_d():
    d = ma(5000, 60) + 0.02
    naive = d.mean() / (d.std() / np.sqrt(len(d)))
    assert abs(dm_hac(d, 60)[0]) < abs(naive)
