"""A7: retrain OLP stage 1 (notebook cell 0) with fixed seeds.

Identical to cell 0 except: local data instead of Drive/gdown, seed fixed per run, outputs per seed,
MAE summary and experiment_log rows added.
Run from repo root:  python scripts/w1_a7_stage1_seeds.py --seeds 0 1 2
"""
import argparse
import datetime
import gc
import subprocess
import time
from pathlib import Path
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import QuantileTransformer
from sklearn.feature_selection import VarianceThreshold
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv1D, LSTM, Dense, Dropout, Input, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
from tensorflow.keras.regularizers import l2

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/raw/metropt3/MetroPT3(AirCompressor).csv"
OUT = ROOT / "results" / "w1" / "a7_stage1"
LOG = ROOT / "experiment_log.csv"

# ==========================================================
# 1. LOAD & RESAMPLE
# ==========================================================
df = pd.read_csv(DATA, usecols=lambda x: x != 'Unnamed: 0')
df['timestamp'] = pd.to_datetime(df['timestamp'])
df.set_index('timestamp', inplace=True)

df['target'] = 0
TABLE_FAILURES = [
    ("2020-04-12 11:50", "2020-04-12 23:30"), ("2020-04-18 00:00", "2020-04-19 01:30"),
    ("2020-04-29 03:20", "2020-04-29 04:00"), ("2020-04-29 22:00", "2020-04-29 22:20"),
    ("2020-05-13 14:00", "2020-05-13 23:59"), ("2020-05-18 05:00", "2020-05-18 05:30"),
    ("2020-05-19 10:10", "2020-05-19 11:00"), ("2020-05-19 22:10", "2020-05-20 20:00"),
    ("2020-05-23 09:50", "2020-05-23 10:10"), ("2020-05-29 23:30", "2020-05-30 06:00"),
    ("2020-06-01 15:00", "2020-06-01 15:40"), ("2020-06-03 10:00", "2020-06-03 11:00"),
    ("2020-06-05 10:00", "2020-06-07 14:30"), ("2020-07-08 17:30", "2020-07-08 19:00"),
    ("2020-07-15 14:30", "2020-07-15 19:00"), ("2020-07-17 04:30", "2020-07-17 05:30")
]
for start, end in TABLE_FAILURES: df.loc[start:end, 'target'] = 1

ANALOG_7 = ['TP2', 'TP3', 'H1', 'DV_pressure', 'Reservoirs', 'Motor_current', 'Oil_temperature']
DIGITAL_8 = ['COMP', 'DV_eletric', 'Towers', 'MPG', 'LPS', 'Pressure_switch', 'Oil_level', 'Caudal_impulses']

df_1min = df.resample('1min').agg({
    **{c: 'mean' for c in ANALOG_7},
    **{c: 'max' for c in DIGITAL_8},
    'target': 'max'
}).ffill().bfill()
del df; gc.collect()

# ==========================================================
# 2. FEATURE ENGINEERING & FILTERING
# ==========================================================
def engineer_and_filter_sota(df):
    df_eng = df.copy()
    w = 60
    CORE_ANALOG = ['TP2', 'TP3', 'H1', 'DV_pressure', 'Motor_current', 'Oil_temperature']
    for col in CORE_ANALOG:
        roll = df_eng[col].rolling(window=w, min_periods=1)
        df_eng[f'{col}_mean'] = roll.mean().astype('float32')
        df_eng[f'{col}_std'] = roll.std().fillna(0).astype('float32')
        df_eng[f'{col}_fft'] = (df_eng[col] - df_eng[f'{col}_mean']).abs().rolling(w).mean().fillna(0).astype('float32')

    X_temp = df_eng.drop(columns=['target', 'Reservoirs'])
    selector = VarianceThreshold(threshold=0.001)
    selector.fit(X_temp)
    var_cols = X_temp.columns[selector.get_support()].tolist()

    corrs = X_temp[var_cols].corrwith(df_eng['target'], method='spearman').abs()
    final_features = corrs[corrs > 0.03].index.tolist()

    CORE_9 = CORE_ANALOG + ['COMP', 'Towers', 'Oil_level']
    for c in CORE_9:
        if c not in final_features: final_features.append(c)

    return df_eng, final_features, CORE_9

print(f"[{time.strftime('%H:%M:%S')}] Feature engineering...")
df_enriched, FEATURES, CORE_9 = engineer_and_filter_sota(df_1min)
print(f"Features ({len(FEATURES)}): {FEATURES}")

# ==========================================================
# 3. SPLIT & QUANTILE TRANSFORMER
# ==========================================================
n = len(df_enriched)
train_df = df_enriched.iloc[:int(n*0.4)].copy()
val_df = df_enriched.iloc[int(n*0.4):int(n*0.7)].copy()
test_df = df_enriched.iloc[int(n*0.7):].copy()

scale_cols = [c for c in FEATURES if any(a in c for a in ANALOG_7)]

scaler = QuantileTransformer(output_distribution='normal', n_quantiles=1000, random_state=42)
scaler.fit(train_df[scale_cols])

def apply_sota_transform(df, scaler, s_cols):
    df_new = df.copy()
    df_new[s_cols] = np.clip(scaler.transform(df[s_cols]), -3, 3)
    for c in DIGITAL_8:
        if c in df_new.columns: df_new[c] = np.clip(df[c], 0, 1)
    return df_new.astype('float32')

train_df = apply_sota_transform(train_df, scaler, scale_cols)
val_df = apply_sota_transform(val_df, scaler, scale_cols)
test_df = apply_sota_transform(test_df, scaler, scale_cols)

# ==========================================================
# 4. TENSORS & CNN-LSTM
# ==========================================================
def fast_sequences(df, feat_list, target_list, window=60):
    feats = df[feat_list].values
    targs = df[target_list].values
    X = np.lib.stride_tricks.sliding_window_view(feats, (window, feats.shape[1])).squeeze()
    limit = len(X) - 360
    y_1h = targs[window + 59: window + 59 + limit]
    y_3h = targs[window + 179: window + 179 + limit]
    y_6h = targs[window + 359: window + 359 + limit]
    return X[:limit].astype('float32'), np.hstack([y_1h, y_3h, y_6h]).astype('float32')

X_train, y_train = fast_sequences(train_df, FEATURES, CORE_9)
X_val, y_val = fast_sequences(val_df, FEATURES, CORE_9)
X_test, y_test = fast_sequences(test_df, FEATURES, CORE_9)


def build_model():
    model = Sequential([
        Input(shape=(X_train.shape[1], X_train.shape[2])),
        Conv1D(64, 3, activation='relu', padding='same', kernel_regularizer=l2(0.001)),
        BatchNormalization(),
        Dropout(0.3),
        LSTM(64, return_sequences=True, kernel_regularizer=l2(0.001)),
        BatchNormalization(),
        Dropout(0.5),
        LSTM(32, kernel_regularizer=l2(0.001)),
        BatchNormalization(),
        Dropout(0.5),
        Dense(64, activation='relu', kernel_regularizer=l2(0.001)),
        Dense(y_train.shape[1], activation='tanh')
    ])
    model.compile(optimizer=tf.keras.optimizers.Adam(0.0001), loss='mae')
    return model


def run(seed):
    tf.keras.utils.set_random_seed(seed)
    out = OUT / f"seed_{seed}"
    out.mkdir(parents=True, exist_ok=True)
    model = build_model()
    print(f"[{time.strftime('%H:%M:%S')}] --- TRAINING seed={seed} ---")
    history = model.fit(X_train, y_train, epochs=100, batch_size=512, validation_data=(X_val, y_val),
                        callbacks=[
                            EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True, verbose=1),
                            ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=5, min_lr=1e-6, verbose=1),
                            ModelCheckpoint(str(out / "best_model_anti_overfit.keras"), save_best_only=True)
                        ])

    # ==========================================================
    # 5. EXPORT FOR STAGE 2
    # ==========================================================
    y_pred_all = model.predict(X_test, batch_size=1024)
    for i in [0, 9, 18]: y_pred_all[:, i+6:i+9] = (y_pred_all[:, i+6:i+9] > 0.5).astype(np.float32)

    horizons = {0: '1h', 9: '3h', 18: '6h'}
    rows = []
    for idx, name in horizons.items():
        np.save(out / f'x_pred_{name}.npy', y_pred_all[:, idx:idx+9])
        np.save(out / f'x_actual_{name}.npy', y_test[:, idx:idx+9])
        mae = np.abs(y_pred_all[:, idx:idx+9] - y_test[:, idx:idx+9]).mean(axis=0)
        rows += [dict(seed=seed, horizon=name, variable=v, mae=m) for v, m in zip(CORE_9, mae)]

    y_tag_test = test_df['target'].values[60 + 59: 60 + 59 + len(y_pred_all)]
    np.save(out / 'y_tag_test.npy', y_tag_test.astype('int8'))

    df_s2_60 = df_enriched.iloc[:int(n*0.6)].copy()
    df_s2_60_scaled = apply_sota_transform(df_s2_60, scaler, scale_cols)
    np.save(out / 'x_train_stage_2.npy', df_s2_60_scaled[CORE_9].values[59:])
    np.save(out / 'y_train_stage_2.npy', df_s2_60_scaled['target'].values[59:].astype('int8'))
    return pd.DataFrame(rows), len(history.history['loss'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    seeds = ap.parse_args().seeds
    print(f"tensorflow {tf.__version__} | GPU: {tf.config.list_physical_devices('GPU')}")
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
    except Exception:
        commit = "unknown"

    results, logs = [], []
    for s in seeds:
        r, epochs = run(s)
        results.append(r)
        for h in ['1h', '3h', '6h']:
            logs.append(dict(date=datetime.date.today(), commit=commit, config="olp_cell0", fold="olp_40_30_30",
                             seed=s, stage=1, model="CNN-LSTM", metric_main=f"MAE_{h}",
                             value=round(r.loc[r.horizon == h, 'mae'].mean(), 4), notes=f"epochs={epochs}"))
        tf.keras.backend.clear_session(); gc.collect()

    res = pd.concat(results)
    res.to_csv(OUT / "mae_by_seed.csv", index=False)
    summary = res.groupby(['horizon', 'variable']).mae.agg(['mean', 'std']).unstack(0).round(4)
    summary.to_csv(OUT / "mae_summary.csv")
    print(summary.to_string())
    pd.DataFrame(logs).to_csv(LOG, mode="a", header=False, index=False)
    print("Saved ->", OUT)


if __name__ == "__main__":
    main()
