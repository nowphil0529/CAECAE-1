# Experiment 02b campaign: H20, dT ~ 32 K, emissivity 0.1.
#   powershell -File run_campaign.ps1 -Cases "18:32.4,36:32"            (step 1a: cases #3, #4)
#   powershell -File run_campaign.ps1 -Cases "9:32.6,12:32,72:31.8"     (step 1b)
# On this laptop the user name is Korean: Fluent's internal Python cannot read a Korean working path
# ('utf-8' codec can't decode byte 0xc0), so USERPROFILE is pointed at C:\cfdwork for this process only:
# the Experiment 02 helpers then use C:\cfdwork\ansys-work\... (ASCII). TEMP/TMP ASCII for the licence.
param([string]$Cases = "18:32.4,36:32", [int]$Procs = 4)
$py = "$env:USERPROFILE\ansys-work\.venv\Scripts\python.exe"     # venv made with ANSYS CPython 3.10
$env:USERPROFILE = 'C:\cfdwork'
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$exp02 = Join-Path (Split-Path -Parent (Split-Path -Parent $here)) 'Experiment_02_Kim2013\scripts'
$log = Join-Path (Split-Path -Parent $here) 'logs\campaign_log.txt'
New-Item -ItemType Directory -Force (Split-Path -Parent $log) | Out-Null
function Write-Log($m) { $s = "{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m; Add-Content -Path $log -Value $s -Encoding UTF8; $s }

Write-Log "python $py, cases $Cases"
Push-Location $exp02
& $py fl_session.py start $Procs 3 | ForEach-Object { Write-Log $_ }
Pop-Location
foreach ($c in $Cases.Split(',')) {
    $n, $dt = $c.Split(':')
    Write-Log "START N=$n dT=$dt"
    & $py (Join-Path $here 'run_rad_case.py') $n $dt 2>&1 | ForEach-Object { Write-Log "$_" }
    Write-Log "END N=$n"
}
Write-Log "CAMPAIGN DONE ($Cases)"
