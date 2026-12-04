# M00 mesh convergence (plan docs/해석계획/ANSYS_해석계획.md 3.2): design H10, t0.3, N43, 7 levels.
# Each level is a fresh Workbench session (docs/LESSONS.md 3: meshing several levels in one session depends on
# the order): thermal -> thermal stress -> modal on one mesh (wb_m00_level.wbjn + mech_m00.py).
#   powershell -ExecutionPolicy Bypass -File run_m00.ps1 -OutDir C:\cfdwork\m00_run\out -WorkDir C:\cfdwork\m00_run
#   -Levels "2.5:2,1.25:2"   (size_mm:fin thickness divisions; default = the 7 levels of the plan)
# Then make_m00_report.py writes convergence.csv, richardson.csv, the graphs and summary.md.
param([string]$OutDir = 'C:\cfdwork\m00_run\out', [string]$WorkDir = 'C:\cfdwork\m00_run',
      [string]$Levels = '2.5:2,2.0:2,1.6:2,1.25:2,1.0:3,0.8:3,0.625:4', [int]$Modes = 6,
      [int]$EdgeHard = 1, [switch]$MeshOnly, [switch]$Figs)
# -Figs: also export explanation figures (cyclic region, boundary conditions, mesh quality colours, fin-root close-up)
# -EdgeHard 1: hard element size on every edge (consistent refinement); 0: body sizing only (first try, 2026-12-04)
# -MeshOnly: mesh every level and record the node count, no solve
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
New-Item -ItemType Directory -Force $OutDir, "$OutDir\images", "$OutDir\logs", "$OutDir\levels" | Out-Null
$script:LogFile = Join-Path $OutDir 'logs\run_m00.log'
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
$root = $env:CAE_ANSYS_ROOT
if (-not $root) { $root = @(Get-AnsysInstalls)[0].Root }
$wb = Join-Path $root 'Framework\bin\Win64\RunWB2.exe'
$dscripts = [IO.Path]::GetFullPath("$PSScriptRoot\..\D_design")
function Say($m) { Write-Log $m; Write-Host $m }
Say "M00 start: levels $Levels, modes per harmonic index $Modes, ANSYS $root"

foreach ($lv in ($Levels -split ',')) {
    $size, $tdiv = $lv.Split(':')
    $tag = 'L' + $size
    $dir = Join-Path $WorkDir $tag
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force $dir | Out-Null
    Write-Utf8File "$dir\step.txt" ("H=10`r`nt=0.3`r`nN=43`r`nsize_mm=$size`r`nfin_t_div=$tdiv`r`nmodes=$Modes`r`nstepdir=$dir`r`n" +
                                    "scripts=$PSScriptRoot`r`ndscripts=$dscripts`r`nedge_hard=$EdgeHard`r`n" +
                                    "mesh_only=$(if ($MeshOnly) { 1 } else { 0 })`r`nfigs=$(if ($Figs) { 1 } else { 0 })`r`n")
    $env:D_STEP_FILE = "$dir\step.txt"
    $t0 = Get-Date
    Say "level $size mm / fin thickness $tdiv ..."
    $p = Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$PSScriptRoot\wb_m00_level.wbjn`"" -PassThru -WindowStyle Minimized
    if (-not $p.WaitForExit(150 * 60 * 1000)) { Say "  no end after 150 min, stopped"; Stop-Process -Id $p.Id -Force }
    Start-Sleep -Seconds 3
    Stop-AnsysProcesses -Since $t0 | Out-Null
    $r = Read-JsonFile "$dir\level_result.json"
    foreach ($f in 'wb_log.txt', 'sc_log.txt', 'mech_log.txt') { if (Test-Path "$dir\$f") { Copy-Item "$dir\$f" "$OutDir\logs\${tag}_$f" } }
    foreach ($f in 'level_result.json', 'mesh_quality.csv', 'modes.csv') { if (Test-Path "$dir\$f") { Copy-Item "$dir\$f" "$OutDir\levels\${tag}_$f" } }
    if (Test-Path "$dir\images") { Get-ChildItem "$dir\images" | ForEach-Object { Copy-Item $_.FullName "$OutDir\images\${tag}_$($_.Name)" } }
    $min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    if ($MeshOnly -and $r -and $r.ok) {
        Say ("  {0} min: mesh only, nodes {1}, elements {2}" -f $min, $r.nodes, $r.elements)
    } elseif ($r -and $r.ok) {
        Say ("  {0} min: nodes {1}, Tmax {2:F4} C, wall mid {3:F3} MPa, fin root mid {4:F3} MPa, max {5:F1} MPa, f_fin {6:F1} Hz" -f
             $min, $r.nodes, $r.Tmax_C, $r.seqv_wall_mid_avg_MPa, $r.seqv_fin_root_mid_avg_MPa, $r.seqv_max_avg_MPa, $r.f_fin_min_Hz)
    } else {
        $why = if ($r) { if ($r.skipped) { $r.skipped } else { $r.error } } else { 'no level_result.json' }
        Say "  $min min: NOT solved: $why"
    }
}
if ($MeshOnly) { Say 'mesh only: done'; exit 0 }
Say 'all levels done; report ...'
try { & python "$PSScriptRoot\make_m00_report.py" $OutDir } catch { Say "report not made (python?): $($_.Exception.Message)" }
Say 'M00 end'
