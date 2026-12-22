import numpy as np
import pandas as pd

from src.data.cycle_features import cycle_features
from src.models.detectors import AE, ECOD, LOF, PCA, calibrator, pick_threshold

RNG = np.random.default_rng(0)
TRAIN = RNG.normal(size=(2000, 3))


def test_ecod_outlier_scores_higher():
    d = ECOD().fit(TRAIN)
    s = d.score(np.array([[0, 0, 0], [5, 0, 0], [0, -5, 0]]))
    assert s[1] > s[0] and s[2] > s[0]


def test_ecod_score_independent_of_other_rows():
    d = ECOD().fit(TRAIN)
    x = np.array([[1.0, -0.5, 2.0]])
    batch = np.vstack([x, RNG.normal(loc=10, size=(500, 3))])
    assert d.score(x)[0] == d.score(batch)[0]


def test_ae_outlier_scores_higher():
    d = AE(seed=0).fit(TRAIN)
    s = d.score(np.array([[0, 0, 0], [6, -6, 6]]))
    assert s[1] > s[0]


def test_pca_off_plane_scores_higher():
    x = RNG.normal(size=(2000, 1))
    train = np.hstack([x, 2 * x, -x]) + RNG.normal(scale=0.05, size=(2000, 3))
    d = PCA().fit(train)
    s = d.score(np.array([[1, 2, -1], [1, -2, 1]]))
    assert s[1] > s[0]


def test_lof_outlier_scores_higher():
    d = LOF(seed=0).fit(TRAIN)
    s = d.score(np.array([[0, 0, 0], [6, -6, 6]]))
    assert s[1] > s[0]


def test_calibrator():
    c = calibrator(np.arange(101.0))
    assert c(50) == 0 and c(99) == 1


def test_pick_threshold():
    rates = {1: 5.0, 2: 1.5, 3: 0.8, 4: 0.0}
    assert pick_threshold([1, 2, 3, 4], rates.get, 1.0) == 3
    assert pick_threshold([1, 2], rates.get, 1.0) == 2


def _toy():
    idx = pd.date_range("2020-01-01", periods=10, freq="1min")
    comp = [0, 1, 1, 1, 0, np.nan, np.nan, 1, 1, 0]
    m = pd.DataFrame({"duty30": 0.5, "duty60": 0.5, "cycles_h": 1.0, "comp_on": comp,
                      "Oil_temperature": 60.0}, index=idx)
    t = pd.Timestamp("2020-01-01")
    seg = pd.DataFrame({"start": [t], "end": [t + pd.Timedelta("1min")], "on": [0],
                        "min": [2.0], "drop_bar_min": [-0.3]})
    return m, seg


def test_load_run_and_gap_reset():
    f = cycle_features(*_toy())
    assert f.load_run_min.tolist()[:5] == [0, 1, 2, 3, 0]
    assert f.load_run_min.iloc[7:9].tolist() == [1, 2]
    assert f.idle_drop.iloc[1:5].tolist() == [-0.3] * 4
    assert f.idle_drop.iloc[5:].isna().all()
