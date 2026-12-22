"""Diebold-Mariano test for equal forecast accuracy (G3 2.5).

d = loss(model A) - loss(model B); negative mean d means A is better.
dm_hac: Newey-West (Bartlett) variance with `lag` autocovariances plus the Harvey, Leybourne and Newbold
(1997) small-sample factor for horizon h; p from Student t with n - 1 df.
dm_nonoverlap: one point every h steps, ordinary t-test.
"""
import numpy as np
from scipy import stats


def dm_hac(d, h, lag=None):
    d = np.asarray(d, dtype=float)
    d = d[np.isfinite(d)]
    n = len(d)
    lag = h if lag is None else lag
    if n <= max(lag, 2) + 1:
        return np.nan, np.nan, n
    e = d - d.mean()
    var = e @ e / n
    for k in range(1, lag + 1):
        var += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    if var <= 0:
        return np.nan, np.nan, n
    stat = d.mean() / np.sqrt(var / n)
    stat *= np.sqrt(max(n + 1 - 2 * h + h * (h - 1) / n, 0) / n)
    return stat, 2 * stats.t.sf(abs(stat), n - 1), n


def dm_nonoverlap(d, h):
    d = np.asarray(d, dtype=float)[::h]
    d = d[np.isfinite(d)]
    n = len(d)
    if n < 3 or d.std(ddof=1) == 0:
        return np.nan, np.nan, n
    stat = d.mean() / (d.std(ddof=1) / np.sqrt(n))
    return stat, 2 * stats.t.sf(abs(stat), n - 1), n
