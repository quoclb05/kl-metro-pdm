"""W2 T1: stage 1 (CNN-LSTM forecaster) fixed per G2 section 2.4, run per fold.

Fixes vs W1 A7: fold boundaries from configs/folds.yaml; feature selection and scalers fit on each
fold's healthy train data only (no target correlation); healthy-only training (official + unofficial
intervals and a buffer removed); linear output layer; digital aggregation by type; no gap filling;
MAE/RMSE on the original scale vs persistence.
Run from repo root:  python scripts/w2_t1_stage1_fix.py --folds 1 2 3 4 --seeds 0
"""
import argparse
import datetime
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.feature_selection import VarianceThreshold
from sklearn.preprocessing import QuantileTransformer, StandardScaler
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.layers import LSTM, Add, BatchNormalization, Conv1D, Dense, Dropout, Input, Lambda
from tensorflow.keras.models import Model, Sequential
from tensorflow.keras.regularizers import l2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.events import OFFICIAL, UNOFFICIAL  # noqa: E402
from src.data.folds import load_folds  # noqa: E402
from src.data.load import find_frozen, load_metropt3  # noqa: E402
from src.eval.events import in_intervals  # noqa: E402
from src.log import commit as git_commit  # noqa: E402

RAW = ROOT / "data/raw/metropt3/MetroPT3(AirCompressor).csv"
LOG = ROOT / "experiment_log.csv"

ANALOG = ["TP2", "TP3", "H1", "DV_pressure", "Reservoirs", "Motor_current", "Oil_temperature"]
CORE_ANALOG = ["TP2", "TP3", "H1", "DV_pressure", "Motor_current", "Oil_temperature"]
STATE = ["COMP", "DV_eletric", "Towers", "MPG"]      # minute mean = share of time on
FLAGS = ["Pressure_switch", "Oil_level"]            # minute max
COUNT = ["Caudal_impulses"]                         # minute sum
TARGETS = CORE_ANALOG + ["COMP", "Towers"]          # flags are not regression targets
UNITS = {"TP2": "bar", "TP3": "bar", "H1": "bar", "DV_pressure": "bar", "Motor_current": "A",
         "Oil_temperature": "°C", "COMP": "share", "Towers": "share"}
WIN = 60                                          # input window, in samples
HORIZONS = {"1h": 60, "3h": 180, "6h": 360}       # horizons, in samples
STEP = 1                                          # minutes per sample
PRE, POST = pd.Timedelta("6h"), pd.Timedelta("24h")   # buffer around failure intervals
VAR_MIN = 0.001


def minute_table(raw):
    agg = {**{c: "mean" for c in ANALOG + STATE}, **{c: "max" for c in FLAGS}}
    m = raw[list(agg)].resample(f"{STEP}min").agg(agg)
    m["Caudal_impulses"] = raw["Caudal_impulses"].resample(f"{STEP}min").sum(min_count=1)
    for c in CORE_ANALOG:
        r = m[c].rolling(WIN, min_periods=WIN)
        m[f"{c}_mean"] = r.mean()
        m[f"{c}_std"] = r.std()
        m[f"{c}_fft"] = (m[c] - m[f"{c}_mean"]).abs().rolling(WIN, min_periods=WIN).mean()
    return m.astype("float32")


def healthy_mask(index):
    ok = np.ones(len(index), dtype=bool)
    for df in (OFFICIAL, UNOFFICIAL):
        for s, e in zip(df.start, df.end):
            ok &= ~((index >= s - PRE) & (index <= e + POST))
    return ok


def window_starts(bad_row, n, lo, hi, require):
    """Start rows i with input [i, i+WIN) and all horizon targets inside [lo, hi) and not bad."""
    cs = np.r_[0, np.cumsum(bad_row)]
    i = np.arange(lo, hi - WIN - max(HORIZONS.values()) + 1)
    ok = (cs[i + WIN] - cs[i]) == 0
    for h in HORIZONS.values():
        ok &= ~bad_row[i + WIN - 1 + h]
    return i[ok & require[i]] if require is not None else i[ok]


def build_model(n_in, n_feat, n_out, lr):
    model = Sequential([
        Input(shape=(n_in, n_feat)),
        Conv1D(64, 3, activation="relu", padding="same", kernel_regularizer=l2(0.001)),
        BatchNormalization(), Dropout(0.3),
        LSTM(64, return_sequences=True, kernel_regularizer=l2(0.001)),
        BatchNormalization(), Dropout(0.5),
        LSTM(32, kernel_regularizer=l2(0.001)),
        BatchNormalization(), Dropout(0.5),
        Dense(64, activation="relu", kernel_regularizer=l2(0.001)),
        Dense(n_out),
    ])
    model.compile(optimizer=tf.keras.optimizers.Adam(lr), loss="mae")
    return model


def build_tcn(n_in, n_feat, n_out, lr, filters=32, kernel=3, dilations=(1, 2, 4, 8, 16, 32)):
    """Causal dilated residual CNN (TCN); receptive field 1 + 2(k-1)sum(d) = 253 samples."""
    inp = Input(shape=(n_in, n_feat))
    x = Conv1D(filters, 1)(inp)
    for d in dilations:
        y = x
        for _ in range(2):
            y = Conv1D(filters, kernel, padding="causal", dilation_rate=d, activation="relu",
                       kernel_regularizer=l2(0.001))(y)
            y = Dropout(0.2)(BatchNormalization()(y))
        x = Add()([x, y])
    x = Lambda(lambda t: t[:, -1, :])(x)
    x = Dense(64, activation="relu", kernel_regularizer=l2(0.001))(x)
    model = Model(inp, Dense(n_out)(x))
    model.compile(optimizer=tf.keras.optimizers.Adam(lr), loss="mae")
    return model


ARCH = {"cnn_lstm": ("CNN-LSTM", build_model), "tcn": ("TCN", build_tcn)}


def run_fold(m, healthy, fold, r, seeds, args, out):
    idx = m.index
    pos = lambda t: int(idx.searchsorted(t))  # noqa: E731
    tr, va, te = (pos(r.train_start), pos(r.val_start)), (pos(r.val_start), pos(r.train_end)), \
        (pos(r.test_start), min(pos(r.test_end) + 1, len(idx)))

    # Feature selection and scalers: healthy train rows only
    cand = [c for c in m.columns if c not in ("Reservoirs",)]
    fit_rows = m.iloc[tr[0]:tr[1]][healthy[tr[0]:tr[1]]].dropna()
    sel = VarianceThreshold(VAR_MIN).fit(fit_rows[cand])
    feats = [c for c, k in zip(cand, sel.get_support()) if k]
    targets = [c for c in TARGETS if c in feats]
    x_scale = [c for c in feats if any(c.startswith(a) for a in ANALOG)]
    if args.y_scaler == "standard":
        y_scale, y_share = [], targets
    else:
        y_scale = [c for c in targets if c in ANALOG]
        y_share = [c for c in targets if c not in ANALOG] if args.scale_shares else []
    xq = QuantileTransformer(output_distribution="normal", n_quantiles=1000, random_state=0).fit(fit_rows[x_scale])
    yq = QuantileTransformer(output_distribution="normal", n_quantiles=1000,
                             random_state=0).fit(fit_rows[y_scale]) if y_scale else None

    X = m[feats].copy()
    X[x_scale] = xq.transform(X[x_scale])
    X = X.to_numpy("float32")
    Y = m[targets].copy()
    if yq is not None:
        Y[y_scale] = yq.transform(Y[y_scale])
    ys = StandardScaler().fit(fit_rows[y_share]) if y_share else None
    if ys is not None:
        Y[y_share] = ys.transform(Y[y_share])
    Y = Y.to_numpy("float32")
    raw_y = m[targets].to_numpy("float32")

    nan_row = np.isnan(X).any(1) | np.isnan(Y).any(1)
    bad_fit = nan_row | ~healthy
    i_tr = window_starts(bad_fit, len(m), *tr, None)[::args.stride]
    i_va = window_starts(bad_fit, len(m), *va, None)[::args.stride]
    i_te = window_starts(nan_row, len(m), *te, None)
    te_healthy = np.array([healthy[i:i + WIN + max(HORIZONS.values())].all() for i in i_te])

    def tensors(starts):
        xs = np.stack([X[i:i + WIN] for i in starts])
        yy = np.hstack([Y[starts + WIN - 1 + h] for h in HORIZONS.values()])
        return xs, yy

    X_tr, y_tr = tensors(i_tr)
    X_va, y_va = tensors(i_va)
    X_te, _ = tensors(i_te)
    if args.save_val:  # all val windows at stride 1, for stage 2 thresholds (G3 2.5)
        i_vall = window_starts(nan_row, len(m), *va, None)
        X_vall, _ = tensors(i_vall)
        va_healthy = np.array([healthy[i:i + WIN + max(HORIZONS.values())].all() for i in i_vall])
    va_all = np.ones(len(i_va), dtype=bool)
    info = dict(fold=int(fold), features=feats, targets=targets, n_train=len(i_tr), n_val=len(i_va),
                n_test=len(i_te), n_test_healthy=int(te_healthy.sum()), stride=args.stride)
    print(f"[{time.strftime('%H:%M:%S')}] fold {fold}: {len(feats)} features, targets={targets}, "
          f"train={len(i_tr)} val={len(i_va)} test={len(i_te)}")
    (out / f"fold{fold}_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")

    rows = []
    for seed in seeds:
        tf.keras.utils.set_random_seed(seed)
        model = ARCH[args.arch][1](WIN, X_tr.shape[2], y_tr.shape[1], args.lr)
        hist = model.fit(X_tr, y_tr, epochs=args.epochs, batch_size=512, validation_data=(X_va, y_va),
                         verbose=2, callbacks=[
                             EarlyStopping(monitor="val_loss", patience=args.patience, restore_best_weights=True),
                             ReduceLROnPlateau(monitor="val_loss", factor=0.2, patience=5, min_lr=1e-6)])
        store = dict(t=m.index[i_te + WIN - 1].as_unit("ns").asi8, healthy=te_healthy)
        for part, starts, xs, subsets in (
                ("val", i_va, X_va, (("val", va_all),)),
                ("test", i_te, X_te, (("healthy", te_healthy), ("all", np.ones_like(te_healthy))))):
            pred = model.predict(xs, batch_size=1024, verbose=0)
            rows += score(pred, starts, subsets, targets, y_scale, y_share, yq, ys, raw_y, fold, seed,
                          len(hist.history["loss"]), store if part == "test" else None)
        np.savez_compressed(out / f"fold{fold}_seed{seed}_test_pred.npz", targets=np.array(targets), **store)
        (out / f"fold{fold}_seed{seed}_history.json").write_text(
            json.dumps({k: [float(v) for v in vs] for k, vs in hist.history.items()}), encoding="utf-8")
        if args.save_val:
            vstore = dict(t=m.index[i_vall + WIN - 1].as_unit("ns").asi8, healthy=va_healthy)
            pred = model.predict(X_vall, batch_size=1024, verbose=0)
            rows += score(pred, i_vall, (("val_all", np.ones(len(i_vall), dtype=bool)),), targets, y_scale,
                          y_share, yq, ys, raw_y, fold, seed, len(hist.history["loss"]), vstore)
            np.savez_compressed(out / f"fold{fold}_seed{seed}_val_pred.npz", targets=np.array(targets), **vstore)
        tf.keras.backend.clear_session()
    return rows


def score(pred, starts, subsets, targets, y_scale, y_share, yq, ys, raw_y, fold, seed, epochs, store):
    rows, k = [], len(targets)
    for j, (hname, h) in enumerate(HORIZONS.items()):
        p = pd.DataFrame(pred[:, j * k:(j + 1) * k], columns=targets)
        if yq is not None:
            p[y_scale] = yq.inverse_transform(p[y_scale])
        if ys is not None:
            p[y_share] = ys.inverse_transform(p[y_share])
        p = p.to_numpy()
        truth = raw_y[starts + WIN - 1 + h]
        persist = raw_y[starts + WIN - 1]
        if store is not None:
            store[f"pred_{hname}"], store[f"true_{hname}"] = p, truth
        for subset, sel_rows in subsets:
            e, ep = (p - truth)[sel_rows], (persist - truth)[sel_rows]
            for v, c in enumerate(targets):
                mae, mae_p = np.abs(e[:, v]).mean(), np.abs(ep[:, v]).mean()
                rows.append(dict(fold=fold, seed=seed, horizon=hname, variable=c, unit=UNITS[c],
                                 subset=subset, n=int(sel_rows.sum()), mae=mae,
                                 rmse=np.sqrt((e[:, v] ** 2).mean()), mae_persist=mae_p,
                                 rmse_persist=np.sqrt((ep[:, v] ** 2).mean()),
                                 skill_mae=1 - mae / mae_p if mae_p > 0 else np.nan, epochs=epochs))
    return rows


def main():
    global WIN, STEP, HORIZONS
    ap = argparse.ArgumentParser()
    ap.add_argument("--folds", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--stride", type=int, default=1, help="use every n-th train/val window")
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--scale-shares", action="store_true", help="standardise COMP/Towers targets")
    ap.add_argument("--y-scaler", choices=["quantile", "standard"], default="quantile",
                    help="target scaling; standard = linear, invertible without steps")
    ap.add_argument("--window", type=int, default=60, help="input window and rolling-feature length (min)")
    ap.add_argument("--step", type=int, default=1, help="minutes per sample")
    ap.add_argument("--patience", type=int, default=15, help="EarlyStopping patience (epochs)")
    ap.add_argument("--save-val", action="store_true", help="also save predictions on all val windows")
    ap.add_argument("--arch", choices=list(ARCH), default="cnn_lstm", help="stage-1 network")
    ap.add_argument("--config", default="w2_t1_fixed", help="config name for experiment_log.csv")
    ap.add_argument("--out", default=str(ROOT / "results/w2/t1"))
    args = ap.parse_args()
    STEP = args.step
    WIN = args.window // STEP
    HORIZONS = {k: v // STEP for k, v in HORIZONS.items()}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    print(f"tensorflow {tf.__version__} | GPU: {tf.config.list_physical_devices('GPU')} | arch: {args.arch}")

    raw = load_metropt3(RAW)
    frozen = find_frozen(raw)
    m = minute_table(raw[~in_intervals(raw.index, frozen)])  # frozen logger data as gaps (G3 2.3)
    print(f"frozen segments removed: {len(frozen)}")
    healthy = healthy_mask(m.index)
    folds = load_folds()

    old = pd.read_csv(out / "t1_metrics.csv") if (out / "t1_metrics.csv").exists() else pd.DataFrame()
    if len(old):  # rerun of some folds keeps the other folds' rows
        old = old[~(old.fold.isin(args.folds) & old.seed.isin(args.seeds))]
    rows = []
    for f in args.folds:
        rows += run_fold(m, healthy, f, folds.loc[f], args.seeds, args, out)
        res = pd.DataFrame(rows)
        pd.concat([old, res], ignore_index=True).to_csv(out / "t1_metrics.csv", index=False)

    tab = (pd.concat([old, res], ignore_index=True).query("subset == 'healthy'")
           .groupby(["horizon", "variable", "unit"])[["mae", "rmse", "mae_persist", "rmse_persist", "skill_mae"]]
           .mean().round(4))
    tab.to_csv(out / "t1_summary.csv")
    with pd.option_context("display.width", 200):
        print(tab.to_string())

    commit = git_commit()  # '-dirty' when tracked files changed (G1 Appendix C)
    log = (res[res.subset == "healthy"].groupby(["fold", "seed", "horizon"])
           .agg(value=("skill_mae", "mean"), epochs=("epochs", "first")).reset_index())
    pd.DataFrame(dict(date=datetime.date.today(), commit=commit, config=args.config, fold=log.fold,
                      seed=log.seed, stage=1, model=ARCH[args.arch][0], metric_main="skill_MAE_vs_persist_" + log.horizon,
                      value=log.value.round(4), notes="epochs=" + log.epochs.astype(str)
                      + f";stride={args.stride};lr={args.lr};y_scaler={args.y_scaler};window={args.window};step={STEP}"
                      + f";max_epochs={args.epochs};patience={args.patience}"
                      + f";frozen_removed;hw={platform.machine()}/{platform.processor() or 'cpu'}")).to_csv(LOG, mode="a", header=False, index=False)
    print("Saved ->", out)


if __name__ == "__main__":
    main()
