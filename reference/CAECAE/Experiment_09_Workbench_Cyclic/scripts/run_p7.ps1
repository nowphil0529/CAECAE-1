# Experiment 09 P7: cyclic-symmetry modal of the 9 designs of one fin height H (t 1,2,3 x N 8,16,24).
#   powershell -File run_p7.ps1 -H 30
# 1) sector geometry for missing designs (SpaceClaim from Workbench, wb_geometry_exp09.wbjn)
# 2) one Workbench run per design (wb_exp09.wbjn, EXP09_P7=1, mesh level "base")
# On this laptop the student license needs an ASCII TEMP path (docs/03_troubleshooting.md 1-1).
param([int]$H = 30, [string]$Designs = "")
$ErrorActionPreference = "Continue"
$root = if ($env:FIN_CAE_ROOT) { $env:FIN_CAE_ROOT } else { "C:\cfdwork\fin-housing-cae" }
$env:FIN_CAE_ROOT = $root
New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null
$env:TEMP = "C:\cfdwork\tmp"; $env:TMP = "C:\cfdwork\tmp"
$base = "$root\Experiment_09_Workbench_Cyclic"
$wb = "C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe"
$log = "$base\logs\run_p7_log.txt"
function Write-Log($m) { $s = "{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m; Add-Content -Path $log -Value $s -Encoding UTF8; $s }

if ($Designs) { $list = $Designs.Split(";") } else {
    $list = foreach ($t in 1, 2, 3) { foreach ($n in 8, 16, 24) { "$H,$t,$n" } }
}
Write-Log "P7 start H=$H designs $($list -join ' ')"

$env:EXP09_DESIGNS = $list -join ";"
Write-Log "geometry ..."
Start-Process $wb -ArgumentList '-B', '-R', "`"$base\scripts\wb_geometry_exp09.wbjn`"" -Wait
Write-Log "geometry done"

foreach ($d in $list) {
    $h, $t, $n = $d.Split(",")
    $tag = "H${h}_t${t}_N${n}"
    if (-not (Test-Path "$base\geometry\sector_$tag.stp")) { Write-Log "$tag : no STEP file, skipped"; continue }
    $env:EXP09_TAG = $tag; $env:EXP09_LEVELS = "base"; $env:EXP09_IMAGES = "0"; $env:EXP09_P7 = "1"
    Write-Log "$tag : solving ..."
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$base\scripts\wb_exp09.wbjn`"" -Wait
    Write-Log ("$tag : finished in {0:N1} min" -f $sw.Elapsed.TotalMinutes)
    Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(ANSYS261|AnsysWBU|SpaceClaim)$' } |
        ForEach-Object { Write-Log "  leftover process $($_.Name) $($_.Id) stopped"; Stop-Process -Id $_.Id -Force }
}
Write-Log "P7 end H=$H"
