# Experiment 09 P8: static thermal stress of one cyclic sector.
#   powershell -File run_p8.ps1 -Tag H30_t2_N24 -Levels coarse,fine,base     (P8-1)
#   powershell -File run_p8.ps1 -Tag tube_N24 -Levels base                    (P8-2, makes the tube geometry first)
param([string]$Tag = "H30_t2_N24", [string]$Levels = "coarse,fine,base", [string]$Images = "1")
$root = if ($env:FIN_CAE_ROOT) { $env:FIN_CAE_ROOT } else { "C:\cfdwork\fin-housing-cae" }
$env:FIN_CAE_ROOT = $root
New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null
$env:TEMP = "C:\cfdwork\tmp"; $env:TMP = "C:\cfdwork\tmp"
$base = "$root\Experiment_09_Workbench_Cyclic"
$wb = "C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe"
$log = "$base\logs\run_p8_log.txt"
function Write-Log($m) { $s = "{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m; Add-Content -Path $log -Value $s -Encoding UTF8; $s }

if (-not (Test-Path "$base\geometry\sector_$Tag.stp")) {
    if ($Tag -match '^tube_N(\d+)$') { $env:EXP09_DESIGNS = "0,0,$($Matches[1])" }
    elseif ($Tag -match '^H([\d.]+)_t([\d.]+)_N(\d+)$') { $env:EXP09_DESIGNS = "$($Matches[1]),$($Matches[2]),$($Matches[3])" }
    Write-Log "geometry $Tag ..."
    Start-Process $wb -ArgumentList '-B', '-R', "`"$base\scripts\wb_geometry_exp09.wbjn`"" -Wait
}
$env:EXP09_TAG = $Tag; $env:EXP09_LEVELS = $Levels; $env:EXP09_IMAGES = $Images
Write-Log "$Tag static ($Levels) ..."
$sw = [Diagnostics.Stopwatch]::StartNew()
Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$base\scripts\wb_static_exp09.wbjn`"" -Wait
Write-Log ("$Tag finished in {0:N1} min" -f $sw.Elapsed.TotalMinutes)
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(ANSYS261|AnsysWBU|SpaceClaim)$' } |
    ForEach-Object { Write-Log "  leftover process $($_.Name) $($_.Id) stopped"; Stop-Process -Id $_.Id -Force }
