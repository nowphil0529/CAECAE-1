# Review and repair jobs.
#   review.ps1                      list review / failed jobs and paused groups
#   review.ps1 -Approve id1,id2     review -> done
#   review.ps1 -ApproveAll          every review job -> done
#   review.ps1 -Requeue id          failed (or review) -> queue, attempts kept, failure count reset
#   review.ps1 -Unpause group       resume a group paused after two failures in a row
#   review.ps1 -Cancel id           delete a job from queue or failed (results already committed stay)
param([string[]]$Approve = @(), [switch]$ApproveAll, [string[]]$Requeue = @(), [string[]]$Unpause = @(), [string[]]$Cancel = @())
. "$PSScriptRoot\common.ps1"
# with "powershell -File", "a,b" arrives as one string: split on commas
function Split-Ids([string[]]$L) { @($L | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ }) }
$Approve = Split-Ids $Approve; $Requeue = Split-Ids $Requeue; $Unpause = Split-Ids $Unpause; $Cancel = Split-Ids $Cancel
if (-not (Assert-Git)) { Write-Host 'git not found'; exit 1 }
$env:GCM_INTERACTIVE = 'auto'
$P = Get-WorkerPaths
$script:LogFile = Join-Path $P.Logs 'review.log'
$me = (Read-JsonFile $P.Config).name

if (-not ($Approve.Count -or $ApproveAll -or $Requeue.Count -or $Unpause.Count -or $Cancel.Count)) {
    Invoke-Git $P.Queue @('pull', '-q', 'origin', $script:QueueBranch) | Out-Null
    foreach ($s in 'review', 'failed') {
        Write-Host "== $s" -ForegroundColor Cyan
        foreach ($f in Get-ChildItem (Join-Path $P.Queue "jobs\$s") -Filter *.json -ErrorAction SilentlyContinue) {
            $j = Read-JsonFile $f.FullName; $a = @(Get-Prop $j 'attempts' @())[-1]
            Write-Host ("  {0}  ({1}, {2}, {3}) {4}" -f $j.id, $a.result, $a.worker, $a.ansys, $a.error)
        }
    }
    Write-Host '== paused groups' -ForegroundColor Cyan
    Get-ChildItem (Join-Path $P.Queue 'jobs\groups') -Filter *.json -ErrorAction SilentlyContinue |
        ForEach-Object { Read-JsonFile $_.FullName } | Where-Object { $_.paused } | ForEach-Object { Write-Host "  $($_.name)" }
    exit 0
}

Invoke-QueueTransaction {
    $done = @()
    $ids = if ($ApproveAll) { @(Get-ChildItem (Join-Path $P.Queue 'jobs\review') -Filter *.json | ForEach-Object BaseName) } else { $Approve }
    foreach ($id in $ids) {
        $f = Join-Path $P.Queue "jobs\review\$id.json"
        if (-not (Test-Path $f)) { Write-Host "  $id not in review"; continue }
        $j = Read-JsonFile $f; Set-Prop $j 'approved' ([pscustomobject]@{ by = $me; at = (Get-NowIso) })
        Write-JsonFile (Join-Path $P.Queue "jobs\done\$id.json") $j; Remove-Item $f; $done += "approve $id"
    }
    foreach ($id in $Requeue) {
        $src = @('failed', 'review') | ForEach-Object { Join-Path $P.Queue "jobs\$_\$id.json" } | Where-Object { Test-Path $_ } | Select-Object -First 1
        if (-not $src) { Write-Host "  $id not in failed/review"; continue }
        $j = Read-JsonFile $src
        $att = @(Get-Prop $j 'attempts' @()) | ForEach-Object { if ($_.result -in @('failed', 'timeout', 'abandoned')) { $_.result = "$($_.result) (reset)" }; $_ }
        Set-Prop $j 'attempts' @($att)
        Write-JsonFile (Join-Path $P.Queue "jobs\queue\$id.json") $j; Remove-Item $src; $done += "requeue $id"
    }
    foreach ($id in $Cancel) {
        $src = @('queue', 'failed') | ForEach-Object { Join-Path $P.Queue "jobs\$_\$id.json" } | Where-Object { Test-Path $_ } | Select-Object -First 1
        if (-not $src) { Write-Host "  $id not in queue/failed (a running job cannot be cancelled here)"; continue }
        Remove-Item $src; $done += "cancel $id"
    }
    foreach ($g in $Unpause) {
        $f = Join-Path $P.Queue "jobs\groups\$g.json"
        if (-not (Test-Path $f)) { Write-Host "  group $g unknown"; continue }
        $o = Read-JsonFile $f; $o.paused = $false; $o.consecutive_failures = 0; Write-JsonFile $f $o; $done += "unpause $g"
    }
    if (-not $done.Count) { return $null }
    "Review by ${me}: $($done -join ', ')"
} | ForEach-Object { if ($_) { Write-Host $_ -ForegroundColor Green } }
