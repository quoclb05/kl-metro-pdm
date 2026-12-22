# W3 overview (generated 2026-12-21 23:35)

Official events. Range = min–max over seeds. Do not read a single seed as the result (G1).

| Experiment | Status |
|---|---|
| T1 | done 21/12 16:02 |
| T2(b) | done 21/12 23:02 |
| T2(a) 1h | done 21/12 23:23 |
| T2(a) 3h | done 21/12 22:31 |
| T2(a) 6h | done 21/12 23:25 |
| T2(a) 1h exp | done 21/12 23:24 |
| T2(a) 3h exp | done 21/12 22:57 |
| T2(a) 6h exp | done 21/12 23:27 |
| T2(c) 3h | done 21/12 22:40 |
| T2(d) 1h | done 21/12 23:29 |
| T2(d) 3h | done 21/12 23:31 |
| T2(d) 6h | done 21/12 23:33 |
| T7 det 1h | done 21/12 23:34 |
| T7 det 3h | done 21/12 23:34 |
| T7 det 6h | done 21/12 23:35 |
| T6 | done 21/12 23:35 |
| T7 | done 21/12 23:34 |

## T1: Duty rule and LPS baselines after frozen-data fix

`python scripts/w3_t1_rerun_t4.py` → `results/w3/t1/t4_summary.csv`

Status: done 21/12 16:02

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

## T2(b): Detectors on cycle-level features (no stage 1)

`python scripts/w3_t2b_cycle_detectors.py` → `results/w3/t2b/t2b_summary.csv`

Status: done 21/12 23:02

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

## T2(a) 1h: Detectors on stage-1 residuals, horizon 1h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 1h` → `results/w3/t2a/t2a_summary_1h.csv`

Status: done 21/12 23:23

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 4 | 3.67 (3–4) | 2.33 (1–3) | 103.33 (14–227) | 21.6 (2.93–47.44) |
| ECOD_res1h | 3 | 4 | 1.67 (1–2) | 0.33 (0–1) | 78.67 (23–119) | 16.44 (4.81–24.87) |
| IForest_res1h | 3 | 4 | 3.33 (3–4) | 1.33 (1–2) | 48 (46–51) | 10.03 (9.61–10.66) |
| LOF_res1h | 3 | 4 | 1.33 (0–2) | 0 | 59.33 (14–135) | 12.4 (2.93–28.21) |
| PCA_res1h | 3 | 4 | 2.67 (2–3) | 1.67 (1–2) | 14.67 (3–21) | 3.07 (0.63–4.39) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 3 | 2.67 (2–3) | 2.33 (1–3) | 24 (0–63) | 7.04 (0–18.49) |
| ECOD_res1h | 3 | 3 | 0.67 (0–1) | 0.33 (0–1) | 0.33 (0–1) | 0.1 (0–0.29) |
| IForest_res1h | 3 | 3 | 2.33 (2–3) | 1.33 (1–2) | 0.67 (0–1) | 0.19 (0–0.29) |
| LOF_res1h | 3 | 3 | 0.67 (0–1) | 0 | 4.33 (0–13) | 1.27 (0–3.82) |
| PCA_res1h | 3 | 3 | 2 | 1.67 (1–2) | 0 | 0 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(a) 3h: Detectors on stage-1 residuals, horizon 3h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 3h` → `results/w3/t2a/t2a_summary_3h.csv`

Status: done 21/12 22:31

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 4 | 4 | 3 | 63.33 (13–105) | 13.24 (2.72–21.94) |
| ECOD_res3h | 3 | 4 | 3 | 1.33 (1–2) | 105.67 (66–174) | 22.08 (13.79–36.37) |
| IForest_res3h | 3 | 4 | 4 | 2 | 49 (46–52) | 10.24 (9.61–10.87) |
| LOF_res3h | 3 | 4 | 2.33 (2–3) | 0.67 (0–1) | 60.33 (52–70) | 12.61 (10.87–14.63) |
| PCA_res3h | 3 | 4 | 4 | 3 | 88.67 (51–119) | 18.53 (10.66–24.87) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 3 | 3 | 3 | 14 (2–22) | 4.11 (0.59–6.46) |
| ECOD_res3h | 3 | 3 | 2 | 1.33 (1–2) | 2.33 (1–3) | 0.68 (0.29–0.88) |
| IForest_res3h | 3 | 3 | 3 | 2 | 1.33 (1–2) | 0.39 (0.29–0.59) |
| LOF_res3h | 3 | 3 | 1.33 (1–2) | 0.67 (0–1) | 18 (13–24) | 5.29 (3.82–7.05) |
| PCA_res3h | 3 | 3 | 3 | 3 | 62.33 (28–98) | 18.3 (8.22–28.77) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(a) 6h: Detectors on stage-1 residuals, horizon 6h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 6h` → `results/w3/t2a/t2a_summary_6h.csv`

Status: done 21/12 23:25

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 4 | 3.33 (3–4) | 2.67 (2–3) | 36.33 (13–63) | 7.6 (2.72–13.17) |
| ECOD_res6h | 3 | 4 | 3.33 (3–4) | 0.67 (0–2) | 79 (21–175) | 16.51 (4.39–36.57) |
| IForest_res6h | 3 | 4 | 3 (1–4) | 1.33 (0–2) | 50.33 (45–53) | 10.52 (9.4–11.08) |
| LOF_res6h | 3 | 4 | 1.67 (1–3) | 0.67 (0–2) | 58 (26–119) | 12.12 (5.43–24.87) |
| PCA_res6h | 3 | 4 | 4 | 2 | 38 (23–48) | 7.94 (4.81–10.03) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 3 | 3 | 2.67 (2–3) | 21.33 (9–36) | 6.26 (2.64–10.57) |
| ECOD_res6h | 3 | 3 | 2.67 (2–3) | 0.67 (0–2) | 6 (2–8) | 1.76 (0.59–2.35) |
| IForest_res6h | 3 | 3 | 2 (0–3) | 1.33 (0–2) | 2 (0–3) | 0.59 (0–0.88) |
| LOF_res6h | 3 | 3 | 0.67 (0–2) | 0.67 (0–2) | 12 (4–26) | 3.52 (1.17–7.63) |
| PCA_res6h | 3 | 3 | 3 | 2 | 13.33 (6–22) | 3.91 (1.76–6.46) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(a) 1h exp: As T2(a) 1h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 1h --fit expanding` → `results/w3/t2a_fitexp/t2a_summary_1h.csv`

Status: done 21/12 23:24

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 4 | 3.33 (2–4) | 2 (0–3) | 81.33 (14–168) | 17 (2.93–35.11) |
| ECOD_res1h | 3 | 4 | 1.33 (1–2) | 0 | 78.33 (23–118) | 16.37 (4.81–24.66) |
| IForest_res1h | 3 | 4 | 1 | 0 | 47.33 (46–50) | 9.89 (9.61–10.45) |
| LOF_res1h | 3 | 4 | 2 (1–3) | 0.33 (0–1) | 55 (14–122) | 11.5 (2.93–25.5) |
| PCA_res1h | 3 | 4 | 3.33 (2–4) | 1 | 16.67 (3–25) | 3.48 (0.63–5.22) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 3 | 2.33 (1–3) | 2 (0–3) | 2 (0–4) | 0.59 (0–1.17) |
| ECOD_res1h | 3 | 3 | 0.33 (0–1) | 0 | 0 | 0 |
| IForest_res1h | 3 | 3 | 0 | 0 | 0 | 0 |
| LOF_res1h | 3 | 3 | 1.33 (1–2) | 0.33 (0–1) | 0 | 0 |
| PCA_res1h | 3 | 3 | 2.67 (2–3) | 1 | 2 (0–4) | 0.59 (0–1.17) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(a) 3h exp: As T2(a) 3h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 3h --fit expanding` → `results/w3/t2a_fitexp/t2a_summary_3h.csv`

Status: done 21/12 22:57

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 4 | 3.67 (3–4) | 1.67 (1–3) | 64.33 (19–107) | 13.44 (3.97–22.36) |
| ECOD_res3h | 3 | 4 | 3.33 (3–4) | 1.67 (0–3) | 105 (65–174) | 21.94 (13.58–36.37) |
| IForest_res3h | 3 | 4 | 4 | 2.67 (2–3) | 52.67 (51–54) | 11.01 (10.66–11.29) |
| LOF_res3h | 3 | 4 | 3 (2–4) | 0.33 (0–1) | 55.67 (49–60) | 11.63 (10.24–12.54) |
| PCA_res3h | 3 | 4 | 4 | 1.33 (1–2) | 59.67 (32–89) | 12.47 (6.69–18.6) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 3 | 2.67 (2–3) | 1.67 (1–3) | 15 (8–24) | 4.41 (2.35–7.05) |
| ECOD_res3h | 3 | 3 | 2.33 (2–3) | 1.67 (0–3) | 1.67 (0–3) | 0.49 (0–0.88) |
| IForest_res3h | 3 | 3 | 3 | 2.67 (2–3) | 5 (2–7) | 1.47 (0.59–2.05) |
| LOF_res3h | 3 | 3 | 2 (1–3) | 0.33 (0–1) | 13.33 (3–23) | 3.91 (0.88–6.75) |
| PCA_res3h | 3 | 3 | 3 | 1.33 (1–2) | 33.33 (9–68) | 9.78 (2.64–19.96) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(a) 6h exp: As T2(a) 6h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 6h --fit expanding` → `results/w3/t2a_fitexp/t2a_summary_6h.csv`

Status: done 21/12 23:27

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 4 | 3 (2–4) | 1.33 (1–2) | 32.67 (6–62) | 6.83 (1.25–12.96) |
| ECOD_res6h | 3 | 4 | 3.67 (3–4) | 1.67 (0–3) | 76.67 (18–175) | 16.02 (3.76–36.57) |
| IForest_res6h | 3 | 4 | 2 (1–4) | 1 (0–3) | 49 (47–50) | 10.24 (9.82–10.45) |
| LOF_res6h | 3 | 4 | 2.33 (1–4) | 0.33 (0–1) | 78 (24–122) | 16.3 (5.02–25.5) |
| PCA_res6h | 3 | 4 | 4 | 1.67 (1–2) | 46 (30–57) | 9.61 (6.27–11.91) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 3 | 2.67 (2–3) | 1.33 (1–2) | 17.67 (2–35) | 5.19 (0.59–10.27) |
| ECOD_res6h | 3 | 3 | 3 | 1.67 (0–3) | 3.67 (2–5) | 1.08 (0.59–1.47) |
| IForest_res6h | 3 | 3 | 1 (0–3) | 1 (0–3) | 0.67 (0–2) | 0.2 (0–0.59) |
| LOF_res6h | 3 | 3 | 1.33 (0–3) | 0.33 (0–1) | 32 (2–65) | 9.39 (0.59–19.08) |
| PCA_res6h | 3 | 3 | 3 | 1.67 (1–2) | 21.33 (4–34) | 6.26 (1.17–9.98) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(c) 3h: Stage-2 hyperparameters tuned on validation

`python scripts/w3_t2c_tune_residual.py --horizon 3h` → `results/w3/t2c/t2c_summary_3h.csv`

Status: done 21/12 22:40

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_default | 3 | 4 | 4 | 3 | 63.33 (13–105) | 13.24 (2.72–21.94) |
| AE_tuned | 3 | 4 | 4 | 3 | 62.33 (13–105) | 13.03 (2.72–21.94) |
| IForest_default | 3 | 4 | 4 | 2 | 49 (46–52) | 10.24 (9.61–10.87) |
| IForest_tuned | 3 | 4 | 4 | 2.67 (2–3) | 51.67 (49–54) | 10.8 (10.24–11.29) |
| LOF_default | 3 | 4 | 2.33 (2–3) | 0.67 (0–1) | 60.33 (52–70) | 12.61 (10.87–14.63) |
| LOF_tuned | 3 | 4 | 2.67 (2–4) | 1.33 (0–3) | 62 (52–70) | 12.96 (10.87–14.63) |
| PCA_default | 3 | 4 | 4 | 3 | 88.67 (51–119) | 18.53 (10.66–24.87) |
| PCA_tuned | 3 | 4 | 4 | 2.67 (2–3) | 72.67 (48–119) | 15.19 (10.03–24.87) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_default | 3 | 3 | 3 | 3 | 14 (2–22) | 4.11 (0.59–6.46) |
| AE_tuned | 3 | 3 | 3 | 3 | 13 (2–22) | 3.82 (0.59–6.46) |
| IForest_default | 3 | 3 | 3 | 2 | 1.33 (1–2) | 0.39 (0.29–0.59) |
| IForest_tuned | 3 | 3 | 3 | 2.67 (2–3) | 4 (1–6) | 1.17 (0.29–1.76) |
| LOF_default | 3 | 3 | 1.33 (1–2) | 0.67 (0–1) | 18 (13–24) | 5.29 (3.82–7.05) |
| LOF_tuned | 3 | 3 | 1.67 (1–3) | 1.33 (0–3) | 19.67 (17–24) | 5.77 (4.99–7.05) |
| PCA_default | 3 | 3 | 3 | 3 | 62.33 (28–98) | 18.3 (8.22–28.77) |
| PCA_tuned | 3 | 3 | 3 | 2.67 (2–3) | 46.33 (13–98) | 13.6 (3.82–28.77) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(d) 1h: Supervised XGBOD and LightGBM on residuals, horizon 1h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 1h` → `results/w3/t2d/t2d_summary_1h.csv`

Status: done 21/12 23:29

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res1h | 3 | 3 | 1.33 (1–2) | 1.33 (1–2) | 99.33 (77–115) | 29.15 (22.6–33.75) |
| XGBOD_res1h | 3 | 3 | 1.33 (1–2) | 1.33 (1–2) | 97.67 (78–112) | 28.66 (22.89–32.87) |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res1h | 3 | 3 | 1.33 (1–2) | 1.33 (1–2) | 99.33 (77–115) | 29.16 (22.6–33.76) |
| XGBOD_res1h | 3 | 3 | 1.33 (1–2) | 1.33 (1–2) | 97.67 (78–112) | 28.67 (22.9–32.88) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(d) 3h: Supervised XGBOD and LightGBM on residuals, horizon 3h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 3h` → `results/w3/t2d/t2d_summary_3h.csv`

Status: done 21/12 23:31

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res3h | 3 | 3 | 1.67 (1–2) | 1.67 (1–2) | 106 (79–125) | 31.11 (23.18–36.68) |
| XGBOD_res3h | 3 | 3 | 2.33 (1–3) | 1.67 (1–2) | 107 (98–119) | 31.4 (28.76–34.92) |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res3h | 3 | 3 | 1.67 (1–2) | 1.67 (1–2) | 106 (79–125) | 31.11 (23.19–36.69) |
| XGBOD_res3h | 3 | 3 | 2.33 (1–3) | 1.67 (1–2) | 107 (98–119) | 31.41 (28.77–34.93) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(d) 6h: Supervised XGBOD and LightGBM on residuals, horizon 6h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 6h` → `results/w3/t2d/t2d_summary_6h.csv`

Status: done 21/12 23:33

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res6h | 3 | 3 | 2 | 1.33 (1–2) | 94.67 (88–104) | 27.78 (25.83–30.52) |
| XGBOD_res6h | 3 | 3 | 1.67 (1–2) | 1.67 (1–2) | 107.67 (97–116) | 31.6 (28.47–34.04) |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res6h | 3 | 3 | 2 | 1.33 (1–2) | 94.67 (88–104) | 27.79 (25.83–30.53) |
| XGBOD_res6h | 3 | 3 | 1.67 (1–2) | 1.67 (1–2) | 107.67 (97–116) | 31.6 (28.47–34.05) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T7 det 1h: Detectors on cycle-feature forecast residuals, horizon 1h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3/t7/t7_summary_1h.csv`

Status: done 21/12 23:34

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc1h | 1 | 4 | 2 | 1 | 135 | 28.21 |
| IForest_cyc1h | 3 | 4 | 1 | 1 | 55.67 (53–60) | 11.64 (11.08–12.54) |
| PCA_cyc1h | 1 | 4 | 3 | 1 | 126 | 26.33 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc1h | 1 | 3 | 2 | 1 | 11 | 3.23 |
| IForest_cyc1h | 3 | 3 | 1 | 1 | 2 (1–3) | 0.59 (0.29–0.88) |
| PCA_cyc1h | 1 | 3 | 3 | 1 | 10 | 2.94 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T7 det 3h: Detectors on cycle-feature forecast residuals, horizon 3h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3/t7/t7_summary_3h.csv`

Status: done 21/12 23:34

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc3h | 1 | 4 | 3 | 1 | 166 | 34.69 |
| IForest_cyc3h | 3 | 4 | 1.67 (1–2) | 1 | 59.67 (44–82) | 12.47 (9.2–17.14) |
| PCA_cyc3h | 1 | 4 | 3 | 1 | 69 | 14.42 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc3h | 1 | 3 | 3 | 1 | 7 | 2.05 |
| IForest_cyc3h | 3 | 3 | 1.67 (1–2) | 1 | 2.67 (1–4) | 0.78 (0.29–1.17) |
| PCA_cyc3h | 1 | 3 | 3 | 1 | 2 | 0.59 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T7 det 6h: Detectors on cycle-feature forecast residuals, horizon 6h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3/t7/t7_summary_6h.csv`

Status: done 21/12 23:35

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc6h | 1 | 4 | 2 | 1 | 132 | 27.59 |
| IForest_cyc6h | 3 | 4 | 1.33 (1–2) | 1 | 62.33 (58–68) | 13.03 (12.12–14.21) |
| PCA_cyc6h | 1 | 4 | 3 | 1 | 103 | 21.53 |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| ECOD_cyc6h | 1 | 3 | 2 | 1 | 7 | 2.05 |
| IForest_cyc6h | 3 | 3 | 1.33 (1–2) | 1 | 4.33 (4–5) | 1.27 (1.17–1.47) |
| PCA_cyc6h | 1 | 3 | 3 | 1 | 11 | 3.23 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T6: LightGBM vs CNN-LSTM, stage 1, with Diebold-Mariano

`python scripts/w3_t6_lgbm_dm.py` → `results/w3/t6_lgbm/t6_summary.csv`

Status: done 21/12 23:35

| horizon | variable | mae_lgbm | mae_cnn | mae_cnn_sd | mae_persist | skill_lgbm | skill_cnn |
|---|---|---|---|---|---|---|---|
| 1h | COMP | 0.113 | 0.139 | 0.017 | 0.186 | 0.392 | 0.253 |
| 1h | DV_pressure | 0.016 | 0.016 | 0 | 0.018 | 0.205 | 0.202 |
| 1h | H1 | 1.37 | 1.4 | 0.01 | 2.12 | 0.351 | 0.338 |
| 1h | Motor_current | 1.74 | 1.75 | 0.03 | 2.06 | 0.16 | 0.15 |
| 1h | Oil_temperature | 3.45 | 3.9 | 0.207 | 4.19 | 0.183 | 0.073 |
| 1h | TP2 | 1.02 | 1.02 | 0 | 1.7 | 0.397 | 0.397 |
| 1h | TP3 | 0.468 | 0.496 | 0.006 | 0.643 | 0.271 | 0.227 |
| 1h | Towers | 0.057 | 0.084 | 0.013 | 0.1 | 0.434 | 0.168 |
| 3h | COMP | 0.114 | 0.14 | 0.01 | 0.186 | 0.391 | 0.25 |
| 3h | DV_pressure | 0.017 | 0.017 | 0 | 0.02 | 0.249 | 0.246 |
| 3h | H1 | 1.4 | 1.4 | 0.006 | 2.13 | 0.343 | 0.341 |
| 3h | Motor_current | 1.77 | 1.76 | 0.011 | 2.07 | 0.146 | 0.152 |
| 3h | Oil_temperature | 4.04 | 4.16 | 0.201 | 4.41 | 0.093 | 0.065 |
| 3h | TP2 | 1.03 | 1.03 | 0 | 1.7 | 0.397 | 0.397 |
| 3h | TP3 | 0.496 | 0.498 | 0.008 | 0.656 | 0.244 | 0.241 |
| 3h | Towers | 0.057 | 0.084 | 0.014 | 0.099 | 0.426 | 0.159 |
| 6h | COMP | 0.115 | 0.138 | 0.013 | 0.191 | 0.399 | 0.276 |
| 6h | DV_pressure | 0.018 | 0.018 | 0 | 0.024 | 0.285 | 0.282 |
| 6h | H1 | 1.41 | 1.41 | 0.003 | 2.21 | 0.356 | 0.358 |
| 6h | Motor_current | 1.86 | 1.75 | 0.007 | 2.22 | 0.155 | 0.193 |
| 6h | Oil_temperature | 4.44 | 4.36 | 0.158 | 4.85 | 0.077 | 0.092 |
| 6h | TP2 | 1.02 | 1.02 | 0 | 1.73 | 0.409 | 0.409 |
| 6h | TP3 | 0.501 | 0.5 | 0.002 | 0.691 | 0.266 | 0.267 |
| 6h | Towers | 0.057 | 0.083 | 0.016 | 0.101 | 0.434 | 0.183 |

*Diebold-Mariano counts (a vs b; sig_a = a significantly better at 5%, HAC + HLN)*

| a | b | horizon | b_better | sig_a | sig_b | sig_a_nonoverlap | sig_b_nonoverlap | tests |
|---|---|---|---|---|---|---|---|---|
| CNN-LSTM | LightGBM | 1h | 82 | 9 | 72 | 4 | 54 | 96 |
| CNN-LSTM | LightGBM | 3h | 61 | 16 | 43 | 4 | 38 | 96 |
| CNN-LSTM | LightGBM | 6h | 64 | 9 | 34 | 5 | 23 | 96 |
| CNN-LSTM | persistence | 1h | 11 | 82 | 9 | 56 | 4 | 96 |
| CNN-LSTM | persistence | 3h | 10 | 78 | 4 | 44 | 1 | 96 |
| CNN-LSTM | persistence | 6h | 6 | 77 | 3 | 25 | 1 | 96 |
| LightGBM | persistence | 1h | 1 | 29 | 1 | 19 | 0 | 32 |
| LightGBM | persistence | 3h | 2 | 28 | 0 | 17 | 0 | 32 |
| LightGBM | persistence | 6h | 2 | 28 | 0 | 13 | 0 | 32 |

## T7: Forecasting cycle-level features (LightGBM) vs persistence

`python scripts/w3_t7_cycle_forecast.py` → `results/w3/t7/t7_skill_summary.csv`

Status: done 21/12 23:34

| feature /  | mae / 1h | mae / 3h | mae / 6h | mae_persist / 1h | mae_persist / 3h | mae_persist / 6h | skill / 1h | skill / 3h | skill / 6h |
|---|---|---|---|---|---|---|---|---|---|
| cycles_h | 0.547 | 0.595 | 0.617 | 0.716 | 0.622 | 0.676 | 0.246 | 0.059 | 0.095 |
| duty30 | 0.038 | 0.04 | 0.04 | 0.04 | 0.044 | 0.045 | 0.094 | 0.112 | 0.131 |
| duty60 | 0.028 | 0.031 | 0.032 | 0.028 | 0.028 | 0.032 | 0.082 | -0.009 | 0.054 |
| fill_min | 0.353 | 0.389 | 0.403 | 0.485 | 0.456 | 0.522 | 0.164 | 0.154 | 0.234 |
| idle_drop | 0.011 | 0.014 | 0.016 | 0.008 | 0.011 | 0.014 | -0.343 | -0.286 | -0.141 |
| idle_min | 1.82 | 2.71 | 3.54 | 1.33 | 1.98 | 2.66 | -0.298 | -0.307 | -0.265 |
| load_run_min | 1.66 | 1.69 | 1.56 | 0.963 | 1.72 | 1.93 | 0.056 | 0.324 | 0.295 |
| oil_trend | 1.95 | 2 | 2.03 | 3.21 | 2.85 | 2.9 | 0.411 | 0.298 | 0.304 |
