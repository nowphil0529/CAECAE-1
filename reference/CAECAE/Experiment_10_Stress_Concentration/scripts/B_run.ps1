# Experiment 10, laptop B: fillet sector thermal stress.
#   powershell -File B_run.ps1 -Run p4b -Cases one_end -Levels R4                (P4b first)
#   powershell -File B_run.ps1 -Run p3p4 -Cases fixed,relaxed -Levels R2,R4,R8   (P3 and P4)
# Makes the fillet geometry first if geometry\sector_<Tag>.stp does not exist (B_wb_geometry.wbjn).
# TEMP/TMP on an ASCII path (licence; Korean user name on this laptop).
param([string]$Run = "p4b", [string]$Cases = "one_end", [string]$Levels = "R4", [double]$R = 1,
      [string]$Images = "1")
$root = if ($env:FIN_CAE_ROOT) { $env:FIN_CAE_ROOT } else { "C:\cfdwork\fin-housing-cae" }
$env:FIN_CAE_ROOT = $root
New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null
$env:TEMP = "C:\cfdwork\tmp"; $env:TMP = "C:\cfdwork\tmp"
$base = "$root\Experiment_10_Stress_Concentration"
foreach ($d in 'logs', 'results', 'images', 'geometry') { New-Item -ItemType Directory -Force "$base\$d" | Out-Null }
$wb = "C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe"
$log = "$base\logs\B_run_log.txt"
function Write-Log($m) { $s = "{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m; Add-Content -Path $log -Value $s -Encoding UTF8; $s }

$tag = "H30_t2_N24_R{0:g}" -f $R
if (-not (Test-Path "$base\geometry\sector_$tag.stp")) {
    $env:EXP10_DESIGNS = "30,2,24,{0:g}" -f $R
    Write-Log "geometry $tag ..."
    Start-Process $wb -ArgumentList '-B', '-R', "`"$base\scripts\B_wb_geometry.wbjn`"" -Wait
}
$env:EXP10_TAG = $tag; $env:EXP10_R = "{0:g}" -f $R; $env:EXP10_LEVELS = $Levels; $env:EXP10_CASES = $Cases
$env:EXP10_RUN = $Run; $env:EXP10_IMAGES = $Images
Write-Log "$Run : $tag cases $Cases levels $Levels ..."
$sw = [Diagnostics.Stopwatch]::StartNew()
Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$base\scripts\B_wb_static.wbjn`"" -Wait
Write-Log ("$Run finished in {0:N1} min" -f $sw.Elapsed.TotalMinutes)
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(ANSYS261|AnsysWBU|SpaceClaim)$' } |
    ForEach-Object { Write-Log "  leftover process $($_.Name) $($_.Id) stopped"; Stop-Process -Id $_.Id -Force }
