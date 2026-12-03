# Opens the worker in its own minimized PowerShell window (so a GitHub login prompt can appear if ever needed).
#   powershell -ExecutionPolicy Bypass -File start_worker.ps1
. "$PSScriptRoot\common.ps1"
$P = Get-WorkerPaths
if (-not (Test-Path $P.Config)) { Write-Host 'Run setup_check.ps1 first.'; exit 1 }
$w = Join-Path $P.Repo 'system\worker.ps1'
if (-not (Test-Path $w)) { $w = Join-Path $PSScriptRoot 'worker.ps1' }
Start-Process powershell -WindowStyle Minimized -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$w`"")
Write-Host "Worker started (minimized window). Log: $($P.Logs)"
Write-Host 'Stop after the current job: stop_worker.ps1     Stop now (job goes back to the queue): stop_worker.ps1 -Now'
