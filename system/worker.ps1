# CAECAE-1 worker: takes jobs from the queue branch, runs them, checks the results, commits them, repeats.
#
#   powershell -ExecutionPolicy Bypass -File worker.ps1            run until PAUSE / STOP (start_worker.ps1 opens it
#                                                                    in its own minimized window)
#   powershell -ExecutionPolicy Bypass -File worker.ps1 -Once      take at most one job, then exit (testing)
#
# Needs setup_check.ps1 first (worker.json, repo and queue clones under $CAE_WORKER_HOME, default C:\cfdwork\cae-worker).
# Job file format: docs/WORKER_GUIDE.md.
param([switch]$Once, [int]$MaxIdlePolls = 0)
. "$PSScriptRoot\common.ps1"

$P = Get-WorkerPaths
$cfg = Read-JsonFile $P.Config
if (-not $cfg) { Write-Host "no $($P.Config): run setup_check.ps1 first"; exit 1 }
if (-not (Assert-Git)) { Write-Host 'git not found'; exit 1 }
$env:GCM_INTERACTIVE = 'auto'
$Me = $cfg.name
New-Item -ItemType Directory -Force $P.Logs, $P.Work | Out-Null
$script:LogFile = Join-Path $P.Logs ("worker_{0:yyyyMMdd}.log" -f (Get-Date))

# one worker per home
if (Test-Path $P.Lock) {
    $old = (Get-Content $P.Lock -ErrorAction SilentlyContinue | Select-Object -First 1)
    if ($old -and (Get-Process -Id ([int]$old) -ErrorAction SilentlyContinue)) { Write-Log "another worker is running (pid $old); exit"; exit 1 }
}
Set-Content -Path $P.Lock -Value $PID
Remove-Item $P.Pause, $P.Stop -ErrorAction SilentlyContinue

# environment for the job scripts
if ($cfg.ascii_temp) {
    New-Item -ItemType Directory -Force $cfg.ascii_temp | Out-Null
    $env:TEMP = $cfg.ascii_temp; $env:TMP = $cfg.ascii_temp
}
$env:CAE_WORKER = $Me
$env:CAE_ANSYS_ROOT = "$($cfg.ansys_root)"
$env:CAE_ANSYS_CODE = "$($cfg.ansys_code)"
$env:CAE_ANSYS_NAME = "$($cfg.ansys_name)"
$env:CAE_CORES = "$($cfg.cores)"

# ---------------------------------------------------------------- queue helpers (run inside a transaction)
function Get-JobFiles([string]$State) {
    @(Get-ChildItem (Join-Path $P.Queue "jobs\$State") -Filter *.json -ErrorAction SilentlyContinue)
}

function Move-JobFile($Job, [string]$From, [string]$To) {
    Write-JsonFile (Join-Path $P.Queue "jobs\$To\$($Job.id).json") $Job
    Remove-Item (Join-Path $P.Queue "jobs\$From\$($Job.id).json") -ErrorAction SilentlyContinue
}

function Get-Group([string]$Name) {
    $g = Read-JsonFile (Join-Path $P.Queue "jobs\groups\$Name.json")
    if (-not $g) { $g = [pscustomobject]@{ name = $Name; ansys = $null; consecutive_failures = 0; paused = $false } }
    return $g
}
function Save-Group($G) { Write-JsonFile (Join-Path $P.Queue "jobs\groups\$($G.name).json") $G }

function Update-Registration([string]$State, [string]$JobId) {
    $f = Join-Path $P.Queue "workers\$Me.json"
    $r = Read-JsonFile $f
    if (-not $r) { $r = [pscustomobject]@{ name = $Me } }
    Set-Prop $r 'state' $State; Set-Prop $r 'job' $JobId; Set-Prop $r 'last_seen' (Get-NowIso)
    Set-Prop $r 'ansys' @($cfg.ansys_name); Set-Prop $r 'computer' $env:COMPUTERNAME
    Write-JsonFile $f $r
}

function Format-Local([string]$iso) {
    if (-not $iso) { return '' }
    return (ConvertFrom-Iso $iso).ToLocalTime().ToString('MM-dd HH:mm')
}

function Update-StatusPage {
    $now = Get-Date
    $L = New-Object System.Collections.ArrayList
    [void]$L.Add('# Queue status'); [void]$L.Add('')
    [void]$L.Add("Updated $($now.ToString('yyyy-MM-dd HH:mm')) by $Me (times are local)."); [void]$L.Add('')
    [void]$L.Add('| queue | running | review | done | failed |'); [void]$L.Add('|---|---|---|---|---|')
    [void]$L.Add('| ' + ((($script:States) | ForEach-Object { @(Get-JobFiles $_).Count }) -join ' | ') + ' |'); [void]$L.Add('')
    [void]$L.Add('## Running'); [void]$L.Add('')
    [void]$L.Add('| job | worker | ANSYS | started | last heartbeat |'); [void]$L.Add('|---|---|---|---|---|')
    foreach ($f in Get-JobFiles 'running') {
        $j = Read-JsonFile $f.FullName
        [void]$L.Add("| $($j.id) | $($j.claim.worker) | $($j.claim.ansys) | $(Format-Local $j.claim.started) | $(Format-Local $j.claim.heartbeat) |")
    }
    [void]$L.Add(''); [void]$L.Add('## Workers'); [void]$L.Add('')
    [void]$L.Add('| worker | ANSYS | state | job | last seen |'); [void]$L.Add('|---|---|---|---|---|')
    foreach ($f in @(Get-ChildItem (Join-Path $P.Queue 'workers') -Filter *.json -ErrorAction SilentlyContinue)) {
        $w = Read-JsonFile $f.FullName
        $seen = Get-Prop $w 'last_seen' ''
        $state = Get-Prop $w 'state' ''
        if ($seen -and ($now.ToUniversalTime() - (ConvertFrom-Iso $seen)).TotalMinutes -gt 60 -and $state -ne 'stopped') { $state = "$state (no signal)" }
        [void]$L.Add("| $($w.name) | $((@(Get-Prop $w 'ansys' @())) -join ', ') | $state | $(Get-Prop $w 'job' '') | $(Format-Local $seen) |")
    }
    $fl = @(Get-JobFiles 'failed')
    if ($fl.Count) {
        [void]$L.Add(''); [void]$L.Add('## Failed (needs a person)'); [void]$L.Add('')
        foreach ($f in $fl) {
            $j = Read-JsonFile $f.FullName
            $last = @(Get-Prop $j 'attempts' @())[-1]
            [void]$L.Add("- $($j.id): $(Get-Prop $last 'error' '')")
        }
    }
    $paused = @(Get-ChildItem (Join-Path $P.Queue 'jobs\groups') -Filter *.json -ErrorAction SilentlyContinue |
        ForEach-Object { Read-JsonFile $_.FullName } | Where-Object { $_.paused })
    if ($paused.Count) {
        [void]$L.Add(''); [void]$L.Add('## Paused groups (2 failures in a row)'); [void]$L.Add('')
        foreach ($g in $paused) { [void]$L.Add("- $($g.name)") }
    }
    Write-Utf8File (Join-Path $P.Queue 'STATUS.md') (($L -join "`n") + "`n")
}

function Add-Attempt($Job, [string]$Result, [string]$Why, [string]$Started) {
    $a = @(Get-Prop $Job 'attempts' @())
    $a += [pscustomobject]@{ worker = $Job.claim.worker; ansys = $Job.claim.ansys; started = $Started; ended = (Get-NowIso); result = $Result; error = $Why }
    Set-Prop $Job 'attempts' $a
}

function Get-FailureCount($Job) {
    @(@(Get-Prop $Job 'attempts' @()) | Where-Object { $_.result -in @('failed', 'timeout', 'abandoned') }).Count
}

# put jobs whose worker stopped sending heartbeats back into the queue
function Reset-StaleJobs {
    $msgs = @()
    foreach ($f in Get-JobFiles 'running') {
        $j = Read-JsonFile $f.FullName
        $hb = ConvertFrom-Iso $j.claim.heartbeat
        $age = ((Get-Date).ToUniversalTime() - $hb).TotalMinutes
        $mineLeft = ($j.claim.worker -eq $Me -and $j.claim.token -ne $script:CurrentToken)   # left over from a crash of this worker
        if ($age -gt $cfg.stale_minutes -or $mineLeft) {
            Add-Attempt $j 'abandoned' ("no heartbeat for {0:N0} min" -f $age) $j.claim.started
            $to = if ((Get-FailureCount $j) -gt (Get-Prop $j 'max_retries' 2)) { 'failed' } else { 'queue' }
            $j.PSObject.Properties.Remove('claim')
            Move-JobFile $j 'running' $to
            $msgs += "$($j.id) -> $to"
        }
    }
    return $msgs
}

# ---------------------------------------------------------------- claim
function Select-Job {
    $finished = @((Get-JobFiles 'done') + (Get-JobFiles 'review') | ForEach-Object { $_.BaseName })
    $foreignAnsys = @(Get-AnsysProcesses).Count -gt 0
    $cands = foreach ($f in Get-JobFiles 'queue') {
        $j = Read-JsonFile $f.FullName
        $deps = @(Get-Prop $j 'depends_on' @())
        if (@($deps | Where-Object { $finished -notcontains $_ }).Count) { continue }
        $needs = Get-Prop $j 'needs' ([pscustomobject]@{})
        if ((Get-Prop $needs 'ram_gb' 0) -gt $cfg.ram_gb) { continue }
        if (Get-Prop $needs 'ansys' $false) {
            if (-not $cfg.ansys_code -or $foreignAnsys) { continue }
            $vers = @(Get-Prop $needs 'ansys_versions' @())
            if ($vers.Count -and $vers -notcontains $cfg.ansys_name) { continue }
        }
        $grp = Get-Prop $j 'group' ''
        if ($grp) {
            $g = Get-Group $grp
            if ($g.paused) { continue }
            if ((Get-Prop $j 'same_version_in_group' $false) -and $g.ansys -and $g.ansys -ne $cfg.ansys_name) { continue }
        }
        [pscustomobject]@{ Job = $j; Pri = [int](Get-Prop $j 'priority' 5) }
    }
    return (@($cands) | Sort-Object Pri, @{ Expression = { $_.Job.id } } | Select-Object -First 1)
}

function Request-Job {
    $script:Claimed = $null
    Invoke-QueueTransaction {
        $script:Claimed = $null
        $stale = @(Reset-StaleJobs)
        $c = Select-Job
        if (-not $c) {
            if ($stale.Count) { Update-StatusPage; return "Requeue stale: $($stale -join ', ')" }
            return $null
        }
        $j = $c.Job
        $tok = [guid]::NewGuid().ToString('N').Substring(0, 12)
        Set-Prop $j 'claim' ([pscustomobject]@{ worker = $Me; ansys = $cfg.ansys_name; token = $tok; started = (Get-NowIso); heartbeat = (Get-NowIso) })
        Move-JobFile $j 'queue' 'running'
        $grp = Get-Prop $j 'group' ''
        if ($grp -and (Get-Prop $j 'same_version_in_group' $false)) {
            $g = Get-Group $grp
            if (-not $g.ansys) { $g.ansys = $cfg.ansys_name; Save-Group $g }
        }
        Update-Registration 'running' $j.id
        Update-StatusPage
        $script:Claimed = $j
        $extra = if ($stale.Count) { " (requeued stale: $($stale -join ', '))" } else { '' }
        "Claim $($j.id) by $Me$extra"
    } | Out-Null
    return $script:Claimed
}

# heartbeat; returns $false if the job is no longer ours (another worker requeued it)
function Send-Heartbeat($JobId, $Token) {
    $script:StillMine = $true
    Invoke-QueueTransaction {
        $f = Join-Path $P.Queue "jobs\running\$JobId.json"
        $j = Read-JsonFile $f
        if (-not $j -or $j.claim.token -ne $Token) { $script:StillMine = $false; return $null }
        $j.claim.heartbeat = Get-NowIso
        Write-JsonFile $f $j
        Update-Registration 'running' $JobId
        "Heartbeat $JobId ($Me)"
    } | Out-Null
    return $script:StillMine
}

# ---------------------------------------------------------------- run one job
function Test-Checks($Job, $Result) {
    $out = @()
    foreach ($c in @(Get-Prop $Job 'checks' @())) {
        $k = $c.key
        $v = Get-Prop $Result $k $null
        $ok = $true; $why = ''
        if ($null -eq $v) { $ok = $false; $why = 'missing' }
        else {
            if ($null -ne (Get-Prop $c 'equals' $null) -and "$v" -ne "$($c.equals)") { $ok = $false; $why = "is $v, expected $($c.equals)" }
            if ($null -ne (Get-Prop $c 'min' $null) -and [double]$v -lt [double]$c.min) { $ok = $false; $why = "$v < min $($c.min)" }
            if ($null -ne (Get-Prop $c 'max' $null) -and [double]$v -gt [double]$c.max) { $ok = $false; $why = "$v > max $($c.max)" }
            if ((Get-Prop $c 'nonzero' $false) -and [double]$v -eq 0) { $ok = $false; $why = 'is 0' }
            if ($null -ne (Get-Prop $c 'target' $null)) {
                $t = [double]$c.target; $tol = [double](Get-Prop $c 'rel_tol' 0.01)
                $dev = if ($t -ne 0) { [math]::Abs(([double]$v - $t) / $t) } else { [math]::Abs([double]$v) }
                if ($dev -gt $tol) { $ok = $false; $why = ("{0} vs target {1}: {2:P2} > {3:P2}" -f $v, $t, $dev, $tol) }
            }
        }
        $out += [pscustomobject]@{ key = $k; value = $v; pass = $ok; note = $why }
    }
    return $out
}

function Save-Results([string]$Src, [string]$Dest, [string]$Message) {
    # pull first so the results land on top of everyone else's
    Invoke-Git $P.Repo @('pull', '-q', '--rebase', 'origin', 'main') | Out-Null
    if (Test-Path $Dest) { Remove-Item -Recurse -Force $Dest }
    New-Item -ItemType Directory -Force $Dest | Out-Null
    $skipped = @()
    foreach ($f in @(Get-ChildItem $Src -Recurse -File)) {
        $rel = $f.FullName.Substring($Src.Length).TrimStart('\')
        if ($f.Length -gt 20MB -or $f.Name -match '^(server_?info|serverinfo)') { $skipped += $rel; continue }
        $t = Join-Path $Dest $rel
        New-Item -ItemType Directory -Force (Split-Path $t) | Out-Null
        Copy-Item $f.FullName $t
    }
    if ($skipped.Count) { Write-Log "  not committed (large or private): $($skipped -join ', ')" }
    $relDest = $Dest.Substring($P.Repo.Length).TrimStart('\')
    Invoke-Git $P.Repo @('add', '--', $relDest) | Out-Null
    $c = Invoke-Git $P.Repo @('commit', '-q', '-m', $Message)
    if ($c.Code -ne 0) { Write-Log "  nothing to commit: $($c.Out)" }
    for ($i = 1; $i -le 10; $i++) {
        $push = Invoke-Git $P.Repo @('push', '-q', 'origin', 'HEAD:main')
        if ($push.Code -eq 0) { return $true }
        Write-Log "  results push failed ($i): $($push.Out)"
        Start-Sleep (5 * $i)
        Invoke-Git $P.Repo @('pull', '-q', '--rebase', 'origin', 'main') | Out-Null
    }
    Write-Log '  results kept as a local commit; they go up with the next successful push'
    return $false
}

function Invoke-Job($Job) {
    $id = $Job.id; $tok = $Job.claim.token; $script:CurrentToken = $tok
    $started = $Job.claim.started
    $work = Join-Path $P.Work $id
    if (Test-Path $work) { Remove-Item -Recurse -Force $work -ErrorAction SilentlyContinue }
    $out = Join-Path $work 'out'
    New-Item -ItemType Directory -Force $out | Out-Null
    Write-JsonFile (Join-Path $work 'job.json') $Job

    $pull = Invoke-Git $P.Repo @('pull', '-q', '--rebase', 'origin', 'main')
    if ($pull.Code -ne 0) { Write-Log "  main pull failed: $($pull.Out)" }
    $commit = (Invoke-Git $P.Repo @('rev-parse', '--short', 'HEAD')).Out.Trim()
    $scriptPath = Join-Path $P.Repo $Job.script
    $needs = Get-Prop $Job 'needs' ([pscustomobject]@{})
    $timeout = [double](Get-Prop $needs 'timeout_minutes' 120)
    $t0 = Get-Date
    $result = 'failed'; $err = ''; $exit = $null; $checks = @()

    if (-not (Test-Path $scriptPath)) {
        $err = "script not found: $($Job.script) (main $commit)"
    } else {
        Write-Log "run $id : $($Job.script) (main $commit, timeout $timeout min)"
        $argList = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$scriptPath`"",
                     '-JobFile', "`"$(Join-Path $work 'job.json')`"", '-OutDir', "`"$out`"", '-WorkDir', "`"$work`"")
        $proc = Start-Process powershell -ArgumentList $argList -PassThru -WindowStyle Hidden `
            -RedirectStandardOutput (Join-Path $work 'stdout.txt') -RedirectStandardError (Join-Path $work 'stderr.txt')
        $null = $proc.Handle   # without this, ExitCode stays empty in Windows PowerShell 5.1
        $lastHb = Get-Date
        $stopped = $false; $lost = $false
        while (-not $proc.HasExited) {
            Start-Sleep 15
            if (Test-Path $P.Stop) { $stopped = $true; break }
            if (((Get-Date) - $t0).TotalMinutes -gt $timeout) { $result = 'timeout'; $err = "timeout after $timeout min"; break }
            if (((Get-Date) - $lastHb).TotalMinutes -ge $cfg.heartbeat_minutes) {
                try { if (-not (Send-Heartbeat $id $tok)) { $lost = $true; break } } catch { Write-Log "  heartbeat failed: $_" }
                $lastHb = Get-Date
            }
        }
        if (-not $proc.HasExited) { & taskkill /T /F /PID $proc.Id 2>&1 | Out-Null }
        Stop-AnsysProcesses -Since $t0
        if ($lost) { Write-Log "  $id was requeued by another worker (no heartbeat seen); dropping this run"; return 'lost' }
        if ($stopped) {
            Write-Log "  STOP: $id goes back to the queue"
            Complete-Job $Job $tok 'stopped' 'stopped by the laptop owner' $started
            return 'stopped'
        }
        if ($result -ne 'timeout') {
            $proc.WaitForExit(); $exit = $proc.ExitCode
            $resFile = Join-Path $out 'result.json'
            if ($exit -ne 0) { $err = "script exit code $exit" }
            elseif (-not (Test-Path $resFile)) { $err = 'result.json not written' }
            elseif ((Get-Item $resFile).LastWriteTime -lt $t0) { $err = 'result.json older than this run' }
            else {
                $missing = @(@(Get-Prop $Job 'outputs' @()) | Where-Object { -not (Test-Path (Join-Path $out $_)) -or (Get-Item (Join-Path $out $_)).LastWriteTime -lt $t0 })
                if ($missing.Count) { $err = "outputs missing or old: $($missing -join ', ')" }
                else {
                    $res = Read-JsonFile $resFile
                    $checks = Test-Checks $Job $res
                    $bad = @($checks | Where-Object { -not $_.pass })
                    if ($bad.Count) { $err = 'checks failed: ' + (($bad | ForEach-Object { "$($_.key) $($_.note)" }) -join '; ') }
                    else { $result = 'passed' }
                }
            }
        }
    }
    $mins = ((Get-Date) - $t0).TotalMinutes
    Write-Log ("  {0}: {1} in {2:N1} min {3}" -f $id, $result, $mins, $err)

    # what goes into the repository: the job's out folder (+ logs and meta)
    foreach ($s in 'stdout.txt', 'stderr.txt') {
        $f = Join-Path $work $s
        if (Test-Path $f) {
            $txt = Get-Content $f -Raw -ErrorAction SilentlyContinue
            if ($txt -and $txt.Length -gt 200000) { $txt = $txt.Substring($txt.Length - 200000) }
            if ($txt) { Write-Utf8File (Join-Path $out "run_$s") $txt }
        }
    }
    $meta = [ordered]@{
        job = $id; worker = $Me; github = $cfg.github; computer = $env:COMPUTERNAME; ansys = $cfg.ansys_name
        main_commit = $commit; started = $started; ended = (Get-NowIso); minutes = [math]::Round($mins, 2)
        exit_code = $exit; result = $result; error = $err; params = (Get-Prop $Job 'params' $null)
        checks = @($checks)
        local_work_dir = $work
    }
    Write-JsonFile (Join-Path $out 'run_meta.json') $meta
    $n = (Get-FailureCount $Job) + 1
    $dest = if ($result -eq 'passed') { Join-Path $P.Repo "results\$id" } else { Join-Path $P.Repo "results\$id\failed_attempt_$n" }
    if ($result -eq 'passed' -and (Test-Path $dest)) {
        # keep earlier failed attempts next to the good result
        Get-ChildItem $dest -Exclude 'failed_attempt_*' | Remove-Item -Recurse -Force
    }
    Save-Results $out $dest ("Result {0}: {1} ({2}, {3})" -f $id, $result, $Me, $cfg.ansys_name) | Out-Null
    Complete-Job $Job $tok $result $err $started
    return $result
}

function Complete-Job($Job, [string]$Token, [string]$Result, [string]$Err, [string]$Started) {
    Invoke-QueueTransaction {
        $f = Join-Path $P.Queue "jobs\running\$($Job.id).json"
        $j = Read-JsonFile $f
        if (-not $j -or $j.claim.token -ne $Token) { Write-Log "  $($Job.id) is no longer ours; state not changed"; return $null }
        Add-Attempt $j $Result $Err $Started
        $grp = Get-Prop $j 'group' ''
        if ($Result -eq 'passed') { $to = 'review' }
        elseif ($Result -eq 'stopped') { $to = 'queue' }
        elseif ((Get-FailureCount $j) -gt (Get-Prop $j 'max_retries' 2)) { $to = 'failed' }
        else { $to = 'queue' }
        if ($grp -and $Result -ne 'stopped') {
            $g = Get-Group $grp
            if ($Result -eq 'passed') { $g.consecutive_failures = 0 }
            else {
                $g.consecutive_failures = [int]$g.consecutive_failures + 1
                if ($g.consecutive_failures -ge 2) { $g.paused = $true }
            }
            Save-Group $g
        }
        $j.PSObject.Properties.Remove('claim')
        Move-JobFile $j 'running' $to
        Update-Registration 'idle' $null
        Update-StatusPage
        "$($Job.id): $Result -> $to ($Me)"
    } | Out-Null
}

# ---------------------------------------------------------------- main loop
Write-Log "worker $Me started (ANSYS $($cfg.ansys_name), home $($P.Home), pid $PID)"
$script:CurrentToken = $null
try { Invoke-QueueTransaction { Update-Registration 'idle' $null; Update-StatusPage; "Worker $Me online" } | Out-Null } catch { Write-Log "register failed: $_" }
$idle = 0; $lastSeen = Get-Date
try {
    while ($true) {
        if (Test-Path $P.Stop) { Write-Log 'STOP file: exit'; break }
        if (Test-Path $P.Pause) { Write-Log 'PAUSE file: exit'; break }
        $job = $null
        try { $job = Request-Job } catch { Write-Log "claim failed: $_" }
        if ($job) {
            $idle = 0
            $r = Invoke-Job $job
            $script:CurrentToken = $null
            if ($r -eq 'stopped') { break }
            if ($Once) { break }
            continue
        }
        $idle++
        if ($Once -or ($MaxIdlePolls -gt 0 -and $idle -ge $MaxIdlePolls)) { Write-Log 'no job; exit'; break }
        if (((Get-Date) - $lastSeen).TotalMinutes -ge 3 * $cfg.heartbeat_minutes) {
            try { Invoke-QueueTransaction { Update-Registration 'idle' $null; "Worker $Me idle" } | Out-Null } catch { }
            $lastSeen = Get-Date
        }
        for ($s = 0; $s -lt $cfg.poll_seconds; $s += 5) {
            if ((Test-Path $P.Stop) -or (Test-Path $P.Pause)) { break }
            Start-Sleep 5
        }
    }
} finally {
    try { Invoke-QueueTransaction { Update-Registration 'stopped' $null; Update-StatusPage; "Worker $Me offline" } | Out-Null } catch { }
    Remove-Item $P.Lock, $P.Pause, $P.Stop -ErrorAction SilentlyContinue
    Write-Log "worker $Me stopped"
}
