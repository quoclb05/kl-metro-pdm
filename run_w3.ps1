# Reproduce all week-3 results from a clean checkout (G2 Q3). Stage 1 is long: use -SkipStage1 to skip it.
param([switch]$SkipStage1)
$ErrorActionPreference = "Stop"
$py = ".venv\Scripts\python"
& $py -m pytest tests -q
if ($LASTEXITCODE) { exit 1 }
foreach ($s in "w3_t1_rerun_t4", "w3_t5_run_profiles", "w3_t4_tau_curve", "w3_t2b_cycle_detectors") {
    & $py "scripts/$s.py"
    if ($LASTEXITCODE) { exit 1 }
}
if (-not $SkipStage1) {
    & $py scripts/w2_t1_stage1_fix.py --folds 1 2 3 4 --seeds 0 1 2 --stride 5 --lr 1e-3 --window 120 --epochs 300 --patience 30 --save-val --config w3_t6_stage1_e300p30 --out results/w3/t6
    & $py scripts/w3_t6_convergence.py --patience 30
}
