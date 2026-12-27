# W3 overview (generated 2026-12-22 09:29)

Official events unless stated. Range = min–max over seeds. Do not read a single seed as the result (G1).

| Experiment | Status |
|---|---|
| T1 | done 22/12 09:22 |
| T2(b) | done 22/12 09:27 |
| T2(a) 1h | not run |
| T2(a) 3h | not run |
| T2(a) 6h | not run |
| T2(a) 1h exp | not run |
| T2(a) 3h exp | not run |
| T2(a) 6h exp | not run |
| T2(c) 3h | not run |
| T2(d) 1h | not run |
| T2(d) 3h | not run |
| T2(d) 6h | not run |
| T7 det 1h | done 22/12 09:28 |
| T7 det 3h | done 22/12 09:29 |
| T7 det 6h | done 22/12 09:29 |
| T6 | not run |
| T7 | done 22/12 09:28 |

## T1: Duty rule and LPS baselines after frozen-data fix

`python scripts/w3_t1_rerun_t4.py` → `results/w3_all16_test/t1/t4_summary.csv`

Status: done 22/12 09:22

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LPS_inservice_x10 | 1 | 4 | 1 | 0 | 9 | 1.88 |
| LPS_inservice_x30 | 1 | 4 | 1 | 0 | 9 | 1.88 |
| LPS_inservice_x60 | 1 | 4 | 1 | 0 | 8 | 1.67 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LPS_inservice_x10 | 1 | 3 | 1 | 0 | 7 | 2.05 |
| LPS_inservice_x30 | 1 | 3 | 1 | 0 | 7 | 2.05 |
| LPS_inservice_x60 | 1 | 3 | 1 | 0 | 6 | 1.76 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LPS_inservice_x10 | 1 | 16 | 3 | 0 | 9 | 1.88 |
| LPS_inservice_x30 | 1 | 16 | 3 | 0 | 9 | 1.88 |
| LPS_inservice_x60 | 1 | 16 | 2 | 0 | 8 | 1.67 |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(b): Detectors on cycle-level features (no stage 1)

`python scripts/w3_t2b_cycle_detectors.py` → `results/w3_all16_test/t2b/t2b_summary.csv`

Status: done 22/12 09:27

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE | 3 | 4 | 2.67 (2–3) | 1 | 120.67 (87–156) | 25.22 (18.18–32.6) |
| ECOD | 1 | 4 | 1 | 1 | 115 | 24.03 |
| IForest | 5 | 4 | 3 | 1 | 89.4 (80–101) | 18.69 (16.72–21.11) |
| LOF | 3 | 4 | 1 | 0 | 134 | 28.01 |
| PCA | 1 | 4 | 2 | 1 | 58 | 12.12 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE | 3 | 3 | 2.67 (2–3) | 1 | 1 (0–2) | 0.29 (0–0.59) |
| ECOD | 1 | 3 | 1 | 1 | 9 | 2.64 |
| IForest | 5 | 3 | 3 | 1 | 0.4 (0–2) | 0.12 (0–0.59) |
| LOF | 3 | 3 | 1 | 0 | 0 | 0 |
| PCA | 1 | 3 | 2 | 1 | 1 | 0.29 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE | 3 | 16 | 7 (6–8) | 1.67 (1–2) | 120.67 (87–156) | 25.22 (18.18–32.6) |
| ECOD | 1 | 16 | 10 | 3 | 114 | 23.83 |
| IForest | 5 | 16 | 10.6 (10–12) | 1 | 89.4 (80–101) | 18.69 (16.72–21.11) |
| LOF | 3 | 16 | 3.33 (3–4) | 1 | 134 | 28.01 |
| PCA | 1 | 16 | 5 | 2 | 58 | 12.12 |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(a) 1h: Detectors on stage-1 residuals, horizon 1h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 1h` → `results/w3_all16_test/t2a/t2a_summary_1h.csv`

**Status: not run.**

## T2(a) 3h: Detectors on stage-1 residuals, horizon 3h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 3h` → `results/w3_all16_test/t2a/t2a_summary_3h.csv`

**Status: not run.**

## T2(a) 6h: Detectors on stage-1 residuals, horizon 6h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 6h` → `results/w3_all16_test/t2a/t2a_summary_6h.csv`

**Status: not run.**

## T2(a) 1h exp: As T2(a) 1h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 1h --fit expanding` → `results/w3_all16_test/t2a_fitexp/t2a_summary_1h.csv`

**Status: not run.**

## T2(a) 3h exp: As T2(a) 3h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 3h --fit expanding` → `results/w3_all16_test/t2a_fitexp/t2a_summary_3h.csv`

**Status: not run.**

## T2(a) 6h exp: As T2(a) 6h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 6h --fit expanding` → `results/w3_all16_test/t2a_fitexp/t2a_summary_6h.csv`

**Status: not run.**

## T2(c) 3h: Stage-2 hyperparameters tuned on validation

`python scripts/w3_t2c_tune_residual.py --horizon 3h` → `results/w3_all16_test/t2c/t2c_summary_3h.csv`

**Status: not run.**

## T2(d) 1h: Supervised XGBOD and LightGBM on residuals, horizon 1h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 1h` → `results/w3_all16_test/t2d/t2d_summary_1h.csv`

**Status: not run.**

## T2(d) 3h: Supervised XGBOD and LightGBM on residuals, horizon 3h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 3h` → `results/w3_all16_test/t2d/t2d_summary_3h.csv`

**Status: not run.**

## T2(d) 6h: Supervised XGBOD and LightGBM on residuals, horizon 6h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 6h` → `results/w3_all16_test/t2d/t2d_summary_6h.csv`

**Status: not run.**

## T7 det 1h: Detectors on cycle-feature forecast residuals, horizon 1h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_all16_test/t7/t7_summary_1h.csv`

Status: done 22/12 09:28

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc1h | 1 | 4 | 2 | 1 | 134 | 28.01 |
| IForest_cyc1h | 3 | 4 | 1 | 0.67 (0–1) | 57.33 (54–59) | 11.98 (11.29–12.33) |
| PCA_cyc1h | 1 | 4 | 3 | 1 | 127 | 26.54 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc1h | 1 | 3 | 2 | 1 | 10 | 2.94 |
| IForest_cyc1h | 3 | 3 | 1 | 0.67 (0–1) | 2.33 (1–4) | 0.68 (0.29–1.17) |
| PCA_cyc1h | 1 | 3 | 3 | 1 | 11 | 3.23 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc1h | 1 | 16 | 7 | 1 | 134 | 28.01 |
| IForest_cyc1h | 3 | 16 | 2.67 (2–3) | 0.67 (0–1) | 57.33 (54–59) | 11.98 (11.29–12.33) |
| PCA_cyc1h | 1 | 16 | 12 | 3 | 127 | 26.54 |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T7 det 3h: Detectors on cycle-feature forecast residuals, horizon 3h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_all16_test/t7/t7_summary_3h.csv`

Status: done 22/12 09:29

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc3h | 1 | 4 | 3 | 1 | 152 | 31.77 |
| IForest_cyc3h | 3 | 4 | 1.67 (1–2) | 1 | 51.67 (51–53) | 10.8 (10.66–11.08) |
| PCA_cyc3h | 1 | 4 | 3 | 1 | 69 | 14.42 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc3h | 1 | 3 | 3 | 1 | 7 | 2.05 |
| IForest_cyc3h | 3 | 3 | 1.67 (1–2) | 1 | 2.67 (1–4) | 0.78 (0.29–1.17) |
| PCA_cyc3h | 1 | 3 | 3 | 1 | 2 | 0.59 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc3h | 1 | 16 | 6 | 1 | 152 | 31.77 |
| IForest_cyc3h | 3 | 16 | 3.67 (3–4) | 1 | 51.67 (51–53) | 10.8 (10.66–11.08) |
| PCA_cyc3h | 1 | 16 | 12 | 3 | 69 | 14.42 |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T7 det 6h: Detectors on cycle-feature forecast residuals, horizon 6h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_all16_test/t7/t7_summary_6h.csv`

Status: done 22/12 09:29

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc6h | 1 | 4 | 2 | 1 | 130 | 27.17 |
| IForest_cyc6h | 3 | 4 | 1.33 (1–2) | 1 | 64.33 (51–74) | 13.45 (10.66–15.47) |
| PCA_cyc6h | 1 | 4 | 3 | 1 | 103 | 21.53 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc6h | 1 | 3 | 2 | 1 | 7 | 2.05 |
| IForest_cyc6h | 3 | 3 | 1.33 (1–2) | 1 | 4.33 (4–5) | 1.27 (1.17–1.47) |
| PCA_cyc6h | 1 | 3 | 3 | 1 | 11 | 3.23 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc6h | 1 | 16 | 5 | 1 | 130 | 27.17 |
| IForest_cyc6h | 3 | 16 | 4.67 (4–6) | 1 | 64.33 (51–74) | 13.45 (10.66–15.47) |
| PCA_cyc6h | 1 | 16 | 13 | 3 | 102 | 21.32 |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T6: LightGBM vs CNN-LSTM, stage 1, with Diebold-Mariano

`python scripts/w3_t6_lgbm_dm.py` → `results/w3_all16_test/t6_lgbm/t6_summary.csv`

**Status: not run.**

## T7: Forecasting cycle-level features (LightGBM) vs persistence

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_all16_test/t7/t7_skill_summary.csv`

Status: done 22/12 09:28

| feature /  | mae / 1h | mae / 3h | mae / 6h | mae_persist / 1h | mae_persist / 3h | mae_persist / 6h | skill / 1h | skill / 3h | skill / 6h |
|---|---|---|---|---|---|---|---|---|---|
| cycles_h | 0.547 | 0.595 | 0.617 | 0.716 | 0.622 | 0.676 | 0.246 | 0.059 | 0.095 |
| duty30 | 0.038 | 0.04 | 0.04 | 0.04 | 0.044 | 0.045 | 0.094 | 0.112 | 0.131 |
| duty60 | 0.028 | 0.031 | 0.032 | 0.028 | 0.028 | 0.032 | 0.082 | -0.009 | 0.054 |
| fill_min | 0.353 | 0.389 | 0.403 | 0.485 | 0.456 | 0.522 | 0.164 | 0.154 | 0.234 |
| idle_drop | 0.011 | 0.014 | 0.016 | 0.008 | 0.011 | 0.014 | -0.343 | -0.286 | -0.141 |
| idle_min | 1.82 | 2.71 | 3.54 | 1.33 | 1.98 | 2.66 | -0.297 | -0.307 | -0.265 |
| load_run_min | 1.66 | 1.69 | 1.56 | 0.963 | 1.72 | 1.93 | 0.056 | 0.324 | 0.295 |
| oil_trend | 1.95 | 2 | 2.03 | 3.21 | 2.85 | 2.9 | 0.411 | 0.298 | 0.304 |
