"""W2 T4: fold-protocol baselines (in-service LPS, compressor-duty threshold) scored per event."""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.w2_t3_event_profiles import RAW, W1, cycles, minute_features  # noqa: E402
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import load_metropt3  # noqa: E402
from src.eval.events import evaluate_events, pooled_fa_rate, to_intervals  # noqa: E402

OFF_MIN = 30          # motor off this long before a restart counts as start-up
STARTUP_X = [10, 30, 60]
DUTY_WIN = "duty60"
TAU_GRID = np.round(np.arange(0.50, 1.0001, 0.02), 2)
FA_BUDGET = 1.0       # max false alarms per 30 days on validation
L_REQS = [1, 2, 3]
MASK_PRE, MASK_POST = pd.Timedelta("6h"), pd.Timedelta("24h")  # unofficial leaks treated like official zones


def restarts(m):
    """Minutes where the motor starts after >= OFF_MIN minutes off."""
    on = (m["Motor_current"] > 1).fillna(False)
    run_id = (on != on.shift()).cumsum()
    off_len = (~on).groupby(run_id).transform("size").where(~on, 0)
    prev_off = off_len.shift().fillna(0)
    return m.index[on & ~on.shift(fill_value=False) & (prev_off >= OFF_MIN)]


def lps_inservice(m, gaps, x_min):
    """LPS alerts, dropping x_min after a motor restart or a data gap."""
    x = pd.Timedelta(minutes=x_min)
    starts = list(restarts(m)) + [b for _, b in gaps]
    a = m["LPS"].fillna(0) > 0
    for t in starts:
        a.loc[t:t + x] = False
    return a


def score(name, alerts, folds, gaps, masks, period="test"):
    rows, sums = [], []
    for f, r in folds.iterrows():
        lo, hi = (r.test_start, r.test_end) if period == "test" else (r.val_start, r.train_end)
        ev, s = evaluate_events(alerts, OFFICIAL, gaps, lo, hi, masks=masks)
        ev.insert(0, "fold", f)
        ev.insert(0, "detector", name)
        rows.append(ev)
        sums.append(dict(detector=name, fold=f, **s))
    return pd.concat(rows, ignore_index=True), pd.DataFrame(sums)


def pick_tau(m, folds, gaps, masks):
    """One tau for all folds: smallest tau whose pooled validation FA rate is within budget."""
    for t in TAU_GRID:
        sums = [evaluate_events(m[DUTY_WIN] >= t, OFFICIAL, gaps, r.val_start, r.train_end, masks=masks)[1]
                for _, r in folds.iterrows()]
        if pooled_fa_rate(sums) <= FA_BUDGET:
            return t
    return TAU_GRID[-1]


def summarise(ev, sums):
    out = []
    for (det, f), g in ev.groupby(["detector", "fold"]):
        s = sums[(sums.detector == det) & (sums.fold == f)].iloc[0]
        row = dict(detector=det, fold=f, events=len(g),
                   detected=int(g.outcome.isin(["pre_onset", "timely", "late"]).sum()),
                   pre_onset=int((g.outcome == "pre_onset").sum()),
                   not_evaluable=int((g.outcome == "not_evaluable").sum()),
                   L_onset_h=";".join(f"{v:.2f}" if pd.notna(v) else "-" for v in g.L_onset_h),
                   L_func_h=";".join(f"{v:.2f}" if pd.notna(v) else "-" for v in g.L_func_h),
                   n_fa=s.n_fa, data_days=round(s.data_days, 1))
        for L in L_REQS:
            row[f"timely_{L}h"] = int((g.L_func_h >= L).sum())
        out.append(row)
    tab = pd.DataFrame(out)
    pooled = tab.groupby("detector").agg(
        events=("events", "sum"), detected=("detected", "sum"), pre_onset=("pre_onset", "sum"),
        not_evaluable=("not_evaluable", "sum"), **{f"timely_{L}h": (f"timely_{L}h", "sum") for L in L_REQS},
        n_fa=("n_fa", "sum"), data_days=("data_days", "sum")).reset_index()
    pooled["fa_per_30d"] = [round(pooled_fa_rate(sums[sums.detector == d].to_dict("records")), 2)
                            for d in pooled.detector]
    pooled.insert(1, "fold", "pooled")
    return pd.concat([tab, pooled], ignore_index=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "results/w2/t4"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(RAW)
    m = minute_features(raw, cycles(raw))
    gaps = to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end")
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()

    evs, sums = [], []
    for x in STARTUP_X:
        e, s = score(f"LPS_inservice_x{x}", lps_inservice(m, gaps, x), folds, gaps, masks)
        evs.append(e); sums.append(s)

    tau = pick_tau(m, folds, gaps, masks)
    e, s = score(f"{DUTY_WIN}>={tau}", m[DUTY_WIN] >= tau, folds, gaps, masks)
    evs.append(e); sums.append(s)

    ev, sums = pd.concat(evs, ignore_index=True), pd.concat(sums, ignore_index=True)
    tab = summarise(ev, sums)
    ev.to_csv(out / "t4_events.csv", index=False)
    tab.to_csv(out / "t4_summary.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print("tau:", tau)
        print(tab.to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
