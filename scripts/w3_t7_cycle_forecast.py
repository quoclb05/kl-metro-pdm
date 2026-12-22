"""W3 T7: stage-1 variant forecasting cycle-level features (G3 2.5, T7), then detectors on its residuals.

Forecaster: one LightGBM (L1) per feature and horizon on lags and rolling means of the 8 cycle features
plus time of day; trained on healthy train rows of the fold (input and target time healthy), early
stopping on the fold's validation. Skill = 1 - MAE / MAE(persistence) on healthy test rows.
Residual = actual - forecast, stamped at the target time. Detectors (ECOD, PCA, IForest x3) are fitted
on healthy residuals of the first half of fold-k validation, thresholds on the second halves of
validation 1..k (budget 1 FA/30 days), as in T2(a).
Run from repo root:  python scripts/w3_t7_cycle_forecast.py
"""
import argparse
import sys
import warnings
from functools import partial
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import RAW, W1, cycles, minute_features  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import score  # noqa: E402
from scripts.w3_t2b_cycle_detectors import FA_BUDGET, GRID, SMOOTH  # noqa: E402
from src.data.cycle_features import CYCLE, cycle_features  # noqa: E402
from src.data.events import ALL16, OFFICIAL, UNOFFICIAL, healthy_mask  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import (evaluate_events, in_intervals, masked_intervals,  # noqa: E402
                             merge_intervals, pooled_fa_rate, to_intervals)
from src.log import log_runs  # noqa: E402
from src.models.detectors import ECOD, PCA, IForest, calibrator, pick_threshold  # noqa: E402

warnings.filterwarnings("ignore", message="The argument .eval_set. is deprecated")
HORIZONS = {"1h": 60, "3h": 180, "6h": 360}
DETECTORS = {"ECOD": ECOD, "PCA": PCA, **{f"IForest_s{k}": partial(IForest, seed=k) for k in range(3)}}


def inputs(f):
    cols = {}
    for c in CYCLE:
        cols[c] = f[c]
        for L in (30, 60, 120):
            cols[f"{c}_lag{L}"] = f[c].shift(L)
        for w in (60, 240):
            cols[f"{c}_mean{w}"] = f[c].rolling(w, min_periods=w // 2).mean()
    tod = (f.index.hour * 60 + f.index.minute) / 1440
    cols["tod_sin"], cols["tod_cos"] = np.sin(2 * np.pi * tod), np.cos(2 * np.pi * tod)
    return pd.DataFrame(cols, index=f.index).astype("float32")


def forecast_fold(X, f, ok, r, k):
    """Per horizon: predictions for decision rows whose target time lies in [val_start, test_end]."""
    t = f.index
    res, rows = {}, []
    for hname, h in HORIZONS.items():
        tgt = f[CYCLE].shift(-h)
        ok_t = ok & np.r_[ok[h:], np.zeros(h, dtype=bool)]
        has_y = tgt.notna().all(axis=1).to_numpy()
        tt = t + pd.Timedelta(minutes=h)
        tr = ok_t & has_y & (tt < r.val_start)
        va = ok_t & has_y & (t >= r.val_start) & (tt < r.train_end)
        out = (tt >= r.val_start) & (tt <= r.test_end) & has_y
        te = ok_t & (tt >= r.test_start) & (tt <= r.test_end) & has_y
        pred = pd.DataFrame(index=tt[out], columns=CYCLE, dtype=float)
        for c in CYCLE:
            mdl = lgb.LGBMRegressor(objective="l1", n_estimators=2000, learning_rate=0.05, num_leaves=31,
                                    min_child_samples=50, subsample=0.8, subsample_freq=1,
                                    colsample_bytree=0.8, random_state=0, verbose=-1)
            mdl.fit(X[tr], tgt.loc[tr, c], eval_set=[(X[va], tgt.loc[va, c])], eval_metric="l1",
                    callbacks=[lgb.early_stopping(50, verbose=False)])
            pred[c] = mdl.predict(X[out])
            y, p, pers = tgt.loc[te, c].to_numpy(), mdl.predict(X[te]), f.loc[te, c].to_numpy()
            mae, mae_p = np.abs(p - y).mean(), np.abs(pers - y).mean()
            rows.append(dict(fold=k, horizon=hname, feature=c, n=int(te.sum()), mae=mae, mae_persist=mae_p,
                             skill=1 - mae / mae_p if mae_p > 0 else np.nan, trees=mdl.best_iteration_))
        actual = tgt.loc[out, CYCLE].set_axis(tt[out])
        res[hname] = (actual - pred).astype(float)
        print(f"  fold {k} {hname}: train {int(tr.sum())} val {int(va.sum())} test {int(te.sum())}")
    return res, rows


def detect(resid, ok_stamp, folds, gaps, masks, hname):
    """Alerts on the test periods per detector (T2(a) protocol)."""
    alerts = {}
    for name, Det in DETECTORS.items():
        sc, mids, n_fit = {}, {}, {}
        for k, r in folds.iterrows():
            R = resid[k][hname].dropna()
            mid = r.val_start + (r.train_end - r.val_start) / 2
            fit = R[(R.index < mid) & ok_stamp.reindex(R.index, fill_value=False).to_numpy()].to_numpy()
            n_fit[k] = len(fit)
            d = Det().fit(fit)
            cal = calibrator(d.score(fit))
            x = R[R.index >= mid]
            s = pd.Series(cal(d.score(x.to_numpy())), index=x.index).asfreq("1min")
            sc[k], mids[k] = s.rolling(SMOOTH, min_periods=SMOOTH // 2).median(), mid
        a = []
        for k, r in folds.iterrows():
            def fa(th, k=k):
                return pooled_fa_rate([evaluate_events(sc[j] >= th, OFFICIAL, gaps, mids[j],
                                                       folds.loc[j, "train_end"], masks=masks)[1]
                                       for j in folds.loc[:k].index])
            th = pick_threshold(GRID, fa, FA_BUDGET)
            s = sc[k][(sc[k].index >= r.test_start) & (sc[k].index <= r.test_end)]
            a.append(s >= th)
            print(f"    {name} fold {k}: fit {n_fit[k]} rows, threshold {th}")
        base, _, seed = name.partition("_s")
        alerts[f"{base}_cyc{hname}" + (f"_s{seed}" if seed else "")] = pd.concat(a)
    return alerts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detect", nargs="+", default=["1h", "3h", "6h"], help="horizons for stage-2 detection")
    ap.add_argument("--out", default=str(W3 / "t7"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"), frozen)
    raw = raw[~in_intervals(raw.index, frozen)]
    seg = cycles(raw)
    f = cycle_features(minute_features(raw, seg), seg)
    ok = (healthy_mask(f.index) & f.notna().all(axis=1).to_numpy() & ~in_intervals(f.index, masked_intervals(gaps)))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()
    X = inputs(f)

    resid, skill = {}, []
    for k, r in folds.iterrows():
        resid[k], rows = forecast_fold(X, f, ok, r, k)
        skill += rows
        pd.DataFrame(skill).to_csv(out / "t7_skill.csv", index=False)
    sk = pd.DataFrame(skill)
    summ = sk.groupby(["horizon", "feature"])[["mae", "mae_persist", "skill"]].mean().round(4).unstack(0)
    summ.to_csv(out / "t7_skill_summary.csv")
    log_runs([dict(fold=k, seed=0, stage=1, model="LightGBM-cycle", metric_main=f"skill_MAE_vs_persist_{h}",
                   value=round(g.skill.mean(), 4)) for (k, h), g in sk.groupby(["fold", "horizon"])],
             "w3_t7_cycle", "features=CYCLE;inputs=lags 30/60/120, means 60/240, time of day;objective=l1")
    print("\n", summ.to_string())

    ok_stamp = pd.Series(ok, index=f.index)
    rule = pd.read_csv(W3 / "t1/t4_summary.csv").query(
        "detector == 'duty60>=0.5' and events_def in ['official', 'all16']")
    for hname in args.detect:
        alerts = detect(resid, ok_stamp, folds, gaps, masks, hname)
        tabs = []
        for tag, events, msk in (("official", OFFICIAL, masks), ("all16", ALL16, [])):
            e_all, s_all = zip(*[score(n, a, events, folds, gaps, msk) for n, a in alerts.items()])
            t = summarise(pd.concat(e_all, ignore_index=True), pd.concat(s_all, ignore_index=True))
            t.insert(0, "events_def", tag)
            tabs.append(t)
        tab = pd.concat([*tabs, rule], ignore_index=True)
        tab.to_csv(out / f"t7_summary_{hname}.csv", index=False)
        pooled = tab[(tab.fold.astype(str) == "pooled") & (tab.events_def == "official")]
        log_runs([dict(fold="pooled", seed=0, stage=2, model=f"{d}|official", metric_main=c, value=v)
                  for d, g in pooled.set_index("detector").iterrows()
                  for c, v in g[["detected", "pre_onset", "fa_per_30d"]].items()],
                 "w3_t7_cycle_detect", f"horizon={hname};fit=val first half;thr=val second halves 1..k")
        print("\n", pooled[["detector", "detected", "pre_onset", "n_fa", "fa_per_30d"]].to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
