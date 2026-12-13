"""A8: before-after table for OLP stage 2 (ARFC on the original .npy), one protocol fix at a time.

Variants (cumulative):
  A  original cell 14: label = failure ongoing at target time, label used right after each prediction
  B  A + delayed labels: a label becomes available only after a delay (--delays, default 24 h)
  C  B + early-warning label: y = 1 if a failure starts in (t, t + H]
Event metrics use the 16 intervals and the decision time t at which an alarm would be raised.
Run from repo root:  python scripts/w1_a8_stage2_fixes.py --variants A B C
Delay sensitivity:   python scripts/w1_a8_stage2_fixes.py --variants B --delays 60 180 360 --horizons 1h --out a8_delay_sensitivity.csv
"""
import argparse
import copy
import datetime
import io
import subprocess
import sys
import zipfile
from collections import deque
from pathlib import Path
import numpy as np
import pandas as pd
from river import forest, stream, preprocessing
from sklearn.metrics import precision_score, recall_score, f1_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402

ZF = zipfile.ZipFile(ROOT.parent / "MetroPT3_Results-20261213T104250Z-1-001.zip")
OUT = ROOT / "results" / "w1"
LOG = ROOT / "experiment_log.csv"

TRAIN_T0 = pd.Timestamp("2020-02-01 00:59")   # time of x_train_stage_2[0]
TEST_T0 = pd.Timestamp("2020-06-29 07:11")    # target time of x_*_1h[0] (cell 14)
GAP_MERGE = 30                                # alarms closer than this (min) form one episode
HORIZONS = {"now": ("x_actual_1h.npy", 0), "1h": ("x_pred_1h.npy", 60),
            "3h": ("x_pred_3h.npy", 180), "6h": ("x_pred_6h.npy", 360)}
EVENTS = pd.concat([OFFICIAL, UNOFFICIAL]).sort_values("start")[["start", "end"]]


def load(name):
    return np.load(io.BytesIO(ZF.read("MetroPT3_Results/" + name)))


def early_label(times, h_min):
    """1 if a failure starts in (t, t + h]."""
    y = np.zeros(len(times), dtype=int)
    for s in EVENTS.start:
        y[(times < s) & (times >= s - pd.Timedelta(minutes=h_min))] = 1
    return y


def new_model():
    return preprocessing.StandardScaler(), forest.ARFClassifier(
        n_models=100, lambda_value=2.5, grace_period=40, leaf_prediction='mc', delta=0.2, seed=42)


def warm_up(X, y):
    sc, m = new_model()
    for x, yy in stream.iter_array(X, y):
        sc.learn_one(x)
        m.learn_one(sc.transform_one(x), yy)
    return sc, m


def prequential(sc, m, X, y, delay):
    pred, queue = [], deque()
    for i, (x, yy) in enumerate(stream.iter_array(X, y)):
        x_s = sc.transform_one(x)
        p = m.predict_one(x_s)
        pred.append(p if p is not None else 0)
        sc.learn_one(x)
        queue.append((i, x_s, int(yy)))
        while queue and queue[0][0] <= i - delay:
            _, xq, yq = queue.popleft()
            m.learn_one(xq, yq)
    return np.array(pred)


def event_metrics(alarm_times, t0, t1):
    leads, used = [], np.zeros(len(alarm_times), dtype=bool)
    for e in EVENTS[(EVENTS.start >= t0) & (EVENTS.start <= t1)].itertuples():
        win = ((alarm_times >= e.start - pd.Timedelta(hours=6)) & (alarm_times <= e.end)).to_numpy()
        used |= win
        leads.append((e.start - alarm_times[win].min()).total_seconds() / 60 if win.any() else np.nan)
    fa = alarm_times[~used].sort_values()
    episodes = int((fa.diff() > pd.Timedelta(minutes=GAP_MERGE)).sum() + (len(fa) > 0))
    lead = np.array(leads)
    return dict(events=len(lead), detected=int(np.isfinite(lead).sum()), early=int((lead > 0).sum()),
                lead_min=";".join("miss" if np.isnan(v) else f"{v:.0f}" for v in lead),
                false_alarms_30d=round(episodes / ((t1 - t0).total_seconds() / 86400) * 30, 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", nargs="+", default=["A", "B", "C"])
    ap.add_argument("--delays", type=int, nargs="+", default=[24 * 60], help="label delay (min) for B and C")
    ap.add_argument("--horizons", nargs="+", default=list(HORIZONS))
    ap.add_argument("--out", default="a8_before_after.csv")
    args = ap.parse_args()

    X_tr = load('x_train_stage_2.npy').astype('float32')
    y_tr_ongoing = load('y_train_stage_2.npy').ravel().astype(int)
    y_te_ongoing = load('y_tag_test.npy').ravel().astype(int)
    t_train = TRAIN_T0 + pd.to_timedelta(np.arange(len(X_tr)), unit="min")
    rows = []
    runs = [(v, 0 if v == "A" else d) for v in args.variants for d in ([0] if v == "A" else args.delays)]
    for v, delay in runs:
        bases = {}
        for label in args.horizons:
            fname, h = HORIZONS[label]
            h_lab = h or 60
            if h_lab not in bases:
                bases[h_lab] = warm_up(X_tr, early_label(t_train, h_lab) if v == "C" else y_tr_ongoing)
            X = load(fname).astype('float32')
            target_t = TEST_T0 + pd.to_timedelta(np.arange(len(X)), unit="min")
            decision_t = target_t - pd.Timedelta(minutes=60) if h else target_t
            y = early_label(decision_t, h_lab) if v == "C" else y_te_ongoing[:len(X)]
            sc, m = copy.deepcopy(bases[h_lab])
            p = prequential(sc, m, X, y, delay)
            r = dict(variant=v, delay_min=delay, horizon=label, precision=precision_score(y, p, zero_division=0),
                     recall=recall_score(y, p, zero_division=0), f1=f1_score(y, p, zero_division=0),
                     **event_metrics(pd.Series(decision_t[p == 1]), decision_t[0], decision_t[-1]))
            rows.append(r)
            print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in r.items()}, flush=True)

    res = pd.DataFrame(rows).round(4)
    res.to_csv(OUT / args.out, index=False)
    print("\n" + res.to_string(index=False))
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        commit = "unknown"
    log = res[res.horizon == "1h"].assign(
        date=datetime.date.today(), commit=commit, config="olp_cell14_fix", fold="olp_70_30", seed=42, stage=2,
        model="ARFC", metric_main="F1_1h", value=lambda d: d.f1, notes=lambda d: "variant " + d.variant + ", delay " + d.delay_min.astype(str) + " min")
    log[["date", "commit", "config", "fold", "seed", "stage", "model", "metric_main", "value", "notes"]].to_csv(
        LOG, mode="a", header=False, index=False)
    print("Saved ->", OUT / args.out)


if __name__ == "__main__":
    main()
