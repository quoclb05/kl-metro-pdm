# Week-3 remaining experiments in one go (about 30-60 min on a laptop CPU; stage 1 is not retrained).
# A failing step is logged and skipped; the overview always runs at the end. Full log: results/w3/run_night_log.txt
# Writes into results/w3. Already run on 21/12; to rerun everything use run_w3.ps1 (separate output folder).
if (Test-Path results/w3/t2d) { Write-Host "results/w3 already holds these results; use run_w3.ps1 instead." -ForegroundColor Red; exit 1 }
$py = ".venv\Scripts\python"
$failed = @()
New-Item -ItemType Directory -Force results/w3 | Out-Null
Start-Transcript -Path results/w3/run_night_log.txt -Append | Out-Null

function Step($name, [string[]]$cmd) {
    Write-Host "`n=== $(Get-Date -Format HH:mm:ss) $name ===" -ForegroundColor Cyan
    & $py @cmd
    if ($LASTEXITCODE) { $script:failed += $name; Write-Host "FAILED: $name" -ForegroundColor Red }
}

Step "install xgboost" @("-m", "pip", "install", "xgboost==3.2.0")
Step "pytest" @("-m", "pytest", "tests", "-q")
foreach ($h in "1h", "6h") {
    Step "t2a_$h" @("scripts/w3_t2a_residual_detectors.py", "--horizon", $h)
    Step "t2a_${h}_exp" @("scripts/w3_t2a_residual_detectors.py", "--horizon", $h, "--fit", "expanding")
}
foreach ($h in "1h", "3h", "6h") {
    Step "t2d_$h" @("scripts/w3_t2d_supervised.py", "--horizon", $h)
}
Step "t7_cycle_forecast" @("scripts/w3_t7_cycle_forecast.py")
Step "t6_lgbm_dm" @("scripts/w3_t6_lgbm_dm.py")
Step "overview" @("scripts/w3_overview.py")

if ($failed) { Write-Host "`nFailed steps: $($failed -join ', ')" -ForegroundColor Red }
else { Write-Host "`nAll steps done." -ForegroundColor Green }
Stop-Transcript | Out-Null
