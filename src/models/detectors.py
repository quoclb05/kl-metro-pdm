"""Unsupervised detectors and threshold selection for stage 2 (G2 2.3, G3 2.2)."""
import numpy as np
from scipy.stats import skew
from sklearn.decomposition import PCA as _PCA
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler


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
    def __init__(self, seed=0, n_estimators=200, max_samples="auto"):
        self.m = IsolationForest(n_estimators=n_estimators, max_samples=max_samples, random_state=seed)

    def fit(self, X):
        self.m.fit(X)
        return self

    def score(self, X):
        return -self.m.score_samples(X)


class AE:
    """Dense autoencoder (MLP trained X -> X on standardised data); score = mean squared reconstruction error."""

    def __init__(self, seed=0, hidden=(16, 4, 16), max_rows=50000):
        self.seed, self.hidden, self.max_rows = seed, hidden, max_rows

    def fit(self, X):
        X = np.asarray(X, dtype=float)
        if len(X) > self.max_rows:
            X = X[np.random.default_rng(self.seed).choice(len(X), self.max_rows, replace=False)]
        self.sc = StandardScaler().fit(X)
        z = self.sc.transform(X)
        self.m = MLPRegressor(hidden_layer_sizes=self.hidden, max_iter=300, early_stopping=True, random_state=self.seed).fit(z, z)
        return self

    def score(self, X):
        z = self.sc.transform(np.asarray(X, dtype=float))
        return ((self.m.predict(z) - z) ** 2).mean(axis=1)


class PCA:
    """Linear reconstruction: keep components explaining `var` of the standardised data; score = squared error."""

    def __init__(self, var=0.95):
        self.var = var

    def fit(self, X):
        self.sc = StandardScaler().fit(X)
        self.m = _PCA(n_components=self.var, svd_solver="full").fit(self.sc.transform(X))
        return self

    def score(self, X):
        z = self.sc.transform(np.asarray(X, dtype=float))
        return ((self.m.inverse_transform(self.m.transform(z)) - z) ** 2).sum(axis=1)


class LOF:
    """Local Outlier Factor in novelty mode on standardised data, fitted on a random subsample."""

    def __init__(self, seed=0, k=20, max_rows=20000):
        self.seed, self.k, self.max_rows = seed, k, max_rows

    def fit(self, X):
        X = np.asarray(X, dtype=float)
        if len(X) > self.max_rows:
            X = X[np.random.default_rng(self.seed).choice(len(X), self.max_rows, replace=False)]
        self.sc = StandardScaler().fit(X)
        self.m = LocalOutlierFactor(n_neighbors=self.k, novelty=True).fit(self.sc.transform(X))
        return self

    def score(self, X):
        return -self.m.score_samples(self.sc.transform(np.asarray(X, dtype=float)))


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
