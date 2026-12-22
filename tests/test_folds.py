import pandas as pd

from src.data.folds import load_folds

MAX_HORIZON, MAX_WINDOW = pd.Timedelta("6h"), pd.Timedelta("120min")


def test_embargo_covers_horizon_plus_window():
    f = load_folds()
    assert ((f.test_start - f.train_end) >= MAX_HORIZON + MAX_WINDOW).all()


def test_fold_order():
    f = load_folds()
    assert (f.train_start < f.val_start).all() and (f.val_start < f.train_end).all()
    assert (f.train_end < f.test_start).all() and (f.test_start < f.test_end).all()
