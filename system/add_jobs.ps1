# Puts job files into the queue.
#   add_jobs.ps1 -Path jobs_src\exp11\           every *.json in the folder
#   add_jobs.ps1 -Path a.json,b.json
# Checks before anything is pushed: required fields, id not used in any state, script exists on origin/main,
# depends_on ids exist (in the queue or in this batch). A file may hold one job or a list of jobs.
param([Parameter(Mandatory = $true)][string[]]$Path, [switch]$WhatIf)
. "$PSScriptRoot\common.ps1"
if (-not (Assert-Git)) { Write-Host 'git not found'; exit 1 }
$env:GCM_INTERACTIVE = 'auto'
$P = Get-WorkerPaths
if (-not (Test-Path (Join-Path $P.Queue '.git'))) { Write-Host 'Run setup_check.ps1 first.'; exit 1 }

$jobs = @()
$Path = @($Path | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })   # "-File" passes "a,b" as one string
foreach ($p0 in $Path) {
    $files = if (Test-Path $p0 -PathType Container) { Get-ChildItem $p0 -Filter *.json -Recurse } else { Get-Item $p0 }
    foreach ($f in $files) { $jobs += @(Read-JsonFile $f.FullName) }
}
if (-not $jobs.Count) { Write-Host 'no jobs found'; exit 1 }

# script must exist on origin/main (what the workers will run)
Invoke-Git $P.Repo @('fetch', '-q', 'origin', 'main') | Out-Null
$problems = @()
$ids = @($jobs | ForEach-Object { $_.id })
foreach ($j in $jobs) {
    foreach ($k in 'id', 'script') { if (-not (Get-Prop $j $k)) { $problems += "$($j.id): field '$k' missing" } }
    if ($j.id -notmatch '^[A-Za-z0-9_.-]+$') { $problems += "$($j.id): id may use only letters, digits, _ . -" }
    if (@($ids | Where-Object { $_ -eq $j.id }).Count -gt 1) { $problems += "$($j.id): id twice in this batch" }
    $s = Invoke-Git $P.Repo @('cat-file', '-e', "origin/main:$(($j.script) -replace '\\', '/')")
    if ($s.Code -ne 0) { $problems += "$($j.id): script '$($j.script)' not on origin/main (commit and push it first)" }
}
if ($problems.Count) { $problems | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }; exit 1 }
if ($WhatIf) { Write-Host "$($jobs.Count) job(s) OK (not added: -WhatIf)"; exit 0 }

$script:LogFile = Join-Path $P.Logs 'add_jobs.log'
$script:AddProblems = @()
Invoke-QueueTransaction {
    $script:AddProblems = @()
    $existing = @(foreach ($s in $script:States) { Get-ChildItem (Join-Path $P.Queue "jobs\$s") -Filter *.json -ErrorAction SilentlyContinue | ForEach-Object BaseName })
    foreach ($j in $jobs) {
        if ($existing -contains $j.id) { $script:AddProblems += "$($j.id): id already used" }
        foreach ($d in @(Get-Prop $j 'depends_on' @())) {
            if ($existing -notcontains $d -and $ids -notcontains $d) { $script:AddProblems += "$($j.id): depends_on '$d' unknown" }
        }
    }
    if ($script:AddProblems.Count) { return $null }
    foreach ($j in $jobs) {
        Set-Prop $j 'added' (Get-NowIso)
        Write-JsonFile (Join-Path $P.Queue "jobs\queue\$($j.id).json") $j
    }
    "Add $($jobs.Count) job(s): $(($ids | Select-Object -First 5) -join ', ')$(if ($ids.Count -gt 5) { ', ...' })"
} | Out-Null
if ($script:AddProblems.Count) { $script:AddProblems | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }; exit 1 }
Write-Host "$($jobs.Count) job(s) added to the queue." -ForegroundColor Green
