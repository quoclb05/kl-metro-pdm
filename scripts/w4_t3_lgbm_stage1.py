"""W4 T3: LightGBM stage-1 predictions on validation and test, saved for the stage-2 detectors (G4 3.3).

Same features, targets, windows and hyperparameters as w3_t6_lgbm_dm.py; same npz format as stage 1
(w2_t1_stage1_fix.py --save-val), so w3_t2a_residual_detectors.py can read it through --stage1.
Run from repo root:  python scripts/w4_t3_lgbm_stage1.py --out results/w4/t6_lgbm_pred
"""
import argparse
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.feature_selection import VarianceThreshold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import scripts.w2_t1_stage1_fix as s1  # noqa: E402
from scripts.w3_t6_lgbm_dm import lgbm_features  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import in_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402

SPAN = max(s1.HORIZONS.values())


def fit(X, y, X_va, y_va, seed):
    model = lgb.LGBMRegressor(objective="l1", n_estimators=2000, learning_rate=0.05, num_leaves=31,
                              min_child_samples=50, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                              random_state=seed, verbose=-1)
    return model.fit(X, y, eval_set=[(X_va, y_va)], eval_metric="l1",
                     callbacks=[lgb.early_stopping(50, verbose=False)])


def run_fold(m, healthy, k, r, args, out):
    idx, w = m.index, s1.WIN - 1
    pos = lambda t: int(idx.searchsorted(t))  # noqa: E731
    tr, va, te = (pos(r.train_start), pos(r.val_start)), (pos(r.val_start), pos(r.train_end)), \
        (pos(r.test_start), min(pos(r.test_end) + 1, len(idx)))
    cand = [c for c in m.columns if c != "Reservoirs"]
    fit_rows = m.iloc[tr[0]:tr[1]][healthy[tr[0]:tr[1]]].dropna()
    keep = VarianceThreshold(s1.VAR_MIN).fit(fit_rows[cand]).get_support()
    feats = [c for c, ok in zip(cand, keep) if ok]
    targets = [c for c in s1.TARGETS if c in feats]

    y = m[targets].to_numpy("float32")
    nan_row = m[feats].isna().to_numpy().any(1) | np.isnan(y).any(1)
    i_tr = s1.window_starts(nan_row | ~healthy, len(m), *tr, None)[::args.stride]
    i_va = s1.window_starts(nan_row | ~healthy, len(m), *va, None)[::args.stride]
    parts = {p: s1.window_starts(nan_row, len(m), *b, None) for p, b in (("val", va), ("test", te))}
    F = lgbm_features(m, feats, targets)
    print(f"[{time.strftime('%H:%M:%S')}] fold {k}: {F.shape[1]} inputs, train {len(i_tr)} val {len(i_va)} "
          f"test {len(parts['test'])}")

    rows = []
    for seed in args.seeds:
        store = {p: dict(t=idx[i + w].as_unit("ns").asi8,
                         healthy=np.array([healthy[a:a + s1.WIN + SPAN].all() for a in i]))
                 for p, i in parts.items()}
        for hname in args.horizons:
            h = s1.HORIZONS[hname]
            models = [fit(F[i_tr + w], y[i_tr + w + h, j], F[i_va + w], y[i_va + w + h, j], seed)
                      for j in range(len(targets))]
            for p, i in parts.items():
                store[p][f"pred_{hname}"] = np.column_stack([md.predict(F[i + w]) for md in models]).astype("float32")
                store[p][f"true_{hname}"] = y[i + w + h]
            ok = store["test"]["healthy"]
            mae = np.abs(store["test"][f"pred_{hname}"] - store["test"][f"true_{hname}"])[ok].mean(0)
            mae_p = np.abs(y[parts["test"] + w] - store["test"][f"true_{hname}"])[ok].mean(0)
            rows += [dict(fold=k, seed=seed, horizon=hname, variable=c, mae=a, mae_persist=b, skill_mae=1 - a / b,
                          trees=md.best_iteration_) for c, a, b, md in zip(targets, mae, mae_p, models)]
        for p, z in store.items():
            np.savez_compressed(out / f"fold{k}_seed{seed}_{p}_pred.npz", targets=np.array(targets), **z)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--horizons", nargs="+", choices=list(s1.HORIZONS), default=["3h"])
    ap.add_argument("--window", type=int, default=120)
    ap.add_argument("--stride", type=int, default=5)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    s1.WIN = args.window
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; choose another --out")
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(s1.RAW)
    m = s1.minute_table(raw[~in_intervals(raw.index, find_frozen(raw))])
    healthy = s1.healthy_mask(m.index)
    folds = load_folds()
    rows = []
    for k in args.folds:
        rows += run_fold(m, healthy, k, folds.loc[k], args, out)
    met = pd.DataFrame(rows)
    met.to_csv(out / "lgbm_metrics.csv", index=False)
    log_runs([dict(fold=f, seed=s, stage=1, model="LightGBM", metric_main=f"skill_MAE_vs_persist_{h}",
                   value=round(g.skill_mae.mean(), 4)) for (f, s, h), g in met.groupby(["fold", "seed", "horizon"])],
             "w4_t3_lgbm_stage1", f"window={args.window};stride={args.stride};early_stop=val;saved_val_test_pred")
    print(met.pivot_table(index="variable", columns=["horizon", "fold"], values="skill_mae").round(3).to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
