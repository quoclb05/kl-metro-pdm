"""A6: rerun OLP notebook cell 14 (stage 2, ARFC) on the original .npy files.

Identical to cell 14 except: no Google Drive (.npy read from the Drive zip, md5 printed); unused imports removed, messages in English.
Run from repo root:  python scripts/w1_a6_cell14_repro.py
"""
import numpy as np
import copy
import gc
import time
import datetime
import io
import hashlib
import zipfile
from pathlib import Path
import river
from river import forest, stream, preprocessing
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

# ==========================================================
# 1. LOCAL DATA (replaces Drive mount) & TIME CONFIG
# ==========================================================
ZIP = Path(__file__).resolve().parents[2] / "MetroPT3_Results-20261213T104250Z-1-001.zip"
ZF = zipfile.ZipFile(ZIP)
print(f"river {river.__version__} | numpy {np.__version__} | zip {ZIP.name}")

START_TEST_TIME = datetime.datetime(2020, 6, 29, 7, 11, 0)
SAMPLE_RATE_MIN = 1

def to_time(idx):
    delta_t = datetime.timedelta(minutes=idx * SAMPLE_RATE_MIN)
    return (START_TEST_TIME + delta_t).strftime('%d/%m %H:%M')

def get_blocks(y_array):
    blocks = []
    start = None
    for i, val in enumerate(y_array):
        if val == 1 and start is None: start = i
        elif val == 0 and start is not None:
            blocks.append((start, i - 1)); start = None
    if start is not None: blocks.append((start, len(y_array) - 1))
    return blocks

# ==========================================================
# 2. LOAD DATA & WARM-UP
# ==========================================================
print(f"[{time.strftime('%H:%M:%S')}] --- START V5.25 (1H > 3H > 6H) ---")

def load_npy_safe(filename):
    b = ZF.read("MetroPT3_Results/" + filename)
    print(f"  {filename:22s} md5={hashlib.md5(b).hexdigest()}")
    return np.load(io.BytesIO(b))

try:
    X_train_s2 = load_npy_safe('x_train_stage_2.npy').astype('float32')
    y_train_s2 = load_npy_safe('y_train_stage_2.npy').ravel().astype(int)
    y_true_test = load_npy_safe("y_tag_test.npy").ravel().astype(int)
except Exception as e:
    print(f"Load error: {e}"); raise

# ARFC hyperparameters (hand-picked)
scaler = preprocessing.StandardScaler()
base_arfc = forest.ARFClassifier(
    n_models=100,
    lambda_value=2.5,
    grace_period=40,
    leaf_prediction='mc',
    delta=0.2,
    seed=42
)

print(f"Warm-up on {len(X_train_s2):,} samples...")
for x, y in stream.iter_array(X_train_s2, y_train_s2):
    scaler.learn_one(x)
    base_arfc.learn_one(scaler.transform_one(x), y)

del X_train_s2, y_train_s2; gc.collect()

# ==========================================================
# 3. PREQUENTIAL EVALUATION
# ==========================================================
test_horizons = {
    "At Present (Actual)": "x_actual_1h.npy",
    "1-Hour Advance": "x_pred_1h.npy",
    "3-Hours Advance": "x_pred_3h.npy",
    "6-Hours Advance": "x_pred_6h.npy"
}

results_table = []

for label, file_name in test_horizons.items():
    try:
        X_test = load_npy_safe(file_name).astype('float32')
    except: continue

    model = copy.deepcopy(base_arfc)
    sc = copy.deepcopy(scaler)
    y_test = y_true_test[:len(X_test)]
    y_pred = []

    print("\n" + "="*95)
    print(f" PROCESS HORIZON: {label.upper()} ".center(95, '='))
    print("="*95)

    for x, y in stream.iter_array(X_test, y_test):
        x_s = sc.transform_one(x)
        p = model.predict_one(x_s)
        y_pred.append(p if p is not None else 0)
        sc.learn_one(x); model.learn_one(x_s, int(y))

    y_pred = np.array(y_pred)
    actual_blocks = get_blocks(y_test)
    pred_blocks = get_blocks(y_pred)

    print("\n[1] FAILURE BLOCKS:")
    for i, (as_idx, ae_idx) in enumerate(actual_blocks):
        pred_segment = y_pred[as_idx:ae_idx+1]
        cap_rate = np.sum(pred_segment) / len(pred_segment) if len(pred_segment) > 0 else 0
        p_hits = [p for p in pred_blocks if (p[0] <= ae_idx and p[1] >= as_idx)]
        det_str = f"{to_time(p_hits[0][0])} -> {to_time(p_hits[-1][1])}" if p_hits else "NOT DETECTED"
        print(f"Failure #{i+1} | Actual: {to_time(as_idx)} | Detected: {det_str:<25} | Coverage: {cap_rate:.2%}")

    print("\n[2] FALSE ALARMS:")
    false_alarms = [pb for pb in pred_blocks if not any(pb[0] <= ab[1] and pb[1] >= ab[0] for ab in actual_blocks)]
    if not false_alarms:
        print("  => None.")
    else:
        for fs, fe in false_alarms:
            print(f"     - {to_time(fs)} -> {to_time(fe)} ({fe-fs+1} min)")

    acc = accuracy_score(y_test, y_pred)
    pre = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1_anom = f1_score(y_test, y_pred, zero_division=0)
    f1_macro = f1_score(y_test, y_pred, average='macro')
    cm = confusion_matrix(y_test, y_pred)
    fn = cm.ravel()[2] if cm.size == 4 else 0 # missed samples

    results_table.append([label, acc, pre, rec, f1_anom, f1_macro, fn])
    del X_test, y_test, y_pred; gc.collect()

# ==========================================================
# 4. FINAL REPORT
# ==========================================================
print("\n" + "="*115)
print(f"{'Horizon Prediction':<20} | {'Acc':<7} | {'Prec':<7} | {'Rec':<7} | {'F1-Anom':<8} | {'Macro F1':<10} | {'Miss(FN)'}")
print("-" * 115)
for r in results_table:
    print(f"{r[0]:<20} | {r[1]:.4f} | {r[2]:.4f} | {r[3]:.4f} | {r[4]:.4f} | {r[5]:.4f} | {r[6]:<6}")
print("="*115)
