"""W3 T1: frozen data as gaps, split coverage rule, preset tau; rerun T4 on official and effective events."""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import RAW, W1, cycles, minute_features  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, STARTUP_X, lps_inservice, summarise  # noqa: E402
from src.data.events import ALL16, EFFECTIVE, OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.eval.events import evaluate_events, in_intervals, merge_intervals, overlap, to_intervals  # noqa: E402

TAU = 0.5  # preset: compressor loading more than half the time (G3 2.2)


def hours(iv):
    return sum((b - a for a, b in iv), pd.Timedelta(0)) / pd.Timedelta("1h")


def score(name, alerts, events, folds, gaps, masks):
    rows, sums = [], []
    for f, r in folds.iterrows():
        ev, s = evaluate_events(alerts, events, gaps, r.test_start, r.test_end, masks=masks)
        ev.insert(0, "fold", f)
        ev.insert(0, "detector", name)
        rows.append(ev)
        sums.append(dict(detector=name, fold=f, **s))
    return pd.concat(rows, ignore_index=True), pd.DataFrame(sums)


def val_test_overlap(folds):
    """Validation of fold k inside the test period of an earlier fold j (G3 2.2)."""
    rows = []
    for k, rk in folds.iterrows():
        for j, rj in folds.loc[:k - 1].iterrows():
            h = overlap(rk.val_start, rk.train_end, [(rj.test_start, rj.test_end)]) / pd.Timedelta("1h")
            if h > 0:
                rows.append(dict(val_fold=k, test_fold=j, overlap_h=round(h, 1)))
    return pd.DataFrame(rows)


def log_pooled(tab, config, notes):
    rows = []
    for r in tab[tab.fold == "pooled"].itertuples():
        for metric in ("detected", "pre_onset", "timely_2h", "fa_per_30d"):
            rows.append(dict(fold="pooled", seed=0, stage=2, model=f"{r.detector}|{r.events_def}",
                             metric_main=metric, value=getattr(r, metric)))
    log_runs(rows, config, notes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(W3 / "t1"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    gaps0 = to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end")
    gaps = merge_intervals(gaps0, frozen)
    fz = pd.DataFrame(frozen, columns=["start", "end"])
    fz["hours"] = (fz.end - fz.start) / pd.Timedelta("1h")
    fz.to_csv(out / "frozen_segments.csv", index=False)

    raw = raw[~in_intervals(raw.index, frozen)]
    m = minute_features(raw, cycles(raw))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()

    tabs, evs = [], []
    for tag, events, msk in [("official", OFFICIAL, masks), ("effective", EFFECTIVE, masks), ("all16", ALL16, [])]:
        e_all, s_all = [], []
        for x in STARTUP_X:
            e, s = score(f"LPS_inservice_x{x}", lps_inservice(m, gaps, x), events, folds, gaps, msk)
            e_all.append(e); s_all.append(s)
        e, s = score(f"duty60>={TAU}", m["duty60"] >= TAU, events, folds, gaps, msk)
        e_all.append(e); s_all.append(s)
        ev, sums = pd.concat(e_all, ignore_index=True), pd.concat(s_all, ignore_index=True)
        tab = summarise(ev, sums)
        tab.insert(0, "events_def", tag)
        ev.insert(0, "events_def", tag)
        tabs.append(tab); evs.append(ev)

    tab, ev = pd.concat(tabs, ignore_index=True), pd.concat(evs, ignore_index=True)
    tab.to_csv(out / "t4_summary.csv", index=False)
    ev.to_csv(out / "t4_events.csv", index=False)
    log_pooled(tab, "w3_t1_t4_rerun", f"tau={TAU} preset;frozen_h={hours(frozen):.1f}")
    ov = val_test_overlap(folds)
    ov.to_csv(out / "val_test_overlap.csv", index=False)

    print(f"Frozen: {len(frozen)} segments, {hours(frozen):.1f} h; "
          f"new excluded beyond gaps: {hours(gaps) - hours(gaps0):.1f} h")
    print(fz.to_string(index=False))
    print("\nValidation overlapping earlier test periods:\n", ov.to_string(index=False))
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print("\n", tab.to_string(index=False))
        print("\n", ev[ev.detector.str.startswith("duty")][
            ["events_def", "id", "cov_pre", "cov_in", "t_a", "L_onset_h", "L_func_h", "long_pre_alert", "outcome"]
        ].to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
