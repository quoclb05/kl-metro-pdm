"""W3 T6: LightGBM stage-1 baseline vs CNN-LSTM, with Diebold-Mariano tests (G3 2.5, T6).

Same minute table, frozen-data removal, healthy-only training, per-fold feature selection and window
rules as stage 1 (w2_t1_stage1_fix.py, window 120 min, train stride 5, test stride 1). LightGBM sees the
last-minute features (incl. 120-min rolling mean/std/fft) plus target lags; one L1 model per target and
horizon, early stopping on the fold's validation. Test rows are the CNN-LSTM test rows (checked by time).
DM loss = absolute error, on healthy test windows; HAC (Newey-West, lag H) + HLN factor, and a
non-overlapping version (one point every H minutes). d = |e_A| - |e_B| > 0 means B is better.
Run from repo root:  python scripts/w3_t6_lgbm_dm.py
"""
import argparse
import warnings
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.feature_selection import VarianceThreshold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.paths import W3  # noqa: E402
import scripts.w2_t1_stage1_fix as s1  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.dm import dm_hac, dm_nonoverlap  # noqa: E402
from src.eval.events import in_intervals  # noqa: E402
from src.log import log_runs  # noqa: E402

T6 = W3 / "t6"
warnings.filterwarnings("ignore", message="The argument .eval_set. is deprecated")
LAGS = (10, 30, 60)


def to_time(t):
    t = np.asarray(t)
    return pd.to_datetime(t, unit="ns" if t.max() > 1e17 else "us")


def lgbm_features(m, feats, targets):
    lag = {f"{c}_lag{L}": m[c].shift(L) for c in targets for L in (*LAGS, s1.WIN - 1)}
    roll = {f"{c}_mean{w}": m[c].rolling(w, min_periods=w).mean() for c in targets for w in (10, 30)}
    return pd.concat([m[feats], pd.DataFrame(lag), pd.DataFrame(roll)], axis=1).to_numpy("float32")


def fit_predict(F, raw_y, i_tr, i_va, i_te, h, j):
    w = s1.WIN - 1
    model = lgb.LGBMRegressor(objective="l1", n_estimators=2000, learning_rate=0.05, num_leaves=31,
                              min_child_samples=50, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                              random_state=0, verbose=-1)
    model.fit(F[i_tr + w], raw_y[i_tr + w + h, j], eval_set=[(F[i_va + w], raw_y[i_va + w + h, j])],
              eval_metric="l1", callbacks=[lgb.early_stopping(50, verbose=False)])
    return model.predict(F[i_te + w]), model.best_iteration_


def run_fold(m, healthy, k, r, args):
    idx = m.index
    pos = lambda t: int(idx.searchsorted(t))  # noqa: E731
    tr, va, te = (pos(r.train_start), pos(r.val_start)), (pos(r.val_start), pos(r.train_end)), \
        (pos(r.test_start), min(pos(r.test_end) + 1, len(idx)))
    cand = [c for c in m.columns if c != "Reservoirs"]
    fit_rows = m.iloc[tr[0]:tr[1]][healthy[tr[0]:tr[1]]].dropna()
    sel = VarianceThreshold(s1.VAR_MIN).fit(fit_rows[cand])
    feats = [c for c, keep in zip(cand, sel.get_support()) if keep]
    targets = [c for c in s1.TARGETS if c in feats]

    raw_y = m[targets].to_numpy("float32")
    nan_row = m[feats].isna().to_numpy().any(1) | np.isnan(raw_y).any(1)
    i_tr = s1.window_starts(nan_row | ~healthy, len(m), *tr, None)[::args.stride]
    i_va = s1.window_starts(nan_row | ~healthy, len(m), *va, None)[::args.stride]
    i_te = s1.window_starts(nan_row, len(m), *te, None)
    F = lgbm_features(m, feats, targets)
    t_te = idx[i_te + s1.WIN - 1]
    print(f"  fold {k}: {F.shape[1]} inputs, train {len(i_tr)} val {len(i_va)} test {len(i_te)}")

    seeds = sorted(int(p.stem.split("_seed")[1].split("_")[0]) for p in T6.glob(f"fold{k}_seed*_test_pred.npz"))
    cnn = {s: np.load(T6 / f"fold{k}_seed{s}_test_pred.npz") for s in seeds}
    metrics, dms = [], []
    for hname, h in s1.HORIZONS.items():
        for j, c in enumerate(targets):
            p_lgb, n_iter = fit_predict(F, raw_y, i_tr, i_va, i_te, h, j)
            truth = raw_y[i_te + s1.WIN - 1 + h, j]
            persist = raw_y[i_te + s1.WIN - 1, j]
            for s, z in cnn.items():
                zt = pd.Series(np.arange(len(z["t"])), index=to_time(z["t"]))
                hit = zt.reindex(t_te)
                ok = hit.notna().to_numpy()
                jj = list(z["targets"]).index(c)
                p_cnn = np.full(len(t_te), np.nan)
                p_cnn[ok] = z[f"pred_{hname}"][hit[ok].astype(int), jj]
                hl = np.zeros(len(t_te), dtype=bool)
                hl[ok] = z["healthy"][hit[ok].astype(int)]
                sub = hl & ok
                e = {"CNN-LSTM": np.abs(p_cnn - truth)[sub], "LightGBM": np.abs(p_lgb - truth)[sub],
                     "persistence": np.abs(persist - truth)[sub]}
                metrics.append(dict(fold=k, seed=s, horizon=hname, variable=c, n=int(sub.sum()),
                                    matched=round(ok.mean(), 4), lgbm_trees=n_iter,
                                    **{f"mae_{n}": v.mean() for n, v in e.items()}))
                for a, b in (("CNN-LSTM", "LightGBM"), ("CNN-LSTM", "persistence"), ("LightGBM", "persistence")):
                    if a == "LightGBM" and s != seeds[0]:
                        continue  # LightGBM vs persistence does not depend on the CNN seed
                    d = e[a] - e[b]
                    st, p, n = dm_hac(d, h)
                    st2, p2, n2 = dm_nonoverlap(d, h)
                    dms.append(dict(fold=k, seed=s, horizon=hname, variable=c, a=a, b=b, mean_d=d.mean(),
                                    dm_hac=st, p_hac=p, n=n, dm_nonoverlap=st2, p_nonoverlap=p2, n_nonoverlap=n2))
        print(f"    {hname} done")
    return metrics, dms


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--window", type=int, default=120)
    ap.add_argument("--stride", type=int, default=5)
    ap.add_argument("--out", default=str(W3 / "t6_lgbm"))
    args = ap.parse_args()
    s1.WIN = args.window
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    raw = load_metropt3(s1.RAW)
    m = s1.minute_table(raw[~in_intervals(raw.index, find_frozen(raw))])
    healthy = s1.healthy_mask(m.index)
    folds = load_folds()
    metrics, dms = [], []
    for k in args.folds:
        mt, dm = run_fold(m, healthy, k, folds.loc[k], args)
        metrics += mt
        dms += dm
        pd.DataFrame(metrics).to_csv(out / "t6_lgbm_metrics.csv", index=False)
        pd.DataFrame(dms).to_csv(out / "t6_dm.csv", index=False)

    mt, dm = pd.DataFrame(metrics), pd.DataFrame(dms)
    per = mt.groupby(["fold", "horizon", "variable"]).agg(
        mae_lgbm=("mae_LightGBM", "first"), mae_cnn=("mae_CNN-LSTM", "mean"), mae_cnn_sd=("mae_CNN-LSTM", "std"),
        mae_persist=("mae_persistence", "first")).reset_index()
    per["skill_lgbm"] = 1 - per.mae_lgbm / per.mae_persist
    per["skill_cnn"] = 1 - per.mae_cnn / per.mae_persist
    summ = per.groupby(["horizon", "variable"])[["mae_lgbm", "mae_cnn", "mae_cnn_sd", "mae_persist",
                                                  "skill_lgbm", "skill_cnn"]].mean().round(4)
    b_better = dm.mean_d > 0
    sig = (dm.assign(b_better=b_better, sig_a=(dm.p_hac < 0.05) & ~b_better, sig_b=(dm.p_hac < 0.05) & b_better,
                     sig_a_nonoverlap=(dm.p_nonoverlap < 0.05) & ~b_better,
                     sig_b_nonoverlap=(dm.p_nonoverlap < 0.05) & b_better)
           .groupby(["a", "b", "horizon"])[["b_better", "sig_a", "sig_b", "sig_a_nonoverlap", "sig_b_nonoverlap"]]
           .agg(["sum", "size"]))
    sig = sig.xs("sum", axis=1, level=1).assign(tests=sig[("b_better", "size")])
    summ.to_csv(out / "t6_summary.csv")
    sig.to_csv(out / "t6_dm_counts.csv")
    log_runs([dict(fold=f, seed=0, stage=1, model="LightGBM", metric_main=f"skill_MAE_vs_persist_{h}",
                   value=round(g.skill_lgbm.mean(), 4)) for (f, h), g in per.groupby(["fold", "horizon"])],
             "w3_t6_lgbm", f"window={args.window};stride={args.stride};lags={LAGS};objective=l1;early_stop=val")
    with pd.option_context("display.width", 220, "display.max_rows", 100):
        print("\n", summ.to_string())
        print("\n", sig.to_string())
    print(f"Saved -> {out}")


if __name__ == "__main__":
    main()
