# Reproduce all week-3 results from a clean checkout (G2 Q3). Commit first so every log row has a clean hash.
# Stage 1 is long (about 6-7 h: CNN-LSTM windows 120 and 60, TCN): use -SkipStage1 to skip it.
# A failing step is logged and skipped; the overview at the end always runs, so the report frame stays complete.
param([switch]$SkipStage1, [string]$Out = "results/w3_e8h")
# All scripts write under $Out (env W3_RESULTS), so earlier results in results/w3 are never overwritten.
if ((Test-Path $Out) -and (Get-ChildItem $Out -Recurse -File | Select-Object -First 1)) {
    Write-Host "$Out already has files; pick a new -Out folder." -ForegroundColor Red; exit 1
}
$env:W3_RESULTS = $Out
$py = ".venv\Scripts\python"
$failed = @()
New-Item -ItemType Directory -Force $Out | Out-Null
Start-Transcript -Path "$Out/run_w3_log.txt" -Append | Out-Null

function Step($name, [string[]]$cmd) {
    Write-Host "`n=== $(Get-Date -Format HH:mm:ss) $name ===" -ForegroundColor Cyan
    & $py @cmd
    if ($LASTEXITCODE) { $script:failed += $name; Write-Host "FAILED: $name" -ForegroundColor Red }
}

Step "pytest" @("-m", "pytest", "tests", "-q")
foreach ($s in "w3_t1_rerun_t4", "w3_t5_run_profiles", "w3_t4_tau_curve", "w3_t2b_cycle_detectors") {
    Step $s @("scripts/$s.py")
}
if (-not $SkipStage1) {
    Step "stage1" @("scripts/w2_t1_stage1_fix.py", "--folds", "1", "2", "3", "4", "--seeds", "0", "1", "2", "--stride", "5",
                    "--lr", "1e-3", "--window", "120", "--epochs", "300", "--patience", "30", "--save-val",
                    "--config", "w3_t6_stage1_e300p30", "--out", "$Out/t6")
    Step "t6_convergence" @("scripts/w3_t6_convergence.py", "--patience", "30")
    Step "stage1_w60" @("scripts/w2_t1_stage1_fix.py", "--folds", "1", "2", "3", "4", "--seeds", "0", "1", "2", "--stride", "5",
                        "--lr", "1e-3", "--window", "60", "--epochs", "300", "--patience", "30",
                        "--config", "w3_t6_stage1_w60_e300p30", "--out", "$Out/t6_w60")
    Step "stage1_tcn" @("scripts/w2_t1_stage1_fix.py", "--folds", "1", "2", "3", "4", "--seeds", "0", "1", "2", "--stride", "5",
                        "--lr", "1e-3", "--window", "120", "--epochs", "300", "--patience", "30", "--arch", "tcn",
                        "--config", "w3_t6_stage1_tcn_e300p30", "--out", "$Out/t6_tcn")
}
foreach ($h in "1h", "3h", "6h") {
    Step "t2a_$h" @("scripts/w3_t2a_residual_detectors.py", "--horizon", $h)
    Step "t2a_${h}_exp" @("scripts/w3_t2a_residual_detectors.py", "--horizon", $h, "--fit", "expanding")
}
Step "t2c_3h" @("scripts/w3_t2c_tune_residual.py", "--horizon", "3h")
foreach ($h in "1h", "3h", "6h") { Step "t2d_$h" @("scripts/w3_t2d_supervised.py", "--horizon", $h) }
Step "protocols" @("scripts/w3_protocols.py")
Step "t7_cycle_forecast" @("scripts/w3_t7_cycle_forecast.py")
Step "t6_lgbm_dm" @("scripts/w3_t6_lgbm_dm.py")
if (-not $SkipStage1) { Step "t6_tcn_dm" @("scripts/w3_t6_tcn_dm.py") }
Step "overview" @("scripts/w3_overview.py")

if ($failed) { Write-Host "`nFailed steps: $($failed -join ', ')" -ForegroundColor Red }
else { Write-Host "`nAll steps done." -ForegroundColor Green }
Stop-Transcript | Out-Null
if ($failed) { exit 1 }
