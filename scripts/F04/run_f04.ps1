# F04 (plan docs/해석계획/ANSYS_해석계획.md 7.8, 6.1): lightest design D01 (H10, t0.3, N43), steady-state thermal with the
# rear end faces (z = L) adiabatic (plan default) and with convection h 49 W/m2K, 25 C (like the outer faces).
# Same geometry / mesh / loads as the D jobs (scripts/D_design: wb_d_step.wbjn, sc_d_sector.py, mech_d_thermal.py
# with step key rear_conv). One fresh Workbench session per case.
#   powershell -ExecutionPolicy Bypass -File run_f04.ps1 -OutDir C:\cfdwork\f04_run\out -WorkDir C:\cfdwork\f04_run
param([string]$OutDir = 'C:\cfdwork\f04_run\out', [string]$WorkDir = 'C:\cfdwork\f04_run',
      [double]$H = 10, [double]$T = 0.3, [int]$N = 43, [double]$Size = 1.25, [int]$TDiv = 2)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$ds = [IO.Path]::GetFullPath("$PSScriptRoot\..\D_design")
New-Item -ItemType Directory -Force $OutDir, "$OutDir\images", "$OutDir\logs" | Out-Null
$script:LogFile = Join-Path $OutDir 'logs\run_f04.log'
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
$root = $env:CAE_ANSYS_ROOT
if (-not $root) { $root = @(Get-AnsysInstalls)[0].Root }
$wb = Join-Path $root 'Framework\bin\Win64\RunWB2.exe'
$code = $env:CAE_ANSYS_CODE
if (-not $code -and $root -match 'v(\d{3})') { $code = $Matches[1] }
$env:CAE_ANSYS_CODE = $code
function Say($m) { Write-Log $m; Write-Host $m }
Say "F04 start: H $H t $T N $N, mesh $Size mm / $TDiv, ANSYS $root"

$rows = @('case,rear_end,Tmax_C,Tmax_location,T_inner_avg_C,Q_convection_sector_W,energy_balance_pct,nodes')
$res = @{}
foreach ($c in @(@{ tag = 'rear_adiabatic'; rc = '0' }, @{ tag = 'rear_h49'; rc = '1' })) {
    $dir = Join-Path $WorkDir $c.tag
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force $dir | Out-Null
    Write-Utf8File "$dir\step.txt" ("kind=thermal`r`nH=$H`r`nt=$T`r`nN=$N`r`nsize_mm=$Size`r`nfin_t_div=$TDiv`r`nstepdir=$dir`r`n" +
                                    "scripts=$ds`r`nansys_code=$code`r`nrear_conv=$($c.rc)`r`n")
    $env:D_STEP_FILE = "$dir\step.txt"
    $t0 = Get-Date
    Say "  $($c.tag) ..."
    $p = Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$ds\wb_d_step.wbjn`"" -PassThru -WindowStyle Minimized
    if (-not $p.WaitForExit(60 * 60 * 1000)) { Say "  no end after 60 min, stopped"; Stop-Process -Id $p.Id -Force }
    Start-Sleep -Seconds 3
    Stop-AnsysProcesses -Since $t0 | Out-Null
    foreach ($f in 'wb_log.txt', 'sc_log.txt', 'mech_log.txt', 'mech_result.json') { if (Test-Path "$dir\$f") { Copy-Item "$dir\$f" "$OutDir\logs\$($c.tag)_$f" } }
    if (Test-Path "$dir\images") { Get-ChildItem "$dir\images" | ForEach-Object { Copy-Item $_.FullName "$OutDir\images\$($c.tag)_$($_.Name)" } }
    $r = Read-JsonFile "$dir\mech_result.json"
    if (-not $r -or -not $r.ok) { $why = if ($r) { $r.error } else { 'no mech_result.json' }; Say "  $($c.tag) FAILED: $why"; exit 1 }
    if ([bool]$r.rear_conv -ne ($c.rc -eq '1')) { Say "  $($c.tag): rear_conv flag not applied ($($r.rear_conv))"; exit 1 }
    $res[$c.tag] = $r
    $rows += ('{0},{1},{2:F4},{3},{4:F4},{5:F5},{6:F4},{7}' -f $c.tag, $(if ($c.rc -eq '1') { 'h 49' } else { 'adiabatic' }),
              [double]$r.Tmax_C, "r $([math]::Round([double]$r.Tmax_r_mm, 2)) z $([math]::Round([double]$r.Tmax_z_mm, 2))",
              [double]$r.T_inner_avg_C, [double]$r.Q_convection_sector_W, [double]$r.energy_balance_pct, $r.nodes)
    Say ("  {0}: Tmax {1:F3} C, inner avg {2:F3} C, nodes {3}, {4:F1} min" -f $c.tag, [double]$r.Tmax_C, [double]$r.T_inner_avg_C, $r.nodes, ((Get-Date) - $t0).TotalMinutes)
}
Write-Utf8File "$OutDir\summary.csv" (($rows -join "`r`n") + "`r`n")
$d = [double]$res['rear_h49'].Tmax_C - [double]$res['rear_adiabatic'].Tmax_C
Say ("F04 end: Tmax adiabatic {0:F3} C, h 49 {1:F3} C, difference {2:F3} K" -f [double]$res['rear_adiabatic'].Tmax_C, [double]$res['rear_h49'].Tmax_C, $d)
