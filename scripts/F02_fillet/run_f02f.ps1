# F02 (plan docs/해석계획/ANSYS_해석계획.md 2.3, 2.4, 6.1) on the lightest design D01: H10, t0.3, N43.
# Every case is a fresh Workbench session (wb_f02f.wbjn + mech_f02f.py, geometry sc_f02f_sector.py):
#   thermal -> thermal stress (imported temperature), and for modal=1 also pre-stressed + unstressed cyclic modal.
#   powershell -ExecutionPolicy Bypass -File run_f02f.ps1 -OutDir C:\cfdwork\f02f_run\out -WorkDir C:\cfdwork\f02f_run
#   -Cases "tag:size_mm:fin_t_div:fillet_mm:fillet_div:modal[:local_mm],..."   (default = the plan cases below)
#   local_mm (optional, F06g): element size in a sphere around the fin-root corner at mid-length (0 = none)
# F02 fillet part only (the no-fillet part + pre-stressed modal is scripts/F02/, other session). Default cases:
#   R0_L1.25   no fillet, 1.25 mm / 2: same-script baseline for the path comparison (thermal stress only)
#   R0.15_F2..F16, R0.3_F2..F16   fillet R = 0.5t, t; fillet arc divisions 2, 4, 8, 16 (fillet refinement, plan 2.3)
param([string]$OutDir = 'C:\cfdwork\f02f_run\out', [string]$WorkDir = 'C:\cfdwork\f02f_run', [string]$Cases = '',
      [double]$H = 10, [double]$T = 0.3, [int]$N = 43, [int]$Modes = 6, [switch]$MeshOnly)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
if (-not $Cases) {
    $Cases = 'R0_L1.25:1.25:2:0:0:0,' +
             'R0.15_F2:1.25:2:0.15:2:0,R0.15_F4:1.25:2:0.15:4:0,R0.15_F8:1.25:2:0.15:8:0,R0.15_F16:1.25:2:0.15:16:0,' +
             'R0.3_F2:1.25:2:0.3:2:0,R0.3_F4:1.25:2:0.3:4:0,R0.3_F8:1.25:2:0.3:8:0,R0.3_F16:1.25:2:0.3:16:0'
}
New-Item -ItemType Directory -Force $OutDir, "$OutDir\images", "$OutDir\logs", "$OutDir\cases" | Out-Null
$script:LogFile = Join-Path $OutDir 'logs\run_f02f.log'
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
$root = $env:CAE_ANSYS_ROOT
if (-not $root) { $root = @(Get-AnsysInstalls)[0].Root }
$wb = Join-Path $root 'Framework\bin\Win64\RunWB2.exe'
function Say($m) { Write-Log $m; Write-Host $m }
Say "F02 fillet start: H $H t $T N $N, cases $Cases, ANSYS $root"

foreach ($cs in ($Cases -split ',')) {
    $tag, $size, $tdiv, $rf, $fdiv, $modal, $loc = $cs.Split(':')
    if (-not $loc) { $loc = '0' }
    $dir = Join-Path $WorkDir $tag
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force $dir | Out-Null
    Write-Utf8File "$dir\step.txt" ("H=$H`r`nt=$T`r`nN=$N`r`nsize_mm=$size`r`nfin_t_div=$tdiv`r`nfillet_mm=$rf`r`n" +
                                    "fillet_div=$fdiv`r`nmodal=$modal`r`nmodes=$Modes`r`nstepdir=$dir`r`nscripts=$PSScriptRoot`r`n" +
                                    "edge_hard=1`r`nlocal_mm=$loc`r`nmesh_only=$(if ($MeshOnly) { 1 } else { 0 })`r`nfigs=0`r`n")
    $env:D_STEP_FILE = "$dir\step.txt"
    $t0 = Get-Date
    Say "case $tag : mesh $size mm / $tdiv, fillet $rf mm / $fdiv div, modal $modal ..."
    $p = Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$PSScriptRoot\wb_f02f.wbjn`"" -PassThru -WindowStyle Minimized
    if (-not $p.WaitForExit(90 * 60 * 1000)) { Say "  no end after 90 min, stopped"; Stop-Process -Id $p.Id -Force }
    Start-Sleep -Seconds 3
    Stop-AnsysProcesses -Since $t0 | Out-Null
    $r = Read-JsonFile "$dir\level_result.json"
    foreach ($f in 'wb_log.txt', 'sc_log.txt', 'mech_log.txt') { if (Test-Path "$dir\$f") { Copy-Item "$dir\$f" "$OutDir\logs\${tag}_$f" } }
    foreach ($f in 'level_result.json', 'mesh_quality.csv', 'path_root.csv', 'modes_free.csv', 'modes_prestress.csv',
                   'modes_compare.csv', 'geometry.txt') {
        if (Test-Path "$dir\$f") { Copy-Item "$dir\$f" "$OutDir\cases\${tag}_$f" }
    }
    if (Test-Path "$dir\images") { Get-ChildItem "$dir\images" | ForEach-Object { Copy-Item $_.FullName "$OutDir\images\${tag}_$($_.Name)" } }
    $min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    if ($MeshOnly -and $r -and $r.ok) {
        Say ("  {0} min: mesh only, nodes {1}" -f $min, $r.nodes)
    } elseif ($r -and $r.ok) {
        $m = if ($modal -eq '1') { (", f_fin free {0:F1} Hz, pre-stressed {1:F1} Hz ({2:F3} %)" -f $r.free_f_fin_min_Hz, $r.prestress_f_fin_min_Hz, $r.prestress_change_pct) } else { '' }
        Say ("  {0} min: nodes {1}, Tmax {2:F3} C, fin root mid {3:F2} MPa, wall mid (no corner) {4:F2} MPa, path max {5:F2} MPa, max {6:F1} MPa{7}" -f
             $min, $r.nodes, $r.Tmax_C, $r.seqv_fin_root_mid_avg_MPa, $r.seqv_wall_mid_nocorner_avg_MPa, $r.path_seqv_max_MPa, $r.seqv_max_avg_MPa, $m)
    } else {
        $why = if ($r) { if ($r.skipped) { $r.skipped } else { $r.error } } else { 'no level_result.json' }
        Say "  $min min: NOT solved: $why"
    }
}
Say 'F02 fillet end'
