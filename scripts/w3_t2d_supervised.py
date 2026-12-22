"""W3 T2(d): supervised offline detectors on stage-1 residuals: XGBOD and LightGBM (G2 2.3).

Fold k (k >= 2) trains on all residuals stamped before its test start: validation of folds 1..k and
test of folds 1..k-1, each from its own stage-1 model (latest fold wins on overlap). Label 1 on
[s - 6 h, e] of official events; the 24 h after e, unofficial masks and gaps are dropped. Fold 1 has no
event before its test and is not applicable (G2). Inputs: residuals plus their 30/120-min rolling means.
XGBOD (Zhao & Hryniewicki, 2018): inputs + outlier scores of ECOD, PCA, IForest, AE, LOF fitted on
label-0 training rows -> XGBoost. LightGBM: inputs only. Alert = smoothed probability >= 0.5,
preset (no event-labelled validation is left for tuning it).
Run from repo root:  python scripts/w3_t2d_supervised.py --horizon 3h
"""
import argparse
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
from scripts.w2_t3_event_profiles import W1  # noqa: E402
from scripts.w2_t4_baselines import MASK_POST, MASK_PRE, summarise  # noqa: E402
from scripts.w3_t1_rerun_t4 import score  # noqa: E402
from scripts.w3_t2a_residual_detectors import HZ, T6, residuals  # noqa: E402
from scripts.w3_t2b_cycle_detectors import SMOOTH  # noqa: E402
from src.data.events import ALL16, OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.eval.events import in_intervals, masked_intervals, merge_intervals, to_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402
from src.models.detectors import AE, ECOD, LOF, PCA, IForest  # noqa: E402

W, POST = pd.Timedelta("6h"), pd.Timedelta("24h")
PROB = 0.5
MAX_FIT = 50000


def pooled_residuals(k, seed, h):
    """Residuals stamped before fold k test: val of folds 1..k and test of folds 1..k-1."""
    parts = [(j, "val") for j in range(1, k + 1)] + [(j, "test") for j in range(1, k)]
    frames = [residuals(j, seed, p, h)[0].assign(src=j) for j, p in parts]
    R = pd.concat(frames).reset_index(names="t").sort_values(["t", "src"])
    return R.drop_duplicates("t", keep="last").set_index("t").drop(columns="src")


def features(R):
    R = R.asfreq("1min")
    roll = [R.rolling(w, min_periods=w // 2).mean().add_suffix(f"_m{w}") for w in (30, 120)]
    return pd.concat([R, *roll], axis=1).dropna()


def tos(X0, Xs, seed):
    """Outlier scores of the unsupervised detectors (fitted on label-0 rows) as extra inputs."""
    rng = np.random.default_rng(seed)
    fit = X0[rng.choice(len(X0), min(len(X0), MAX_FIT), replace=False)]
    dets = {"ECOD": ECOD(), "PCA": PCA(), "IForest": IForest(seed=seed), "AE": AE(seed=seed), "LOF": LOF(seed=seed)}
    out = [np.empty((len(X), len(dets))) for X in Xs]
    for i, d in enumerate(dets.values()):
        d.fit(fit)
        for o, X in zip(out, Xs):
            o[:, i] = d.score(X)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--horizon", choices=list(HZ), default="3h")
    ap.add_argument("--out", default=str(W3 / "t2d"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    fz = pd.read_csv(W3 / "t1/frozen_segments.csv")
    gaps = merge_intervals(to_intervals(pd.read_csv(W1 / "mt3_gaps.csv"), "gap_start", "gap_end"),
                           to_intervals(fz, "start", "end"))
    masks = [(a - MASK_PRE, b + MASK_POST) for a, b in to_intervals(UNOFFICIAL)]
    drop_iv = masked_intervals(gaps, extra=masks) + [(e, e + POST) for e in OFFICIAL.end]
    pos_iv = [(s - W, e) for s, e in zip(OFFICIAL.start, OFFICIAL.end)]
    folds = load_folds()
    sup = folds.loc[folds.index >= 2]
    seeds = sorted({int(p.stem.split("_seed")[1].split("_")[0]) for p in T6.glob("fold4_seed*_test_pred.npz")})

    alerts, info = {}, []
    for seed in seeds:
        a = {"XGBOD": [], "LightGBM": []}
        for k, r in sup.iterrows():
            tr = features(pooled_residuals(k, seed, args.horizon))
            tr = tr[(tr.index < r.test_start) & ~in_intervals(tr.index, drop_iv)]
            y = in_intervals(tr.index, pos_iv).astype(int)
            te = features(residuals(k, seed, "test", args.horizon)[0])
            te = te[(te.index >= r.test_start) & (te.index <= r.test_end)]
            n_pos = int(y.sum())
            info.append(dict(seed=seed, fold=k, n_train=len(tr), n_pos=n_pos,
                             events_in_train=int(sum(((tr.index >= s) & (tr.index <= e)).any() for s, e in pos_iv)),
                             n_test=len(te)))
            print(f"  seed {seed} fold {k}: train {len(tr)} rows, {n_pos} positive; test {len(te)}")
            if n_pos == 0:
                continue
            Xtr, Xte = tr.to_numpy(), te.to_numpy()
            spw = (len(y) - n_pos) / n_pos
            Ttr, Tte = tos(Xtr[y == 0], [Xtr, Xte], seed)
            xgb = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8,
                                colsample_bytree=0.8, scale_pos_weight=spw, tree_method="hist",
                                eval_metric="logloss", random_state=seed, n_jobs=-1)
            xgb.fit(np.hstack([Xtr, Ttr]), y)
            lg = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=50,
                                    subsample=0.8, subsample_freq=1, colsample_bytree=0.8, scale_pos_weight=spw,
                                    random_state=seed, verbose=-1)
            lg.fit(Xtr, y)
            for name, p in (("XGBOD", xgb.predict_proba(np.hstack([Xte, Tte]))[:, 1]),
                            ("LightGBM", lg.predict_proba(Xte)[:, 1])):
                s = pd.Series(p, index=te.index).asfreq("1min").rolling(SMOOTH, min_periods=SMOOTH // 2).median()
                a[name].append(s >= PROB)
        for name, parts in a.items():
            if parts:
                alerts[f"{name}_res{args.horizon}_s{seed}"] = pd.concat(parts)

    info = pd.DataFrame(info)
    info.to_csv(out / f"t2d_train_info_{args.horizon}.csv", index=False)
    tabs, evs = [], []
    for tag, events, msk in (("official", OFFICIAL, masks), ("all16", ALL16, [])):
        e_all, s_all = zip(*[score(n, a, events, sup, gaps, msk) for n, a in alerts.items()])
        e = pd.concat(e_all, ignore_index=True)
        t = summarise(e, pd.concat(s_all, ignore_index=True))
        t.insert(0, "events_def", tag)
        e.insert(0, "events_def", tag)
        tabs.append(t); evs.append(e)
    tab, ev = pd.concat(tabs, ignore_index=True), pd.concat(evs, ignore_index=True)
    rule = pd.read_csv(W3 / "t1/t4_summary.csv").query(
        "detector == 'duty60>=0.5' and events_def in ['official', 'all16'] and fold in ['2', '3', '4']")
    tab = pd.concat([tab, rule], ignore_index=True)
    tab.to_csv(out / f"t2d_summary_{args.horizon}.csv", index=False)
    ev.to_csv(out / f"t2d_events_{args.horizon}.csv", index=False)

    pooled = tab[(tab.fold.astype(str) == "pooled") & (tab.events_def == "official")]
    log_runs([dict(fold="pooled 2-4", seed=d.split("_s")[-1], stage=2, model=f"{d.split('_s')[0]}|official",
                   metric_main=c, value=v) for d, g in pooled.set_index("detector").iterrows()
              for c, v in g[["detected", "pre_onset", "fa_per_30d"]].items()],
             "w3_t2d_supervised", f"horizon={args.horizon};label=[s-6h,e];prob>={PROB};smooth={SMOOTH};folds 2-4")
    with pd.option_context("display.width", 200):
        print("\n", info.to_string(index=False))
        print("\n", pooled[["detector", "detected", "pre_onset", "n_fa", "fa_per_30d"]].to_string(index=False))
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
