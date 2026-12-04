# CAECAE-1 worker system: shared functions (Windows PowerShell 5.1).
# Dot-source:  . "$PSScriptRoot\common.ps1"

$ErrorActionPreference = 'Continue'   # native git writes to stderr; check $LASTEXITCODE instead of exceptions
$script:RemoteUrl = 'https://github.com/nowphil0529/CAECAE-1.git'
$script:QueueBranch = 'queue'
$script:States = @('queue', 'running', 'review', 'done', 'failed')

function Get-WorkerHome {
    if ($env:CAE_WORKER_HOME) { return $env:CAE_WORKER_HOME }
    return 'C:\cfdwork\cae-worker'
}

function Get-WorkerPaths {
    $h = Get-WorkerHome
    [pscustomobject]@{
        Home   = $h
        Repo   = Join-Path $h 'repo'      # clone of main (scripts, results)
        Queue  = Join-Path $h 'queue'     # worktree of the queue branch (job states)
        Work   = Join-Path $h 'work'      # per-job ANSYS working folders (never committed)
        Logs   = Join-Path $h 'logs'
        Config = Join-Path $h 'worker.json'
        Pause  = Join-Path $h 'PAUSE'     # finish the current job, take no new one, exit
        Stop   = Join-Path $h 'STOP'      # stop now: kill the job, put it back in the queue, exit
        Lock   = Join-Path $h 'worker.lock'
    }
}

function Write-Utf8File([string]$Path, [string]$Text) {
    $dir = Split-Path $Path
    if ($dir -and -not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
    [IO.File]::WriteAllText($Path, $Text, (New-Object Text.UTF8Encoding $false))
}

function Write-JsonFile([string]$Path, $Object) {
    Write-Utf8File $Path (ConvertTo-Json $Object -Depth 20)
}

function Read-JsonFile([string]$Path) {
    if (-not (Test-Path $Path)) { return $null }
    return ([IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8) | ConvertFrom-Json)
}

function Get-NowIso { (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ') }

function ConvertFrom-Iso([string]$s) {
    [datetime]::Parse($s, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal)
}

function Set-Prop($Obj, [string]$Name, $Value) {
    if ($Obj.PSObject.Properties[$Name]) { $Obj.$Name = $Value }
    else { $Obj | Add-Member -NotePropertyName $Name -NotePropertyValue $Value }
}

function Get-Prop($Obj, [string]$Name, $Default = $null) {
    if ($null -ne $Obj -and $Obj.PSObject.Properties[$Name] -and $null -ne $Obj.$Name) { return $Obj.$Name }
    return $Default
}

$script:LogFile = $null
function Write-Log([string]$Msg) {
    $line = '{0:yyyy-MM-dd HH:mm:ss}  {1}' -f (Get-Date), $Msg
    Write-Host $line
    if ($script:LogFile) { Add-Content -Path $script:LogFile -Value $line -Encoding UTF8 }
}

# ---- git ----
function Invoke-Git([string]$Dir, [string[]]$GitArgs) {
    $out = & git -C $Dir @GitArgs 2>&1 | ForEach-Object { "$_" }
    [pscustomobject]@{ Code = $LASTEXITCODE; Out = ($out -join "`n") }
}

function Assert-Git {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        $g = 'C:\Program Files\Git\cmd'
        if (Test-Path "$g\git.exe") { $env:PATH = "$g;$env:PATH" }
    }
    return [bool](Get-Command git -ErrorAction SilentlyContinue)
}

# Run $Action inside the queue worktree as one commit on the queue branch. The worktree is reset to the remote
# state first; if the push is rejected (another worker pushed first) everything is redone on the new state.
# $Action returns a commit message, or $null when there is nothing to commit. Returns the action's message, or
# $null. Throws after $Tries failures.
#
# Local names start with "qt_": PowerShell variable names ignore case and the action sees this function's variables,
# so a local "$p" here would hide the callers' "$P".
function Invoke-QueueTransaction([scriptblock]$Action, [int]$Tries = 8) {
    $qt_dir = (Get-WorkerPaths).Queue
    for ($qt_i = 1; $qt_i -le $Tries; $qt_i++) {
        $qt_r = Invoke-Git $qt_dir @('fetch', '-q', 'origin', $script:QueueBranch)
        if ($qt_r.Code -ne 0) { Write-Log "queue fetch failed ($qt_i): $($qt_r.Out)"; Start-Sleep (5 * $qt_i); continue }
        Invoke-Git $qt_dir @('reset', '-q', '--hard', "origin/$($script:QueueBranch)") | Out-Null
        Invoke-Git $qt_dir @('clean', '-q', '-fd') | Out-Null
        $qt_msg = & $Action
        if (-not $qt_msg) { return $null }
        Invoke-Git $qt_dir @('add', '-A') | Out-Null
        $qt_r = Invoke-Git $qt_dir @('commit', '-q', '-m', "$qt_msg")
        if ($qt_r.Code -ne 0) { return $null }   # nothing changed
        $qt_r = Invoke-Git $qt_dir @('push', '-q', 'origin', "HEAD:$($script:QueueBranch)")
        if ($qt_r.Code -eq 0) { return $qt_msg }
        Write-Log "queue push rejected ($qt_i), retrying"
        Start-Sleep -Milliseconds (Get-Random -Minimum 500 -Maximum (2000 * $qt_i))
    }
    throw "queue transaction failed after $Tries tries"
}

# ---- ANSYS ----
function Get-AnsysInstalls {
    $list = @()
    foreach ($scope in 'Machine', 'User', 'Process') {
        $vars = [Environment]::GetEnvironmentVariables($scope)
        foreach ($k in $vars.Keys) {
            if ($k -match '^AWP_ROOT(\d{3})$') {
                $code = $Matches[1]; $root = $vars[$k]
                if ((Test-Path $root) -and -not ($list | Where-Object { $_.Code -eq $code })) {
                    $year = 2000 + [int]$code.Substring(0, 2); $rel = [int]$code.Substring(2, 1)
                    $list += [pscustomobject]@{ Code = $code; Name = "$year R$rel"; Root = $root }
                }
            }
        }
    }
    return @($list | Sort-Object Code -Descending)
}

$script:AnsysProcPattern = '^(ANSYS\d{3}|AnsysWBU|AnsysFWW?|RunWB2|SpaceClaim|fluent|fl\d{4,}|cx\d+|cortex|Ansys\.Mechanical.*)$'

function Get-AnsysProcesses {
    @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match $script:AnsysProcPattern })
}

# Only processes started at or after $Since (the job start): never touch an ANSYS session the owner opened.
function Stop-AnsysProcesses([datetime]$Since = [datetime]::MinValue) {
    foreach ($p in Get-AnsysProcesses) {
        $st = $null; try { $st = $p.StartTime } catch { }
        if ($null -ne $st -and $st -lt $Since) { continue }
        Write-Log "  stopping leftover $($p.Name) ($($p.Id))"
        & taskkill /T /F /PID $p.Id 2>&1 | Out-Null
    }
}

function Test-NonAsciiPath([string]$s) { return ($s -match '[^\x00-\x7F]') }

function Get-MachineId {
    $g = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Cryptography' -Name MachineGuid -ErrorAction SilentlyContinue).MachineGuid
    if (-not $g) { $g = 'unknown' }
    return "$env:COMPUTERNAME-$($g.Substring(0, [Math]::Min(8, $g.Length)))"
}
