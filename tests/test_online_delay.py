"""G2 2.1: at decision time t an online model may only use labels of target times <= t - d."""
import numpy as np
import pandas as pd
import pytest

from src.models.online import prequential_delayed, release_step

DEC = pd.date_range("2020-07-01", periods=600, freq="1min")
TGT = DEC + pd.Timedelta("1h")


class Scaler:
    def transform_one(self, x):
        return x

    def learn_one(self, x):
        pass


class Recorder:
    def __init__(self):
        self.step, self.learned = 0, []

    def predict_one(self, x):
        self.step += 1
        return 0

    def learn_one(self, x, y):
        self.learned.append((self.step, x[0]))


@pytest.mark.parametrize("delay", ["0min", "1h", "3h"])
def test_labels_only_after_delay(delay):
    d = pd.Timedelta(delay)
    X = np.arange(len(DEC), dtype=float).reshape(-1, 1)
    rec = Recorder()
    prequential_delayed(Scaler(), rec, X, np.zeros(len(DEC)), release_step(TGT, DEC, d))
    assert rec.learned
    for step, i in rec.learned:
        now = DEC[step]                       # decision time of the next prediction
        assert TGT[int(i)] + d <= now


def test_release_step_boundary():
    r = release_step(TGT, DEC, pd.Timedelta("1h"))
    assert DEC[r[0]] == TGT[0] + pd.Timedelta("1h")
