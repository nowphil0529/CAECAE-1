# F04 job for the CAECAE-1 worker: runs run_f04.ps1 (rear end adiabatic vs h 49, lightest design) and writes
# result.json (worker checks), summary.csv, notes.md into the job output folder.
# Job params: H, t, N, size_mm, fin_t_div
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir | Out-Null
$status = 'Failed'; $notes = @()
try {
    & "$PSScriptRoot\run_f04.ps1" -OutDir $OutDir -WorkDir $WorkDir -H ([double]$pr.H) -T ([double]$pr.t) -N ([int]$pr.N) `
        -Size ([double]$pr.size_mm) -TDiv ([int]$pr.fin_t_div)
    if ($LASTEXITCODE -and $LASTEXITCODE -ne 0) { throw "run_f04.ps1 exit $LASTEXITCODE" }
    $status = 'Done'
} catch { $notes += "실패: $($_.Exception.Message)" }
$a = Read-JsonFile (Join-Path $OutDir 'logs\rear_adiabatic_mech_result.json')
$b = Read-JsonFile (Join-Path $OutDir 'logs\rear_h49_mech_result.json')
if ($status -eq 'Done' -and (-not $a -or -not $b)) { $status = 'Failed'; $notes += '결과 파일 없음' }
$res = [ordered]@{ status = $status; f_id = 'F04'; H_mm = $pr.H; t_mm = $pr.t; N = $pr.N; size_mm = $pr.size_mm; fin_t_div = $pr.fin_t_div
    Tmax_adiabatic_C = $(if ($a) { $a.Tmax_C }); Tmax_h49_C = $(if ($b) { $b.Tmax_C })
    Tmax_difference_K = $(if ($a -and $b) { [double]$b.Tmax_C - [double]$a.Tmax_C })
    T_inner_avg_adiabatic_C = $(if ($a) { $a.T_inner_avg_C }); T_inner_avg_h49_C = $(if ($b) { $b.T_inner_avg_C })
    nodes_max = $(if ($a -and $b) { [math]::Max([int]$a.nodes, [int]$b.nodes) })
    energy_balance_max_abs_pct = $(if ($a -and $b) { [math]::Max([math]::Abs([double]$a.energy_balance_pct), [math]::Abs([double]$b.energy_balance_pct)) })
    ansys = $env:CAE_ANSYS_NAME; notes = $notes }
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$res)
$md = @("# F04 뒤 끝면 단열 / h 49 비교 메모", '',
        "- 경우: 최경량안 H $($pr.H) mm, t $($pr.t) mm, N$($pr.N), 메시 $($pr.size_mm) mm / 핀 두께 $($pr.fin_t_div) 칸 (D 작업과 같은 형상·메시·하중)",
        '- 바꾼 것: 뒤 끝면(z = L, 벽 끝 + 핀 끝) 경계조건만. 단열(계획 기본) / 대류 h 49 W/m²K, 25 °C')
if ($a -and $b) {
    $md += ('- Tmax: 단열 {0:F3} °C, h 49 {1:F3} °C, 차이 {2:F3} K (계획 7.8 손계산 약 1 K)' -f [double]$a.Tmax_C, [double]$b.Tmax_C, ([double]$b.Tmax_C - [double]$a.Tmax_C))
    $md += ('- 안쪽 벽 평균: 단열 {0:F3} °C, h 49 {1:F3} °C' -f [double]$a.T_inner_avg_C, [double]$b.T_inner_avg_C)
}
foreach ($n in $notes) { $md += "- $n" }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
if ($status -ne 'Done') { exit 1 }
