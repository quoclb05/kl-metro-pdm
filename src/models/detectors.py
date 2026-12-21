"""Unsupervised detectors and threshold selection for stage 2 (G2 2.3, G3 2.2)."""
import numpy as np
from scipy.stats import skew
from sklearn.ensemble import IsolationForest


class ECOD:
    """ECOD (Li et al., 2023, IEEE TKDE) with ECDFs fitted on training data only.
    pyod's ECOD refits on train + scored data, so test data would shape its own scores."""

    def fit(self, X):
        X = np.asarray(X, dtype=float)
        self.sorted_ = np.sort(X, axis=0)
        self.skew_ = skew(X, axis=0)
        return self

    def score(self, X):
        X = np.asarray(X, dtype=float)
        n = len(self.sorted_)
        cols = list(zip(self.sorted_.T, X.T))
        le = np.column_stack([np.searchsorted(c, x, side="right") for c, x in cols])
        ge = n - np.column_stack([np.searchsorted(c, x, side="left") for c, x in cols])
        tl, tr = -np.log((le + 1) / (n + 1)), -np.log((ge + 1) / (n + 1))
        ta = np.where(self.skew_ < 0, tl, tr)
        return np.maximum.reduce([tl.sum(1), tr.sum(1), ta.sum(1)])


class IForest:
    def __init__(self, seed=0):
        self.m = IsolationForest(n_estimators=200, random_state=seed)

    def fit(self, X):
        self.m.fit(X)
        return self

    def score(self, X):
        return -self.m.score_samples(X)


def calibrator(train_scores):
    """Rescale so 0 = train median and 1 = train 99th percentile; makes folds comparable."""
    med, q99 = np.percentile(train_scores, [50, 99])
    return lambda s: (np.asarray(s) - med) / (q99 - med)


def pick_threshold(grid, fa_rate, budget):
    """Smallest threshold whose FA rate is within budget; last grid value if none."""
    for t in grid:
        if fa_rate(t) <= budget:
            return t
    return grid[-1]
