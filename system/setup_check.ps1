# CAECAE-1 worker system: laptop check and worker install.
#
#   powershell -ExecutionPolicy Bypass -File setup_check.ps1            check only, then install the worker if no FAIL
#   powershell -ExecutionPolicy Bypass -File setup_check.ps1 -Fix       also apply the safe fixes (asks nothing else)
#   powershell -ExecutionPolicy Bypass -File setup_check.ps1 -NoInstall check only
#
# Run it in a normal PowerShell window (GitHub login may open a browser).
# -Fix changes: creates C:\cfdwork\tmp, sets Mechanical language to en-us (backup kept), sets sleep/hibernate on AC
# power to "never". Nothing else on the system is changed.
# Install: clones the repository into $CAE_WORKER_HOME (default C:\cfdwork\cae-worker)\repo and the queue branch into
# ...\queue, sets the git author of those clones to the GitHub account, picks the worker name and registers it.
param([switch]$Fix, [switch]$NoInstall, [string]$Name = '')
. "$PSScriptRoot\common.ps1"

$results = New-Object System.Collections.ArrayList
function Add-Check([string]$Item, [string]$State, [string]$Detail, [string]$Hint = '') {
    [void]$results.Add([pscustomobject]@{ Item = $Item; State = $State; Detail = $Detail; Hint = $Hint })
    $c = @{ OK = 'Green'; WARN = 'Yellow'; FAIL = 'Red'; FIXED = 'Cyan'; INFO = 'Gray' }[$State]
    Write-Host ('[{0,-5}] {1}: {2}' -f $State, $Item, $Detail) -ForegroundColor $c
    if ($Hint -and $State -ne 'OK') { Write-Host "        -> $Hint" -ForegroundColor $c }
}

Write-Host "CAECAE-1 laptop check  ($env:COMPUTERNAME, $(Get-Date -Format 'yyyy-MM-dd HH:mm'))`n"

# 1. git
$gh = $null
if (Assert-Git) {
    Add-Check 'Git' 'OK' ((& git --version) -join '')
} else {
    Add-Check 'Git' 'FAIL' 'git not found' 'Install Git for Windows (https://git-scm.com), then run this again'
}

# 2. GitHub login and repository access
if (Assert-Git) {
    $env:GCM_INTERACTIVE = 'auto'
    try {
        $cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
        $tok = ($cred | Where-Object { $_ -like 'password=*' }) -replace '^password=', ''
        if (-not $tok) { throw 'no credential' }
        $hdr = @{ Authorization = "token $tok"; Accept = 'application/vnd.github+json'; 'User-Agent' = 'caecae-worker-setup' }
        $gh = Invoke-RestMethod -Uri 'https://api.github.com/user' -Headers $hdr
        Add-Check 'GitHub login' 'OK' $gh.login
        try {
            $r = Invoke-RestMethod -Uri 'https://api.github.com/repos/nowphil0529/CAECAE-1' -Headers $hdr
            if ($r.permissions.push) { Add-Check 'Repository access' 'OK' 'CAECAE-1, write' }
            else { Add-Check 'Repository access' 'FAIL' 'read only' 'Ask the owner (nowphil0529) for write access' }
        } catch {
            Add-Check 'Repository access' 'FAIL' 'CAECAE-1 not visible' 'Accept the invitation on GitHub (Notifications / e-mail), then run this again'
        }
        $tok = $null; $hdr = $null
    } catch {
        Add-Check 'GitHub login' 'FAIL' 'not logged in' 'Run in a normal PowerShell window; a browser login window should open. Or: git clone https://github.com/nowphil0529/CAECAE-1.git once'
    }
}

# 3. ANSYS
$ansys = @(Get-AnsysInstalls)   # @(): a single PSCustomObject has no .Count in PowerShell 5.1
if ($ansys.Count -eq 0) {
    Add-Check 'ANSYS' 'FAIL' 'no AWP_ROOTxxx variable found' 'Install ANSYS (Student 2026 R1 or 2025 R2), then run this again'
} else {
    foreach ($a in $ansys) { Add-Check 'ANSYS' 'OK' "$($a.Name)  $($a.Root)" }
    if ($ansys.Count -gt 1) { Add-Check 'ANSYS' 'INFO' "several versions; the worker uses the newest ($($ansys[0].Name))" }
}

# 4. non-ASCII user name / TEMP
if ((Test-NonAsciiPath $env:USERPROFILE) -or (Test-NonAsciiPath $env:TEMP)) {
    if ((Test-Path 'C:\cfdwork\tmp') -or $Fix) {
        New-Item -ItemType Directory -Force 'C:\cfdwork\tmp' | Out-Null
        Add-Check 'User name / TEMP' 'OK' 'non-ASCII user name; the worker runs ANSYS with TEMP=C:\cfdwork\tmp'
    } else {
        Add-Check 'User name / TEMP' 'WARN' 'non-ASCII user name and C:\cfdwork\tmp missing' 'Run with -Fix (creates C:\cfdwork\tmp)'
    }
} else {
    Add-Check 'User name / TEMP' 'OK' 'ASCII paths'
}

# 5. Mechanical language setting (lang=ko makes Mechanical crash at start)
foreach ($a in $ansys) {
    $ls = Join-Path $env:APPDATA "Ansys\v$($a.Code)\languagesettings.txt"
    if (-not (Test-Path $ls)) { Add-Check "Mechanical language v$($a.Code)" 'INFO' 'no languagesettings.txt yet (created on first start)'; continue }
    $txt = Get-Content $ls -Raw
    if ($txt -match 'lang=en') { Add-Check "Mechanical language v$($a.Code)" 'OK' ($txt.Trim()) }
    elseif ($Fix) {
        Copy-Item $ls "$ls.bak_$(Get-Date -Format yyyyMMdd)" -Force
        Write-Utf8File $ls 'lang=en-us'
        Add-Check "Mechanical language v$($a.Code)" 'FIXED' "was '$($txt.Trim())', now lang=en-us (backup kept)"
    } else {
        Add-Check "Mechanical language v$($a.Code)" 'FAIL' "'$($txt.Trim())' makes Mechanical crash" 'Run with -Fix (sets lang=en-us, keeps a backup)'
    }
}

# 6. sleep on AC power
function Get-AcTimeout([string]$Sub, [string]$Setting) {
    $o = (& powercfg /query SCHEME_CURRENT $Sub $Setting) -join "`n"
    $hex = [regex]::Matches($o, '0x[0-9a-fA-F]{8}') | ForEach-Object { $_.Value }
    if ($hex.Count -ge 2) { return [Convert]::ToInt32($hex[-2], 16) }   # AC value comes before DC
    return $null
}
$sleep = Get-AcTimeout 'SUB_SLEEP' 'STANDBYIDLE'; $hib = Get-AcTimeout 'SUB_SLEEP' 'HIBERNATEIDLE'
if ($sleep -eq 0 -and ($hib -eq 0 -or $null -eq $hib)) {
    Add-Check 'Sleep (plugged in)' 'OK' 'never'
} elseif ($Fix) {
    & powercfg /change standby-timeout-ac 0; & powercfg /change hibernate-timeout-ac 0
    Add-Check 'Sleep (plugged in)' 'FIXED' "was sleep $([int]($sleep/60)) min, hibernate $([int]($hib/60)) min; now never (plugged in only)"
} else {
    Add-Check 'Sleep (plugged in)' 'WARN' "sleep after $([int]($sleep/60)) min" 'Run with -Fix, or Settings > System > Power: never sleep when plugged in. Keep the lid open or set lid close = do nothing'
}
Add-Check 'Windows Update' 'INFO' 'restarts can stop a long run' 'Settings > Windows Update > Pause updates while running long jobs'

# 7. disk, memory, cores
$free = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
if ($free -ge 30) { Add-Check 'Disk C: free' 'OK' "$free GB" } else { Add-Check 'Disk C: free' 'WARN' "$free GB" 'ANSYS working files need space; 30 GB or more recommended' }
$cs = Get-CimInstance Win32_ComputerSystem
$ram = [math]::Round($cs.TotalPhysicalMemory / 1GB)
$cores = (Get-CimInstance Win32_Processor | Measure-Object NumberOfCores -Sum).Sum
Add-Check 'CPU / memory' 'INFO' "$cores cores, $ram GB"

# 8. ANSYS running now
$ap = Get-AnsysProcesses
if ($ap.Count) { Add-Check 'ANSYS running now' 'INFO' (($ap | ForEach-Object Name | Sort-Object -Unique) -join ', ') 'The worker waits while ANSYS is open (student licence: one session)' }

$fails = @($results | Where-Object State -eq 'FAIL')
Write-Host ''
if ($fails.Count) {
    Write-Host "$($fails.Count) FAIL item(s). Fix them and run this again. Worker not installed." -ForegroundColor Red
    exit 1
}
if ($NoInstall) { Write-Host 'Check done (no install).' -ForegroundColor Green; exit 0 }

# ---- install ----
$P = Get-WorkerPaths
New-Item -ItemType Directory -Force $P.Home, $P.Work, $P.Logs | Out-Null
$author = $gh.login; $email = "$($gh.id)+$($gh.login)@users.noreply.github.com"

if (-not (Test-Path (Join-Path $P.Repo '.git'))) {
    Write-Host "cloning main into $($P.Repo) ..."
    & git clone -q $script:RemoteUrl $P.Repo
    if ($LASTEXITCODE -ne 0) { Write-Host 'clone failed' -ForegroundColor Red; exit 1 }
}
& git -C $P.Repo config user.name $author; & git -C $P.Repo config user.email $email

$hasQueue = (& git ls-remote --heads $script:RemoteUrl $script:QueueBranch) -join ''
if (-not $hasQueue) {
    Write-Host 'queue branch does not exist yet: creating it'
    $tmp = Join-Path $P.Home 'queue_init'
    if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
    New-Item -ItemType Directory -Force $tmp | Out-Null
    & git -C $tmp init -q
    & git -C $tmp checkout -q -b $script:QueueBranch
    foreach ($s in $script:States + @('groups')) { Write-Utf8File (Join-Path $tmp "jobs\$s\.gitkeep") '' }
    Write-Utf8File (Join-Path $tmp 'workers\.gitkeep') ''
    Write-Utf8File (Join-Path $tmp 'STATUS.md') "# Queue status`n`n(empty)`n"
    & git -C $tmp add -A
    & git -C $tmp -c user.name=$author -c user.email=$email commit -q -m 'Queue branch: initial layout'
    & git -C $tmp push -q $script:RemoteUrl "HEAD:refs/heads/$($script:QueueBranch)"
    Remove-Item -Recurse -Force $tmp
}
if (-not (Test-Path (Join-Path $P.Queue '.git'))) {
    Write-Host "cloning the queue branch into $($P.Queue) ..."
    & git clone -q --branch $script:QueueBranch --single-branch $script:RemoteUrl $P.Queue
    if ($LASTEXITCODE -ne 0) { Write-Host 'queue clone failed' -ForegroundColor Red; exit 1 }
}
& git -C $P.Queue config user.name $author; & git -C $P.Queue config user.email $email

# worker name: reuse this machine's registration, else GitHub id, GitHub id-2, ...
$mid = Get-MachineId
$script:LogFile = Join-Path $P.Logs 'setup.log'
$chosen = $null
$cfgOld = Read-JsonFile $P.Config
Invoke-QueueTransaction {
    $wdir = Join-Path $P.Queue 'workers'
    $regs = @(Get-ChildItem $wdir -Filter *.json -ErrorAction SilentlyContinue | ForEach-Object { Read-JsonFile $_.FullName })
    $mine = $regs | Where-Object { $_.machine_id -eq $mid -and (-not $Name -or $_.name -eq $Name) } | Select-Object -First 1
    if ($Name) { $n = $Name }
    elseif ($mine) { $n = $mine.name }
    elseif ($cfgOld) { $n = $cfgOld.name }
    else {
        $n = $author; $k = 2
        while ($regs | Where-Object { $_.name -eq $n -and $_.machine_id -ne $mid }) { $n = "$author-$k"; $k++ }
    }
    $script:chosen = $n
    $reg = [ordered]@{
        name = $n; github = $author; machine_id = $mid; computer = $env:COMPUTERNAME
        ansys = @($ansys | ForEach-Object { $_.Name }); cores = $cores; ram_gb = $ram
        registered = (Get-NowIso); last_seen = (Get-NowIso); state = 'installed'; job = $null
    }
    Write-JsonFile (Join-Path $wdir "$n.json") $reg
    "Register worker $n ($env:COMPUTERNAME)"
} | Out-Null

$cfg = [ordered]@{
    name = $script:chosen; github = $author; machine_id = $mid
    ansys_code = $(if ($ansys.Count) { $ansys[0].Code } else { $null })
    ansys_name = $(if ($ansys.Count) { $ansys[0].Name } else { $null })
    ansys_root = $(if ($ansys.Count) { $ansys[0].Root } else { $null })
    cores = $cores; ram_gb = $ram
    ascii_temp = $(if ((Test-NonAsciiPath $env:USERPROFILE) -or (Test-NonAsciiPath $env:TEMP)) { 'C:\cfdwork\tmp' } else { $null })
    poll_seconds = 120; heartbeat_minutes = 5; stale_minutes = 30
}
Write-JsonFile $P.Config $cfg
Write-Host "`nWorker installed: name '$($script:chosen)', ANSYS $($cfg.ansys_name), home $($P.Home)" -ForegroundColor Green
Write-Host "Start it with:  powershell -ExecutionPolicy Bypass -File `"$($P.Repo)\system\start_worker.ps1`""
