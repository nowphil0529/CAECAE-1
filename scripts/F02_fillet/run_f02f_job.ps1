# F02 fillet job for the CAECAE-1 worker: runs run_f02f.ps1 (lightest design, fin-root fillet R cases, thermal stress
# only) and writes result.json (worker checks), summary.csv (one row per case), notes.md.
# Job params: H, t, N, cases ("tag:size_mm:fin_t_div:fillet_mm:fillet_div:modal,..."; empty = run_f02f.ps1 default)
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir | Out-Null
# report screenshots (task F06): job param capture = 1 -> mech_capture.py runs inside the Mechanical script
if ($pr.capture) { $env:CAE_CAPTURE = '1'; $env:CAE_CAPTURE_FILE = [IO.Path]::GetFullPath("$PSScriptRoot\..\F02\mech_capture.py") } else { $env:CAE_CAPTURE = '0' }
$notes = @()
try {
    & "$PSScriptRoot\run_f02f.ps1" -OutDir $OutDir -WorkDir $WorkDir -H ([double]$pr.H) -T ([double]$pr.t) -N ([int]$pr.N) `
        -Cases ([string]$pr.cases)
} catch { $notes += "실행 오류: $($_.Exception.Message)" }
$keys = 'nodes', 'Tmax_C', 'seqv_fin_root_mid_avg_MPa', 'seqv_fin_root_mid_unavg_MPa', 'seqv_wall_mid_nocorner_avg_MPa',
        'seqv_wall_mid_avg_MPa', 'path_seqv_max_MPa', 'seqv_max_avg_MPa', 'uz_front_absmax_mm', 'ur_fin_tip_absmax_mm', 'energy_balance_pct'
$rows = @('case,fillet_mm,fillet_div,size_mm,fin_t_div,ok,' + ($keys -join ','))
$ok = 0; $all = 0; $nodesMax = 0; $ebMax = 0.0
foreach ($f in @(Get-ChildItem (Join-Path $OutDir 'cases') -Filter '*_level_result.json' -ErrorAction SilentlyContinue | Sort-Object Name)) {
    $r = Read-JsonFile $f.FullName
    $tag = $f.Name -replace '_level_result\.json$', ''
    $all++
    if ($r.ok) { $ok++; $nodesMax = [math]::Max($nodesMax, [int]$r.nodes); $ebMax = [math]::Max($ebMax, [math]::Abs([double]$r.energy_balance_pct)) }
    else { $notes += "$tag 실패: $($r.error)" }
    $rows += ("{0},{1},{2},{3},{4},{5}," -f $tag, $r.fillet_mm, $r.fillet_div, $r.size_mm, $r.fin_t_div, [bool]$r.ok) +
             (($keys | ForEach-Object { $r.$_ }) -join ',')
}
Write-Utf8File (Join-Path $OutDir 'summary.csv') (($rows -join "`r`n") + "`r`n")
$status = if ($all -gt 0 -and $ok -eq $all) { 'Done' } else { 'Failed' }
if ($all -eq 0) { $notes += '결과 없음 (cases\*_level_result.json)' }
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject][ordered]@{ status = $status; f_id = 'F02'; part = 'fillet'
    H_mm = $pr.H; t_mm = $pr.t; N = $pr.N; cases_ok = $ok; cases_run = $all; nodes_max = $nodesMax
    energy_balance_max_abs_pct = $ebMax; ansys = $env:CAE_ANSYS_NAME; notes = $notes })
$md = @('# F02 필렛 비교 메모 (열응력만)', '',
        "- 경우: 최경량안 H $($pr.H) mm, t $($pr.t) mm, N$($pr.N). 핀 뿌리 필렛 R = 0 (기준), 0.5t, t",
        '- 필렛: 단면에서 핀 옆면과 벽 바깥 원에 접하는 원호 (scripts/F02_fillet/sc_f02f_sector.py). 필렛 원호 분할 수 2, 4, 8, 16으로 세분화 수렴 확인',
        '- 해석: 열해석(온도장 입력용, 판정에 쓰지 않음) → 열응력(온도 가져오기, 뒤 벽 끝면 고정). 예응력 모달 없음 (계획 2.3)',
        '- 값: 핀 뿌리(필렛 포함) 길이 30~70 % 최대 seqv_fin_root_mid, 길이 중앙 경로 cases\*_path_root.csv (핀 옆면 → 뿌리/필렛 → 벽 표면)',
        "- 케이스 $ok / $all 성공")
foreach ($n in $notes) { $md += "- $n" }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
if ($status -ne 'Done') { exit 1 }
