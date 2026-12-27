# W3 overview (generated 2026-12-22 15:09)

Official events unless stated. Range = min–max over seeds. Do not read a single seed as the result (G1).

| Experiment | Status |
|---|---|
| T1 | done 22/12 09:31 |
| T2(b) | done 22/12 09:38 |
| T2(a) 1h | done 22/12 12:55 |
| T2(a) 3h | done 22/12 12:57 |
| T2(a) 6h | done 22/12 12:59 |
| T2(a) 1h exp | done 22/12 12:56 |
| T2(a) 3h exp | done 22/12 12:58 |
| T2(a) 6h exp | done 22/12 13:00 |
| T2(c) 3h | done 22/12 13:02 |
| T2(d) 1h | done 22/12 13:04 |
| T2(d) 3h | done 22/12 13:05 |
| T2(d) 6h | done 22/12 13:07 |
| T7 det 1h | done 22/12 13:08 |
| T7 det 3h | done 22/12 13:09 |
| T7 det 6h | done 22/12 13:09 |
| T6 | done 22/12 13:09 |
| T7 | done 22/12 13:08 |
| T6 TCN | done 22/12 14:56 |
| Protocols | done 22/12 13:24 |

## T1: Duty rule and LPS baselines after frozen-data fix

`python scripts/w3_t1_rerun_t4.py` → `results/w3_e8h/t1/t4_summary.csv`

Status: done 22/12 09:31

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

`python scripts/w3_t2b_cycle_detectors.py` → `results/w3_e8h/t2b/t2b_summary.csv`

Status: done 22/12 09:38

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

`python scripts/w3_t2a_residual_detectors.py --horizon 1h` → `results/w3_e8h/t2a/t2a_summary_1h.csv`

Status: done 22/12 12:55

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 4 | 4 | 2.67 (2–3) | 116 (40–194) | 24.25 (8.36–40.55) |
| ECOD_res1h | 3 | 4 | 1.67 (1–2) | 0.33 (0–1) | 79 (23–119) | 16.51 (4.81–24.87) |
| IForest_res1h | 3 | 4 | 3.33 (3–4) | 1.33 (1–2) | 48.33 (47–50) | 10.1 (9.82–10.45) |
| LOF_res1h | 3 | 4 | 1.33 (0–2) | 0 | 57.33 (14–132) | 11.98 (2.93–27.59) |
| PCA_res1h | 3 | 4 | 2.67 (2–3) | 1.67 (1–2) | 15.33 (3–23) | 3.21 (0.63–4.81) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 3 | 3 | 2.67 (2–3) | 27.33 (9–63) | 8.02 (2.64–18.49) |
| ECOD_res1h | 3 | 3 | 0.67 (0–1) | 0.33 (0–1) | 0.33 (0–1) | 0.1 (0–0.29) |
| IForest_res1h | 3 | 3 | 2.33 (2–3) | 1.33 (1–2) | 0.67 (0–1) | 0.19 (0–0.29) |
| LOF_res1h | 3 | 3 | 0.67 (0–1) | 0 | 4.33 (0–13) | 1.27 (0–3.82) |
| PCA_res1h | 3 | 3 | 2 | 1.67 (1–2) | 0 | 0 |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 16 | 10 (9–11) | 5.33 (3–7) | 116 (40–194) | 24.25 (8.36–40.55) |
| ECOD_res1h | 3 | 16 | 3 (2–4) | 0.67 (0–2) | 79 (23–119) | 16.51 (4.81–24.87) |
| IForest_res1h | 3 | 16 | 8.33 (7–10) | 1.67 (1–3) | 48.33 (47–50) | 10.1 (9.82–10.45) |
| LOF_res1h | 3 | 16 | 4 (2–5) | 0.33 (0–1) | 57.33 (14–132) | 11.98 (2.93–27.59) |
| PCA_res1h | 3 | 16 | 7.67 (7–9) | 1.67 (1–2) | 15.33 (3–23) | 3.21 (0.63–4.81) |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(a) 3h: Detectors on stage-1 residuals, horizon 3h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 3h` → `results/w3_e8h/t2a/t2a_summary_3h.csv`

Status: done 22/12 12:57

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 4 | 4 | 3 | 64 (24–103) | 13.38 (5.02–21.53) |
| ECOD_res3h | 3 | 4 | 3 | 1.33 (1–2) | 105.67 (66–174) | 22.08 (13.79–36.37) |
| IForest_res3h | 3 | 4 | 4 | 2 | 49.33 (48–50) | 10.31 (10.03–10.45) |
| LOF_res3h | 3 | 4 | 2.33 (2–3) | 0.67 (0–1) | 60 (51–70) | 12.54 (10.66–14.63) |
| PCA_res3h | 3 | 4 | 4 | 3 | 90.67 (51–123) | 18.95 (10.66–25.71) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 3 | 3 | 3 | 16.67 (10–22) | 4.89 (2.94–6.46) |
| ECOD_res3h | 3 | 3 | 2 | 1.33 (1–2) | 2.33 (1–3) | 0.68 (0.29–0.88) |
| IForest_res3h | 3 | 3 | 3 | 2 | 1.33 (1–2) | 0.39 (0.29–0.59) |
| LOF_res3h | 3 | 3 | 1.33 (1–2) | 0.67 (0–1) | 18 (13–24) | 5.29 (3.82–7.05) |
| PCA_res3h | 3 | 3 | 3 | 3 | 62.33 (28–98) | 18.3 (8.22–28.77) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 16 | 10 | 4.67 (4–5) | 64 (24–103) | 13.38 (5.02–21.53) |
| ECOD_res3h | 3 | 16 | 9 | 3.33 (3–4) | 105.67 (66–174) | 22.08 (13.79–36.37) |
| IForest_res3h | 3 | 16 | 8.33 (8–9) | 2 | 49.33 (48–50) | 10.31 (10.03–10.45) |
| LOF_res3h | 3 | 16 | 5.33 (5–6) | 2 (1–3) | 60 (51–70) | 12.54 (10.66–14.63) |
| PCA_res3h | 3 | 16 | 10 | 6.33 (6–7) | 90.67 (51–123) | 18.95 (10.66–25.71) |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(a) 6h: Detectors on stage-1 residuals, horizon 6h, fit on own fold

`python scripts/w3_t2a_residual_detectors.py --horizon 6h` → `results/w3_e8h/t2a/t2a_summary_6h.csv`

Status: done 22/12 12:59

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 4 | 4 | 2.67 (2–3) | 74.67 (19–153) | 15.61 (3.97–31.98) |
| ECOD_res6h | 3 | 4 | 3.33 (3–4) | 0.67 (0–2) | 78.67 (21–173) | 16.44 (4.39–36.16) |
| IForest_res6h | 3 | 4 | 3 (1–4) | 1.33 (0–2) | 54 (45–63) | 11.29 (9.4–13.17) |
| LOF_res6h | 3 | 4 | 1.67 (1–3) | 0.67 (0–2) | 58 (26–119) | 12.12 (5.43–24.87) |
| PCA_res6h | 3 | 4 | 4 | 2 | 38 (23–48) | 7.94 (4.81–10.03) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 3 | 3 | 2.67 (2–3) | 21.67 (9–37) | 6.36 (2.64–10.86) |
| ECOD_res6h | 3 | 3 | 2.67 (2–3) | 0.67 (0–2) | 6 (2–8) | 1.76 (0.59–2.35) |
| IForest_res6h | 3 | 3 | 2 (0–3) | 1.33 (0–2) | 2 (0–3) | 0.59 (0–0.88) |
| LOF_res6h | 3 | 3 | 0.67 (0–2) | 0.67 (0–2) | 12 (4–26) | 3.52 (1.17–7.63) |
| PCA_res6h | 3 | 3 | 3 | 2 | 13.33 (6–22) | 3.91 (1.76–6.46) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 16 | 8.33 (8–9) | 3 | 74.67 (19–153) | 15.61 (3.97–31.98) |
| ECOD_res6h | 3 | 16 | 8.67 (8–10) | 1.67 (1–3) | 78.67 (21–173) | 16.44 (4.39–36.16) |
| IForest_res6h | 3 | 16 | 6 (2–8) | 1.33 (0–2) | 54 (45–63) | 11.29 (9.4–13.17) |
| LOF_res6h | 3 | 16 | 4 (2–6) | 1.67 (0–4) | 58 (26–119) | 12.12 (5.43–24.87) |
| PCA_res6h | 3 | 16 | 9 | 2.33 (2–3) | 38 (23–48) | 7.94 (4.81–10.03) |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(a) 1h exp: As T2(a) 1h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 1h --fit expanding` → `results/w3_e8h/t2a_fitexp/t2a_summary_1h.csv`

Status: done 22/12 12:56

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 4 | 3.33 (2–4) | 2 (0–3) | 92 (30–137) | 19.23 (6.27–28.63) |
| ECOD_res1h | 3 | 4 | 1.33 (1–2) | 0 | 78.67 (23–118) | 16.44 (4.81–24.66) |
| IForest_res1h | 3 | 4 | 1 | 0 | 47.67 (47–49) | 9.96 (9.82–10.24) |
| LOF_res1h | 3 | 4 | 2 (1–3) | 0.33 (0–1) | 53 (14–119) | 11.08 (2.93–24.87) |
| PCA_res1h | 3 | 4 | 3.33 (2–4) | 1 | 17.33 (3–27) | 3.62 (0.63–5.64) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 3 | 2.33 (1–3) | 2 (0–3) | 3.33 (0–6) | 0.98 (0–1.76) |
| ECOD_res1h | 3 | 3 | 0.33 (0–1) | 0 | 0 | 0 |
| IForest_res1h | 3 | 3 | 0 | 0 | 0 | 0 |
| LOF_res1h | 3 | 3 | 1.33 (1–2) | 0.33 (0–1) | 0 | 0 |
| PCA_res1h | 3 | 3 | 2.67 (2–3) | 1 | 2 (0–4) | 0.59 (0–1.17) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res1h | 3 | 16 | 8.33 (5–10) | 3.67 (0–6) | 92 (30–137) | 19.23 (6.27–28.63) |
| ECOD_res1h | 3 | 16 | 2.33 (2–3) | 0 | 78.67 (23–118) | 16.44 (4.81–24.66) |
| IForest_res1h | 3 | 16 | 2 | 0 | 47.67 (47–49) | 9.96 (9.82–10.24) |
| LOF_res1h | 3 | 16 | 4.67 (3–6) | 0.33 (0–1) | 53 (14–119) | 11.08 (2.93–24.87) |
| PCA_res1h | 3 | 16 | 8.33 (5–10) | 1 | 17.33 (3–27) | 3.62 (0.63–5.64) |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(a) 3h exp: As T2(a) 3h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 3h --fit expanding` → `results/w3_e8h/t2a_fitexp/t2a_summary_3h.csv`

Status: done 22/12 12:58

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 4 | 4 | 1.67 (1–3) | 59 (23–103) | 12.33 (4.81–21.53) |
| ECOD_res3h | 3 | 4 | 3.33 (3–4) | 1.67 (0–3) | 105 (65–174) | 21.94 (13.58–36.37) |
| IForest_res3h | 3 | 4 | 4 | 2.33 (2–3) | 50.33 (47–52) | 10.52 (9.82–10.87) |
| LOF_res3h | 3 | 4 | 2.67 (2–4) | 0.33 (0–1) | 55.33 (49–59) | 11.56 (10.24–12.33) |
| PCA_res3h | 3 | 4 | 4 | 1.33 (1–2) | 62.67 (33–94) | 13.1 (6.9–19.65) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 3 | 3 | 1.67 (1–3) | 11.67 (4–22) | 3.42 (1.17–6.46) |
| ECOD_res3h | 3 | 3 | 2.33 (2–3) | 1.67 (0–3) | 1.67 (0–3) | 0.49 (0–0.88) |
| IForest_res3h | 3 | 3 | 3 | 2.33 (2–3) | 2.33 (0–4) | 0.68 (0–1.17) |
| LOF_res3h | 3 | 3 | 1.67 (1–3) | 0.33 (0–1) | 13.33 (3–25) | 3.91 (0.88–7.34) |
| PCA_res3h | 3 | 3 | 3 | 1.33 (1–2) | 34.33 (10–69) | 10.08 (2.94–20.25) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res3h | 3 | 16 | 8.33 (7–10) | 2.67 (1–5) | 59 (23–103) | 12.33 (4.81–21.53) |
| ECOD_res3h | 3 | 16 | 9.33 (9–10) | 3.67 (2–5) | 105 (65–174) | 21.94 (13.58–36.37) |
| IForest_res3h | 3 | 16 | 10 | 4.67 (4–6) | 50.33 (47–52) | 10.52 (9.82–10.87) |
| LOF_res3h | 3 | 16 | 6.67 (6–8) | 1.67 (1–2) | 55.33 (49–59) | 11.56 (10.24–12.33) |
| PCA_res3h | 3 | 16 | 9.33 (8–10) | 2 (1–3) | 62.67 (33–94) | 13.1 (6.9–19.65) |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(a) 6h exp: As T2(a) 6h, fit on validation 1..k pooled

`python scripts/w3_t2a_residual_detectors.py --horizon 6h --fit expanding` → `results/w3_e8h/t2a_fitexp/t2a_summary_6h.csv`

Status: done 22/12 13:00

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 4 | 3.67 (3–4) | 1 (0–2) | 69.33 (12–152) | 14.49 (2.51–31.77) |
| ECOD_res6h | 3 | 4 | 3.67 (3–4) | 1.33 (0–2) | 76.33 (18–173) | 15.95 (3.76–36.16) |
| IForest_res6h | 3 | 4 | 2 (1–4) | 0.67 (0–2) | 53.33 (45–64) | 11.15 (9.4–13.38) |
| LOF_res6h | 3 | 4 | 2.33 (1–4) | 0.33 (0–1) | 78.33 (24–123) | 16.37 (5.02–25.71) |
| PCA_res6h | 3 | 4 | 4 | 1.67 (1–2) | 46 (30–57) | 9.61 (6.27–11.91) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 3 | 2.67 (2–3) | 1 (0–2) | 16.33 (2–29) | 4.79 (0.59–8.51) |
| ECOD_res6h | 3 | 3 | 3 | 1.33 (0–2) | 3.67 (2–5) | 1.08 (0.59–1.47) |
| IForest_res6h | 3 | 3 | 1 (0–3) | 0.67 (0–2) | 1.33 (0–4) | 0.39 (0–1.17) |
| LOF_res6h | 3 | 3 | 1.33 (0–3) | 0.33 (0–1) | 32.33 (2–65) | 9.49 (0.59–19.08) |
| PCA_res6h | 3 | 3 | 3 | 1.67 (1–2) | 21.33 (4–34) | 6.26 (1.17–9.98) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_res6h | 3 | 16 | 6.33 (5–7) | 1.67 (0–3) | 69.33 (12–152) | 14.49 (2.51–31.77) |
| ECOD_res6h | 3 | 16 | 9.67 (9–10) | 2.33 (1–3) | 76.33 (18–173) | 15.95 (3.76–36.16) |
| IForest_res6h | 3 | 16 | 4.67 (2–10) | 1 (0–3) | 53.33 (45–64) | 11.15 (9.4–13.38) |
| LOF_res6h | 3 | 16 | 4.67 (3–8) | 0.67 (0–2) | 78.33 (24–123) | 16.37 (5.02–25.71) |
| PCA_res6h | 3 | 16 | 9.67 (9–10) | 2.33 (1–3) | 46 (30–57) | 9.61 (6.27–11.91) |
| duty60>=0.5 | 1 | 16 | 15 | 1 | 10 | 2.09 |

## T2(c) 3h: Stage-2 hyperparameters tuned on validation

`python scripts/w3_t2c_tune_residual.py --horizon 3h` → `results/w3_e8h/t2c/t2c_summary_3h.csv`

Status: done 22/12 13:02

*As written by the script (pooled over its folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_default | 3 | 4 | 4 | 3 | 64 (24–103) | 13.38 (5.02–21.53) |
| AE_tuned | 3 | 4 | 4 | 3 | 63 (24–103) | 13.17 (5.02–21.53) |
| IForest_default | 3 | 4 | 4 | 2 | 49.33 (48–50) | 10.31 (10.03–10.45) |
| IForest_tuned | 3 | 4 | 4 | 2.67 (2–3) | 52 (48–55) | 10.87 (10.03–11.49) |
| LOF_default | 3 | 4 | 2.33 (2–3) | 0.67 (0–1) | 60 (51–70) | 12.54 (10.66–14.63) |
| LOF_tuned | 3 | 4 | 2.67 (2–4) | 1.33 (0–3) | 61.67 (51–70) | 12.89 (10.66–14.63) |
| PCA_default | 3 | 4 | 4 | 3 | 90.67 (51–123) | 18.95 (10.66–25.71) |
| PCA_tuned | 3 | 4 | 4 | 2.67 (2–3) | 74.67 (50–123) | 15.61 (10.45–25.71) |
| duty60>=0.5 | 1 | 4 | 4 | 1 | 10 | 2.09 |

*Folds 2-4 only (Fold 1 excluded)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| AE_default | 3 | 3 | 3 | 3 | 16.67 (10–22) | 4.89 (2.94–6.46) |
| AE_tuned | 3 | 3 | 3 | 3 | 15.67 (10–22) | 4.6 (2.94–6.46) |
| IForest_default | 3 | 3 | 3 | 2 | 1.33 (1–2) | 0.39 (0.29–0.59) |
| IForest_tuned | 3 | 3 | 3 | 2.67 (2–3) | 4 (1–6) | 1.17 (0.29–1.76) |
| LOF_default | 3 | 3 | 1.33 (1–2) | 0.67 (0–1) | 18 (13–24) | 5.29 (3.82–7.05) |
| LOF_tuned | 3 | 3 | 1.67 (1–3) | 1.33 (0–3) | 19.67 (17–24) | 5.77 (4.99–7.05) |
| PCA_default | 3 | 3 | 3 | 3 | 62.33 (28–98) | 18.3 (8.22–28.77) |
| PCA_tuned | 3 | 3 | 3 | 2.67 (2–3) | 46.33 (13–98) | 13.6 (3.82–28.77) |
| duty60>=0.5 | 1 | 3 | 3 | 1 | 0 | 0 |

## T2(d) 1h: Supervised XGBOD and LightGBM on residuals, horizon 1h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 1h` → `results/w3_e8h/t2d/t2d_summary_1h.csv`

Status: done 22/12 13:04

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

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res1h | 3 | 14 | 4.33 (3–5) | 3.33 (3–4) | 97 (75–112) | 28.47 (22.01–32.87) |
| XGBOD_res1h | 3 | 14 | 5.33 (5–6) | 3.33 (3–4) | 95 (76–109) | 27.88 (22.3–31.99) |

## T2(d) 3h: Supervised XGBOD and LightGBM on residuals, horizon 3h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 3h` → `results/w3_e8h/t2d/t2d_summary_3h.csv`

Status: done 22/12 13:05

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

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res3h | 3 | 14 | 5 (4–6) | 3 (2–4) | 105.67 (79–124) | 31.01 (23.18–36.39) |
| XGBOD_res3h | 3 | 14 | 5.67 (5–6) | 3 | 106.67 (98–118) | 31.3 (28.76–34.63) |

## T2(d) 6h: Supervised XGBOD and LightGBM on residuals, horizon 6h (folds 2-4 only)

`python scripts/w3_t2d_supervised.py --horizon 6h` → `results/w3_e8h/t2d/t2d_summary_6h.csv`

Status: done 22/12 13:07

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

*Sensitivity: all 16 intervals as events, none masked (pooled over the script's folds)*

| Detector | Seeds | Events | Detected | Pre-onset | FA | FA/30 days |
|---|---|---|---|---|---|---|
| LightGBM_res6h | 3 | 14 | 4.67 (4–5) | 2 | 93.67 (87–103) | 27.49 (25.53–30.23) |
| XGBOD_res6h | 3 | 14 | 4.33 (3–5) | 2.33 (1–3) | 107 (96–116) | 31.4 (28.17–34.04) |

## T7 det 1h: Detectors on cycle-feature forecast residuals, horizon 1h

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_e8h/t7/t7_summary_1h.csv`

Status: done 22/12 13:08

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

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_e8h/t7/t7_summary_3h.csv`

Status: done 22/12 13:09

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

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_e8h/t7/t7_summary_6h.csv`

Status: done 22/12 13:09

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

`python scripts/w3_t6_lgbm_dm.py` → `results/w3_e8h/t6_lgbm/t6_summary.csv`

Status: done 22/12 13:09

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

`python scripts/w3_t7_cycle_forecast.py` → `results/w3_e8h/t7/t7_skill_summary.csv`

Status: done 22/12 13:08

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

## T6 TCN: TCN vs CNN-LSTM, stage 1, with Diebold-Mariano

`python scripts/w3_t6_tcn_dm.py` → `results/w3_e8h/t6_tcn_dm/t6_tcn_skill_by_horizon.csv`

Status: done 22/12 14:56

| arch | horizon | mean | std |
|---|---|---|---|
| CNN-LSTM | 1h | 0.226 | 0.205 |
| CNN-LSTM | 3h | 0.232 | 0.182 |
| CNN-LSTM | 6h | 0.258 | 0.166 |
| TCN | 1h | -1.16 | 7.5 |
| TCN | 3h | -0.748 | 6.23 |
| TCN | 6h | -1.02 | 7.23 |

*Diebold-Mariano counts (a vs b; sig_a = a significantly better at 5%, HAC + HLN)*

| horizon | tcn_better | sig_tcn | sig_cnn | sig_tcn_nonoverlap | sig_cnn_nonoverlap | tests |
|---|---|---|---|---|---|---|
| 1h | 57 | 41 | 30 | 35 | 22 | 96 |
| 3h | 48 | 29 | 23 | 22 | 18 | 96 |
| 6h | 50 | 28 | 24 | 14 | 17 | 96 |

## Protocols: Same alerts scored under the thesis, Davari-like and Toribio-like protocols

`python scripts/w3_protocols.py` → `results/w3_e8h/protocols/protocols_by_detector.csv`

Status: done 22/12 13:24

*Mean over seeds. Thesis: official events (detected, timely_2h, FA). Davari-like: 16 intervals, hit = any alert in [s, e] (TP, FP, recall, precision). Toribio-like: per-minute labels (point precision, recall, F1).*

| family | n_seeds | detected | timely_2h | fa_per_30d | TP | FP | recall_davari | precision_davari | precision_point | recall_point | F1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ECOD_cycle | 1 | 1 | 1 | 24 | 9 | 36 | 0.562 | 0.2 | 0.128 | 0.219 | 0.162 |
| ECOD_res1h | 3 | 1.67 | 1.67 | 16.5 | 2.33 | 14.7 | 0.146 | 0.17 | 0.428 | 0.17 | 0.242 |
| IForest_cycle | 5 | 3 | 3 | 18.7 | 10.6 | 26.4 | 0.663 | 0.291 | 0.302 | 0.585 | 0.399 |
| IForest_res1h | 3 | 3.33 | 3.33 | 10.1 | 8 | 7.33 | 0.5 | 0.521 | 0.6 | 0.276 | 0.378 |
| IForest_res3h | 3 | 4 | 4 | 10.3 | 7.33 | 8.33 | 0.459 | 0.468 | 0.632 | 0.338 | 0.44 |
| LPS_inservice_x30 | 1 | 1 | 0 | 1.88 | 3 | 5 | 0.188 | 0.375 | 0.321 | 0.013 | 0.025 |
| duty60>=0.5 | 1 | 4 | 4 | 2.09 | 15 | 1 | 0.938 | 0.938 | 0.702 | 0.961 | 0.811 |
