import numpy as np
import pandas as pd

from src.data.load import ANALOG, find_frozen
from src.eval.events import merge_intervals

IDX = pd.date_range("2020-01-01", periods=720, freq="10s")


def _df():
    rng = np.random.default_rng(0)
    return pd.DataFrame(rng.normal(size=(len(IDX), len(ANALOG))), index=IDX, columns=ANALOG)


def test_frozen_span_found():
    df = _df()
    df.iloc[100:400] = df.iloc[100].to_numpy()
    assert find_frozen(df) == [(IDX[100], IDX[399])]


def test_short_freeze_ignored():
    df = _df()
    df.iloc[100:250] = df.iloc[100].to_numpy()
    assert find_frozen(df) == []


def test_one_signal_moving_is_not_frozen():
    df = _df()
    df.iloc[100:400] = df.iloc[100].to_numpy()
    df.iloc[100:400, 0] = np.arange(300)
    assert find_frozen(df) == []


def test_merge_overlapping():
    t = pd.Timestamp
    a = [(t("2020-01-01 00:00"), t("2020-01-01 02:00"))]
    b = [(t("2020-01-01 01:00"), t("2020-01-01 03:00")), (t("2020-01-02"), t("2020-01-02 01:00"))]
    assert merge_intervals(a, b) == [(t("2020-01-01 00:00"), t("2020-01-01 03:00")),
                                     (t("2020-01-02"), t("2020-01-02 01:00"))]
