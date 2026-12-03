# Test job without ANSYS: waits, then writes result.json. For testing the worker system only.
# params: seconds (wait), fail (true = exit code 1), value (number written to result.json)
param([string]$JobFile, [string]$OutDir, [string]$WorkDir)
$job = [IO.File]::ReadAllText($JobFile) | ConvertFrom-Json
$sec = [int]$job.params.seconds
Write-Output "sleep_job $($job.id): waiting $sec s on $env:CAE_WORKER"
Start-Sleep $sec
if ($job.params.fail) { Write-Output 'failing on purpose'; exit 1 }
$res = [ordered]@{ value = [double]$job.params.value; worker = $env:CAE_WORKER; seconds = $sec }
[IO.File]::WriteAllText((Join-Path $OutDir 'result.json'), (ConvertTo-Json $res), (New-Object Text.UTF8Encoding $false))
exit 0
