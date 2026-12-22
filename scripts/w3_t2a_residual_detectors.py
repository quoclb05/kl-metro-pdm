"""W3 T2(a): ECOD and IForest on stage-1 residuals (G2 2.3, G3 T2).

Residual r = true - pred at horizon H, stamped when the truth is known: t_last_input + H + 1 min (causal).
DV_pressure dropped (G3 2.5). Per fold k: fit on the healthy first half of fold k validation (stage-1
training residuals are in-sample), threshold on the second halves of validation 1..k (expanding window,
G3 2.2), budget 1 FA/30 days. One detector per stage-1 seed; IForest uses the same seed.
--fit expanding: fit on the healthy first halves of validation 1..k pooled (each fold's own stage-1
residuals), as Davari et al. (2021) train on a longer normal window; output goes to t2a_fitexp.
Run from repo root:  python scripts/w3_t2a_residual_detectors.py --horizon 1h [--fit expanding]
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
from scripts.w2_t3_event_profiles import W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import score  # noqa: E402
from scripts.w3_t2b_cycle_detectors import FA_BUDGET, GRID, SMOOTH  # noqa: E402
from src.data.events import ALL16, EFFECTIVE, OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import evaluate_events, merge_intervals, pooled_fa_rate, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import AE, ECOD, LOF, PCA, IForest, calibrator, pick_threshold  # noqa: E402

T6 = W3 / "t6"
DROP = ["DV_pressure"]
HZ = {"1h": 60, "3h": 180, "6h": 360}


def to_time(t):
    """npz times may be stored in ns or (older runs) us."""
    t = np.asarray(t)
    return pd.to_datetime(t, unit="ns" if t.max() > 1e17 else "us")


def residuals(fold, seed, part, h):
    z = np.load(T6 / f"fold{fold}_seed{seed}_{part}_pred.npz")
    keep = [i for i, c in enumerate(z["targets"]) if c not in DROP]
    r = z[f"true_{h}"][:, keep] - z[f"pred_{h}"][:, keep]
    idx = to_time(z["t"]) + pd.Timedelta(minutes=HZ[h] + 1)
    return pd.DataFrame(r, index=idx).sort_index(), pd.Series(z["healthy"], index=idx).sort_index()


def fit_rows(fold, seed, h, r):
    """Healthy residuals in the first half of fold validation."""
    rv, hv = residuals(fold, seed, "val", h)
    mid = r.val_start + (r.train_end - r.val_start) / 2
    return rv[(rv.index < mid) & hv.to_numpy()].to_numpy()


def fold_score(fold, seed, Det, h, r, fit=None):
    """Smoothed calibrated score on val second half + test, on a minute grid."""
    rv, _ = residuals(fold, seed, "val", h)
    rt, _ = residuals(fold, seed, "test", h)
    mid = r.val_start + (r.train_end - r.val_start) / 2
    if fit is None:
        fit = fit_rows(fold, seed, h, r)
    d = Det().fit(fit)
    cal = calibrator(d.score(fit))
    x = pd.concat([rv[rv.index >= mid], rt])
    s = pd.Series(cal(d.score(x.to_numpy())), index=x.index)
    s = s[~s.index.duplicated()].asfreq("1min")
    return s.rolling(SMOOTH, min_periods=SMOOTH // 2).median(), mid, len(fit)


def residual_alerts(name, Det, seed, h, folds, gaps, masks, fit_mode="own"):
    """Test alerts of one detector on stage-1 residuals; threshold per fold on validation 1..k."""
    sc, mids = {}, {}
    for k, r in folds.iterrows():
        fit = (np.vstack([fit_rows(j, seed, h, folds.loc[j]) for j in folds.loc[:k].index])
               if fit_mode == "expanding" else None)
        sc[k], mids[k], n_fit = fold_score(k, seed, Det, h, r, fit)
        print(f"  {name} fold {k}: fit rows {n_fit}")
    a = pd.Series(False, index=pd.date_range(min(s.index[0] for s in sc.values()),
                                             max(s.index[-1] for s in sc.values()), freq="1min"))
    thr = []
    for k, r in folds.iterrows():
        def fa(t, k=k):
            return pooled_fa_rate([evaluate_events(sc[j] >= t, OFFICIAL, gaps, mids[j],
                                                   folds.loc[j, "train_end"], masks=masks)[1]
                                   for j in folds.loc[:k].index])
        t = pick_threshold(GRID, fa, FA_BUDGET)
        thr.append(dict(detector=name, fold=k, threshold=t, val_fa_per_30d=round(fa(t), 2)))
        te = (sc[k].index >= r.test_start) & (sc[k].index <= r.test_end)
        hit = (sc[k] >= t)[te]
        a.loc[hit.index] = hit.to_numpy()
    return a, thr


def lead_first(a, events, eid, gaps, masks, r):
    """Hours from the first episode touching [s - 24 h, e] to s (not capped at W)."""
    ev = events.set_index("id").loc[eid]
    ep = evaluate_events(a, OFFICIAL, gaps, r.test_start, r.test_end, masks=masks, return_episodes=True)[2]
    near = ep[(ep.end >= ev.start - pd.Timedelta("24h")) & (ep.start <= ev.end)]
    return round((ev.start - near.start.min()) / pd.Timedelta("1h"), 2) if len(near) else np.nan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", choices=list(HZ), default="1h")
    ap.add_argument("--fit", choices=["own", "expanding"], default="own")
    ap.add_argument("--out", default=None)
    ap.add_argument("--stage1", default="t6", help="stage-1 result folder under W3 (needs val and test npz)")
    args = ap.parse_args()
    global T6
    T6 = W3 / args.stage1
    out = Path(args.out or W3 / ("t2a" if args.fit == "own" else "t2a_fitexp"))
    out.mkdir(parents=True, exist_ok=True)

    fz = pd.read_csv(W3 / "t1/frozen_segments.csv")
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"),
                           to_intervals(fz, "start", "end"))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    folds = load_folds()
    seeds = sorted({int(p.stem.split("_seed")[1].split("_")[0]) for p in T6.glob("fold4_seed*_test_pred.npz")})
    print("stage-1 seeds:", seeds)

    alerts, thr_rows, lead_rows = {}, [], []
    for seed in seeds:
        for det, Det in [("ECOD", ECOD), ("PCA", PCA), ("IForest", partial(IForest, seed=seed)),
                         ("AE", partial(AE, seed=seed)), ("LOF", partial(LOF, seed=seed))]:
            name = f"{det}_res{args.horizon}_s{seed}"
            a, thr = residual_alerts(name, Det, seed, args.horizon, folds, gaps, masks, args.fit)
            thr_rows += thr
            alerts[name] = a
            lead_rows.append(dict(detector=name, lead4_h=lead_first(a, OFFICIAL, 4, gaps, masks, folds.loc[4])))

    tabs, evs = [], []
    for tag, events, msk in [("official", OFFICIAL, masks), ("effective", EFFECTIVE, masks), ("all16", ALL16, [])]:
        e_all, s_all = zip(*[score(n, a, events, folds, gaps, msk) for n, a in alerts.items()])
        ev, sums = pd.concat(e_all, ignore_index=True), pd.concat(s_all, ignore_index=True)
        tab = summarise(ev, sums)
        tab.insert(0, "events_def", tag)
        ev.insert(0, "events_def", tag)
        tabs.append(tab); evs.append(ev)
    tab, ev = pd.concat(tabs, ignore_index=True), pd.concat(evs, ignore_index=True)
    rule = pd.read_csv(W3 / "t1/t4_summary.csv").query("detector == 'duty60>=0.5'")
    tab = pd.concat([tab, rule], ignore_index=True)
    thr = pd.DataFrame(thr_rows)
    lead = pd.DataFrame(lead_rows)

    sfx = f"_{args.horizon}"
    tab.to_csv(out / f"t2a_summary{sfx}.csv", index=False)
    ev.to_csv(out / f"t2a_events{sfx}.csv", index=False)
    thr.to_csv(out / f"t2a_thresholds{sfx}.csv", index=False)
    lead.to_csv(out / f"t2a_lead4{sfx}.csv", index=False)

    off = tab[(tab.events_def == "official")]
    per = off[off.fold != "pooled"].astype({"fold": int})
    spread = (off[off.fold == "pooled"][["detector", "detected", "pre_onset", "fa_per_30d"]]
              .merge(per[per.fold == 1].groupby("detector").n_fa.sum().rename("fa_fold1"), on="detector")
              .merge(per[per.fold > 1].groupby("detector").n_fa.sum().rename("fa_fold2_4"), on="detector")
              .merge(lead, on="detector", how="left"))
    spread.to_csv(out / f"t2a_spread{sfx}.csv", index=False)
    for det in ("ECOD", "PCA", "IForest", "AE", "LOF"):
        g = spread[spread.detector.str.startswith(det)]
        log_runs([dict(fold="pooled", seed="-".join(map(str, seeds)), stage=2, model=f"{det}|res{args.horizon}|official",
                       metric_main=f"{c}_mean", value=round(g[c].mean(), 3))
                  for c in ("detected", "pre_onset", "fa_fold1", "fa_fold2_4", "lead4_h")],
                 "w3_t2a_residual", f"horizon={args.horizon};drop={DROP};smooth={SMOOTH};fit={args.fit} val first half;"
                                    f"thr=val second halves 1..k;stage1={args.stage1}")
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print("\n", thr.pivot(index="fold", columns="detector", values="threshold").to_string())
        print("\n", spread.to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
