# T1 lr selection and T6 window comparison (folds 3–4, seed 0, stride 5)

Run on a separate 2-core CPU machine; selection uses the `val` subset only.

| File | Command |
|---|---|
| lr1e-3_quantile_metrics.csv | `python scripts/w2_t1_stage1_fix.py --folds 3 4 --stride 5 --lr 1e-3` |
| lr1e-3_standard_metrics.csv | `... --folds 3 4 --stride 5 --lr 1e-3 --y-scaler standard` |
| t6_win120_metrics.csv | `... --folds 3 4 --stride 5 --lr 1e-3 --window 120` |

lr 1e-4 reference: best val_loss 0.758 (fold 3), 0.790 (fold 4) from the first W2 run.
