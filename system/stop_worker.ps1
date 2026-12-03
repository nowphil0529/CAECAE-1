# Stops the worker on this laptop.
#   stop_worker.ps1        finish the current job, then stop (take no new job)
#   stop_worker.ps1 -Now   stop now: the running ANSYS job is killed and goes back to the queue for another laptop
param([switch]$Now)
. "$PSScriptRoot\common.ps1"
$P = Get-WorkerPaths
if ($Now) { Set-Content $P.Stop (Get-Date) ; Write-Host 'STOP set: the worker stops within ~15 s.' }
else { Set-Content $P.Pause (Get-Date); Write-Host 'PAUSE set: the worker stops after the current job.' }
