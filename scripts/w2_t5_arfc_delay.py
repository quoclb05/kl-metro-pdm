"""W2 T5: before-after table for OLP stage 2 (ARFC, horizon 1h) with label delay counted from the target time.

W1 A8 released the label of sample i at step i + d. Sample i is decided one hour before its target time,
so "delay 1h" there means zero real delay. Here a label is used only when decision time >= target time + d.
Scored with the W2 event evaluator (official failures; unofficial intervals masked as in T4).
Run from repo root:  python scripts/w2_t5_arfc_delay.py
"""
import argparse
import copy
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w1_a8_stage2_fixes import TEST_T0, load, warm_up  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.eval.events import evaluate_events, to_intervals  # noqa: E402
from src.models.online import prequential_delayed, release_step  # noqa: E402

W1 = ROOT / "results/w1"
H = pd.Timedelta("1h")
# Realistic delays: maintenance time minus failure start (#4 is the only official failure in this test set)
DELAYS_H = {"0": 0, "1": 1, "3": 3, "6": 6, "24": 24, "real #4 (9.5)": 9.5, "real max (78)": 78}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results/w2/t5"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    X_tr = load("x_train_stage_2.npy").astype("float32")
    y_tr = load("y_train_stage_2.npy").ravel().astype(int)
    X = load("x_pred_1h.npy").astype("float32")
    y = load("y_tag_test.npy").ravel().astype(int)[:len(X)]
    target_t = TEST_T0 + pd.to_timedelta(np.arange(len(X)), unit="min")
    decision_t = target_t - H

    gaps = to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end")
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    print(f"[{time.strftime('%H:%M:%S')}] warm-up on {len(X_tr)} samples")
    base = warm_up(X_tr, y_tr)

    runs = [("A: OLP notebook (label right after prediction)", "-1 (future)", np.arange(len(X)) + 1)]
    runs += [(f"ARFC, label delay {k} h", v, release_step(target_t, decision_t, pd.Timedelta(hours=v)))
             for k, v in DELAYS_H.items()]

    rows = []
    for name, d, rel in runs:
        sc, m = copy.deepcopy(base)
        p = prequential_delayed(sc, m, X, y, rel)
        alerts = pd.Series(p == 1, index=decision_t)
        ev, s = evaluate_events(alerts, OFFICIAL, gaps, decision_t[0], decision_t[-1], masks=masks)
        e = ev.iloc[0] if len(ev) else None
        rows.append(dict(
            protocol=name, delay_h=d,
            f1_point=round(f1_score(y, p, zero_division=0), 4),
            precision=round(precision_score(y, p, zero_division=0), 4),
            recall=round(recall_score(y, p, zero_division=0), 4),
            detected=f"{int(e is not None and e.outcome in ('pre_onset', 'timely', 'late'))}/{len(ev)}",
            outcome=None if e is None else e.outcome,
            L_onset_min=None if e is None else round(e.L_onset_h * 60, 1),
            L_func_h=None if e is None else round(e.L_func_h, 2),
            timely_2h=f"{int(e is not None and bool(e.timely))}/{len(ev)}",
            n_fa=s["n_fa"], fa_per_30d=round(s["fa_per_30d"], 2), data_days=round(s["data_days"], 1)))
        print(f"[{time.strftime('%H:%M:%S')}]", rows[-1], flush=True)

    tab = pd.DataFrame(rows)
    tab.to_csv(out / "t5_before_after.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 20):
        print(f"\nTest {decision_t[0]} – {decision_t[-1]}; official failures in test: {len(ev)}")
        print(tab.to_string(index=False))
    print("Saved ->", out)


if __name__ == "__main__":
    main()
