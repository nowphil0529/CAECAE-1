# Writes the queue job files for D01 ~ D23 (plan docs/해석계획/ANSYS_해석계획.md 6.1) into jobs_src\D\.
#   make_d_jobs.ps1 -SizeMm 1.25 -FinTDiv 2            mesh rule from M00 (plan 3.2 "기본 메시 규칙")
#   make_d_jobs.ps1 -SizeMm 1.0 -FinTDiv 3 -Only D03,D04
# One job = one table row: thermal search for the smallest passing N, then modal (run_d_job.ps1).
# Job id rule (plan 0.2): <작업ID>_H<H>_t<t>_N<hand-calc N>_all, group = 작업ID.
param([Parameter(Mandatory = $true)][double]$SizeMm, [Parameter(Mandatory = $true)][int]$FinTDiv,
      [string]$Only = '', [string]$OutDir = '', [string]$MeshNote = '',
      [switch]$Provisional)
# -Provisional: mesh rule not decided yet (M00 not finished). Such a job stops at once if it is run
# (run_d_job.ps1), so a file put into the queue by mistake costs nothing.
. "$PSScriptRoot\..\..\system\common.ps1"
if (-not $OutDir) { $OutDir = [IO.Path]::GetFullPath("$PSScriptRoot\..\..\jobs_src\D") }   # $PSScriptRoot is empty in param defaults (PS 5.1)

# 작업ID, H mm, t mm (as written in the plan, also used in the id), hand-calculation N  (plan 6.1, 2026-12-04)
$table = @(
    @('D01', 10, 0.3, 43), @('D02', 10, 0.4, 42),
    @('D03', 15, 0.5, 29), @('D04', 15, 0.6, 29), @('D05', 15, 0.8, 28),
    @('D06', 20, 0.9, 22), @('D07', 20, 1.1, 22), @('D08', 20, 1.3, 22),
    @('D09', 25, 1.4, 18), @('D10', 25, 1.7, 18), @('D11', 25, '2.0', 17),
    @('D12', 30, 1.9, 15), @('D13', 30, 2.4, 15), @('D14', 30, 2.9, 15),
    @('D15', 35, 2.6, 13), @('D16', 35, 3.2, 13), @('D17', 35, 3.9, 13),
    @('D18', 40, 3.4, 11), @('D19', 40, 4.2, 11), @('D20', 40, '5.0', 11),
    @('D21', 50, 5.3, 9), @('D22', 50, 6.6, 9), @('D23', 50, 7.9, 9),
    @('D24', 10, 0.2, 44)   # added 2026-12-05: H10 x1.0 rounded down (x1.0 and x1.25 both rounded up to 0.3 = D01)
)
$want = @($Only -split ',' | ForEach-Object { $_.Trim() } | Where-Object { $_ })
New-Item -ItemType Directory -Force $OutDir | Out-Null
$n = 0
foreach ($row in $table) {
    $d, $h, $t, $n0 = $row
    if ($want.Count -and $want -notcontains $d) { continue }
    $id = '{0}_H{1}_t{2}_N{3}_all' -f $d, $h, $t, $n0
    # larger sectors (tall, thick fins) take longest: start them first so the queue ends together
    $prio = if ($h -ge 40) { 1 } elseif ($h -ge 30) { 2 } else { 3 }
    $est = if ($h -ge 40) { 90 } elseif ($h -ge 30) { 60 } else { 40 }
    $job = [ordered]@{
        id = $id; group = $d; priority = $prio
        script = 'scripts/D_design/run_d_job.ps1'
        params = [ordered]@{ d_id = $d; H = $h; t = [double]$t; N0 = $n0; size_mm = $SizeMm; fin_t_div = $FinTDiv; mesh_note = $MeshNote; provisional = [bool]$Provisional }
        needs = [ordered]@{ ansys = $true; ansys_versions = @('2026 R1', '2025 R2'); ram_gb = 8; est_minutes = $est; timeout_minutes = 360 }
        outputs = @('result.json', 'summary.csv', 'notes.md')
        checks = @(
            [ordered]@{ key = 'status'; equals = 'Done' },
            [ordered]@{ key = 'nodes_max'; max = 64000 },
            [ordered]@{ key = 'energy_balance_max_abs_pct'; max = 1.0 }
        )
        max_retries = 1
    }
    Write-JsonFile (Join-Path $OutDir "$id.json") ([pscustomobject]$job)
    $n++
}
Write-Host "$n job file(s) written to $OutDir (mesh $SizeMm mm, fin thickness divisions $FinTDiv)"
