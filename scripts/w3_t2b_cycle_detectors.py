"""W3 T2(b): ECOD and IForest directly on cycle-level features (no stage 1).

Per fold k: fit on healthy train data, calibrate scores on train, smooth, then pick the threshold
on the validation periods of folds 1..k (expanding window, G3 2.2), each scored by its own fold model.
Compared with the duty rule on official and effective event times.
Run from repo root:  python scripts/w3_t2b_cycle_detectors.py
"""
import argparse
import sys
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import RAW, W1, cycles, minute_features  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import TAU, score  # noqa: E402
from src.data.cycle_features import CYCLE, cycle_features  # noqa: E402
from src.data.events import ALL16, EFFECTIVE, OFFICIAL, UNOFFICIAL, healthy_mask  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.eval.events import (evaluate_events, in_intervals, masked_intervals,  # noqa: E402
                             merge_intervals, pooled_fa_rate, to_intervals)
from src.models.detectors import AE, ECOD, LOF, PCA, IForest, calibrator, pick_threshold  # noqa: E402

SMOOTH = 10        # minutes, rolling median of the score (preset, not tuned)
FA_BUDGET = 1.0    # max false alarms per 30 days on validation
GRID = [0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32]
SEEDS = [0, 1, 2, 3, 4]   # IForest is stochastic: report spread over seeds
DETECTORS = {"ECOD": ECOD, "PCA": PCA, **{f"IForest_s{k}": partial(IForest, seed=k) for k in SEEDS},
             **{f"AE_s{k}": partial(AE, seed=k) for k in SEEDS[:3]},
             **{f"LOF_s{k}": partial(LOF, seed=k) for k in SEEDS[:3]}}


def fold_scores(Det, f, ok, folds):
    """Smoothed, calibrated score series of each fold's own model."""
    valid = f.notna().all(axis=1)
    out, stats = {}, {}
    for k, r in folds.iterrows():
        tr = ok & (f.index >= r.train_start) & (f.index < r.val_start)
        d = Det().fit(f.loc[tr, CYCLE].to_numpy())
        cal = calibrator(d.score(f.loc[tr, CYCLE].to_numpy()))
        s = pd.Series(np.nan, index=f.index)
        s[valid] = cal(d.score(f.loc[valid, CYCLE].to_numpy()))
        out[k] = s.rolling(SMOOTH, min_periods=SMOOTH // 2).median()
        q = f.loc[tr, CYCLE].quantile([0.25, 0.5, 0.75])
        stats[k] = (q.loc[0.5], (q.loc[0.75] - q.loc[0.25]).replace(0, np.nan))
        print(f"  fold {k}: train rows {int(tr.sum())}")
    return out, stats


def episode_table(name, a, f, stats, folds, gaps, masks):
    """Test alert episodes with FA flag and the feature that deviates most from fold train (median/IQR)."""
    rows = []
    for k, r in folds.iterrows():
        ep = evaluate_events(a, OFFICIAL, gaps, r.test_start, r.test_end, masks=masks, return_episodes=True)[2]
        med, iqr = stats[k]
        for e in ep.itertuples():
            z = ((f.loc[e.start:e.end, CYCLE].median() - med) / iqr)
            top = z.abs().idxmax() if z.notna().any() else None
            rows.append(dict(detector=name, fold=k, start=e.start, end=e.end,
                             hours=round((e.end - e.start) / pd.Timedelta("1h"), 2), is_fa=e.is_fa,
                             top_feature=top, top_z=round(z[top], 1) if top else np.nan))
    return pd.DataFrame(rows)


def thresholds(sc, folds, gaps, masks):
    rows = []
    for k in folds.index:
        def fa(t, k=k):
            sums = [evaluate_events(sc[j] >= t, OFFICIAL, gaps, folds.loc[j, "val_start"],
                                    folds.loc[j, "train_end"], masks=masks)[1] for j in folds.loc[:k].index]
            return pooled_fa_rate(sums)
        t = pick_threshold(GRID, fa, FA_BUDGET)
        rows.append(dict(fold=k, threshold=t, val_fa_per_30d=round(fa(t), 2), within_budget=fa(t) <= FA_BUDGET))
    return pd.DataFrame(rows).set_index("fold")


def log_pooled(tab, config, notes):
    rows = []
    for r in tab[tab.fold == "pooled"].itertuples():
        for metric in ("detected", "pre_onset", "timely_2h", "fa_per_30d"):
            rows.append(dict(fold="pooled", seed=0, stage=2, model=f"{r.detector}|{r.events_def}",
                             metric_main=metric, value=getattr(r, metric)))
    log_runs(rows, config, notes)


def seed_spread(tab, eps, folds):
    """Per stochastic detector and seed: detections, FA in fold 1 vs 2-4, lead of the first #4 episode."""
    s4 = OFFICIAL.set_index("id").loc[4, "start"]
    rows = []
    for name in [d for d in DETECTORS if "_s" in d]:
        t = tab[(tab.events_def == "official") & (tab.detector == name)]
        f = t[t.fold != "pooled"].astype({"fold": int})
        e4 = eps[(eps.detector == name) & (eps.fold == folds.index[-1]) & ~eps.is_fa]
        first = e4.start.min()
        rows.append(dict(detector=name, detected=int(t[t.fold == "pooled"].detected.iloc[0]),
                         fa_fold1=int(f[f.fold == 1].n_fa.sum()), fa_fold2_4=int(f[f.fold > 1].n_fa.sum()),
                         lead4_h=round((s4 - first) / pd.Timedelta("1h"), 2) if pd.notna(first) else np.nan))
    return pd.DataFrame(rows)


def prepare():
    """Minute features, cycle features, gaps (incl. frozen), unofficial masks, healthy fit rows."""
    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"), frozen)
    raw = raw[~in_intervals(raw.index, frozen)]
    seg = cycles(raw)
    m = minute_features(raw, seg)
    f = cycle_features(m, seg)
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    ok = (healthy_mask(f.index) & f.notna().all(axis=1).to_numpy()
          & ~in_intervals(f.index, masked_intervals(gaps)))
    return m, f, gaps, masks, ok


def cycle_alerts(Det, f, ok, folds, gaps, masks):
    """Test alerts of one detector on cycle features, with its fold scores, train stats and thresholds."""
    sc, stats = fold_scores(Det, f, ok, folds)
    thr = thresholds(sc, folds, gaps, masks)
    a = pd.Series(False, index=f.index)
    for k, r in folds.iterrows():
        te = (f.index >= r.test_start) & (f.index <= r.test_end)
        a[te] = (sc[k] >= thr.loc[k, "threshold"])[te]
    return a, stats, thr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(W3 / "t2b"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    m, f, gaps, masks, ok = prepare()
    folds = load_folds()

    alerts, thr_tabs, eps = {}, [], []
    for name, Det in DETECTORS.items():
        print(name)
        a, stats, thr = cycle_alerts(Det, f, ok, folds, gaps, masks)
        thr_tabs.append(thr.assign(detector=name))
        alerts[name] = a
        eps.append(episode_table(name, a, f, stats, folds, gaps, masks))
    alerts[f"duty60>={TAU}"] = m["duty60"] >= TAU

    tabs, evs = [], []
    for tag, events, msk in [("official", OFFICIAL, masks), ("effective", EFFECTIVE, masks), ("all16", ALL16, [])]:
        e_all, s_all = zip(*[score(n, a, events, folds, gaps, msk) for n, a in alerts.items()])
        ev, sums = pd.concat(e_all, ignore_index=True), pd.concat(s_all, ignore_index=True)
        tab = summarise(ev, sums)
        tab.insert(0, "events_def", tag)
        ev.insert(0, "events_def", tag)
        tabs.append(tab); evs.append(ev)

    thr = pd.concat(thr_tabs).reset_index()
    tab, ev = pd.concat(tabs, ignore_index=True), pd.concat(evs, ignore_index=True)
    thr.to_csv(out / "t2b_thresholds.csv", index=False)
    tab.to_csv(out / "t2b_summary.csv", index=False)
    ev.to_csv(out / "t2b_events.csv", index=False)
    log_pooled(tab, "w3_t2b_cycle", f"smooth={SMOOTH};fa_budget={FA_BUDGET};grid={GRID[0]}-{GRID[-1]};expanding_window")
    eps = pd.concat(eps, ignore_index=True)
    eps.to_csv(out / "t2b_episodes.csv", index=False)
    spread = seed_spread(tab, eps, folds)
    spread.to_csv(out / "t2b_seeds.csv", index=False)
    spread["family"] = spread.detector.str.split("_s").str[0]
    stats = spread.drop(columns="detector").groupby("family").agg(["mean", "std", "min", "max"]).round(2)
    for fam, g in spread.groupby("family"):
        m = g.drop(columns=["detector", "family"])
        log_runs([dict(fold="pooled", seed=f"{len(g)} seeds", stage=2, model=f"{fam}|official", metric_main=f"{c}_mean",
                       value=round(m[c].mean(), 3)) for c in m.columns], "w3_t2b_cycle",
                 f"sd={m.std().round(2).to_dict()}")
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print("\n", thr.to_string(index=False))
        print("\n", tab[tab.events_def == "official"][["detector", "fold", "detected", "pre_onset", "L_onset_h",
                                                        "L_func_h", "n_fa", "data_days", "fa_per_30d"]].to_string(index=False))
        fa = eps[eps.is_fa]
        print("\nFA episodes by fold and top feature:\n",
              fa.groupby(["detector", "fold", "top_feature"]).agg(n=("hours", "size"), hours=("hours", "sum")).to_string())
        print("\nEpisodes touching failure zones:\n", eps[~eps.is_fa].to_string(index=False))
        print("\n", ev[["events_def", "detector", "id", "t_a", "L_onset_h", "L_func_h",
                        "long_pre_alert", "outcome"]].to_string(index=False))
    print("\nStochastic detectors over seeds:\n", spread.to_string(index=False), "\n", stats.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
