# Copies a finished D job from results/<queue id>/ (origin/main) into ANSYS분석결과/<작업ID>_H<H>_t<t>/ in the
# format of the plan (docs/해석계획/ANSYS_해석계획.md 5) and the report checklist
# (docs/해석계획/리포트용_결과_체크리스트.md 0, 2.2): README title table, notes (Tmax location, modal fail
# details, mesh used, Workbench project location), and one line in ANSYS분석결과/README.md.
#   organize_d_result.ps1 -Id D18_H40_t3.4_N11_all [-Shape "이웃 핀이 원주 방향으로 휨 ..."] [-By "nowphil0529 (재필)"]
# Run in the dev clone (C:\cfdwork\CAECAE-1); it does not commit.
param([Parameter(Mandatory = $true)][string]$Id, [string]$Shape = '', [string]$By = 'nowphil0529 (재필)')
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$repo = [IO.Path]::GetFullPath("$PSScriptRoot\..\..")
function G([string[]]$a) { $r = Invoke-Git $repo $a; if ($r.Code -ne 0) { throw "git $($a -join ' '): $($r.Out)" }; return ($r.Out -join "`n") }
G @('fetch', '-q', 'origin', 'main') | Out-Null

$res = G @('show', "origin/main:results/$Id/result.json") | ConvertFrom-Json
$meta = G @('show', "origin/main:results/$Id/run_meta.json") | ConvertFrom-Json
$p = $Id.Split('_')
# a re-run job (D10b_..._modalfix) is organized under its design id (result.json d_id): D10_H25_t1.7
if ($res.d_id) { $p[0] = [string]$res.d_id }
$folderName = '{0}_{1}_{2}' -f $p[0], $p[1], $p[2]                      # D18_H40_t3.4
$dst = Join-Path $repo "ANSYS분석결과\$folderName"
if (Test-Path $dst) { throw "$dst exists (plan 5.1: a re-run goes to a new folder with _재해석2)" }

# files: everything in results/<id>/ except the worker's console copy
$tmp = Join-Path $env:TEMP "org_$Id"
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
New-Item -ItemType Directory -Force $tmp | Out-Null
$zip = Join-Path $tmp 'r.zip'
$r = Invoke-Git $repo @('archive', '--format=zip', "--output=$zip", 'origin/main', "results/$Id")
if ($r.Code -ne 0) { throw "git archive failed: $($r.Out)" }
Expand-Archive $zip -DestinationPath $tmp
New-Item -ItemType Directory -Force $dst | Out-Null
Get-ChildItem (Join-Path $tmp "results\$Id") | Where-Object { $_.Name -notin @('run_stdout.txt', 'run_stderr.txt') } |
    Copy-Item -Destination $dst -Recurse
Remove-Item -Recurse -Force $tmp

# values
$rows = @(Import-Csv (Join-Path $dst 'summary.csv'))
$nm = $res.N_min
$row = $rows | Where-Object { [int]$_.N -eq $nm } | Select-Object -First 1
$t0 = (ConvertFrom-Iso $meta.started).ToLocalTime(); $t1 = (ConvertFrom-Iso $meta.ended).ToLocalTime()
$f = $res.f_fin_min_Hz
$modal = if ($null -eq $f) { '모달 안 함' } elseif ($res.modal_pass) { '모달 통과 (가장 낮은 핀 모드 {0:N1} Hz, 조화 지수 {1})' -f $f, $res.f_fin_min_HI } else { '**모달 탈락** (가장 낮은 핀 모드 {0:N1} Hz < 1,662 Hz, 조화 지수 {1})' -f $f, $res.f_fin_min_HI }
$therm = if ($res.thermal_fail) { '**열 탈락** (핀 간격 3.3 mm까지 올려도 100 °C 초과)' } else { '열 통과 최소 N{0} (Tmax {1:N2} °C)' -f $nm, [double]$res.Tmax_C_at_N_min }
$verdict = "$therm, $modal"
$meshUsed = (@($res.mesh_used) -join ', ')
$meshDefault = '{0} mm / {1} cells' -f $res.size_mm, [math]::Max([int]$res.fin_t_div, [math]::Ceiling([double]$res.t_mm / [double]$res.size_mm - 1e-9))
$changed = if (@($res.mesh_used).Count -eq 1 -and @($res.mesh_used)[0] -eq $meshDefault) { "없음. 쓴 메시: $meshUsed (기본 규칙)" } elseif (@($res.mesh_used) -notcontains $meshDefault) { "메시: 기본 규칙($meshDefault) 대신 모든 N에서 계획 3.3 대체 규칙 사용 — $meshUsed. N별 내용은 notes.md" } else { "메시: 기본 규칙($meshDefault) 외에 계획 3.3 대체 규칙 사용 — $meshUsed. N별 내용은 notes.md" }

# Tmax location in words (checklist D-2)
$locWords = ''
if ($row) {
    $m = [regex]::Match($row.Tmax_location, 'r ([0-9.]+) mm z ([0-9.]+) mm')
    if ($m.Success) {
        $rr = [double]$m.Groups[1].Value; $zz = [double]$m.Groups[2].Value
        $where = if ([math]::Abs($rr - 24.75) -lt 0.05) { '벽 안쪽 면' } elseif ([math]::Abs($rr - 27.5) -lt 0.05) { '벽 바깥 면(핀 뿌리 높이)' } elseif ($rr -gt 27.5) { '핀' } else { '벽 속' }
        $end = if ([math]::Abs($zz - 60.5) -lt 0.05) { '뒤 끝(z = 60.5 mm, 단열인 뒤 끝면 쪽)' } elseif ($zz -lt 3) { '앞 덮개 쪽' } else { "z = $zz mm" }
        $locWords = "$where, $end (r $rr mm, z $zz mm)"
    }
}

# modal details (checklist D-3, D-4)
$modalNotes = @()
if ($null -ne $f) {
    $modes = @(Import-Csv (Join-Path $dst 'modes.csv'))
    $lo = $modes | Where-Object { [int]$_.harmonic_index -eq [int]$res.f_fin_min_HI } | Sort-Object { [double]$_.freq_Hz } | Select-Object -First 1
    $perHI = $modes | Where-Object { $_.type -eq 'fin' } | Group-Object harmonic_index | ForEach-Object { ($_.Group | Sort-Object { [double]$_.freq_Hz } | Select-Object -First 1) }
    $range = '{0:N0}~{1:N0} Hz' -f (($perHI | ForEach-Object { [double]$_.freq_Hz }) | Measure-Object -Minimum -Maximum).Minimum, (($perHI | ForEach-Object { [double]$_.freq_Hz }) | Measure-Object -Minimum -Maximum).Maximum
    $plate = 798.8e3 * [double]$res.t_mm / ([double]$res.H_mm * [double]$res.H_mm)
    $pct = (($f / $plate) - 1) * 100       # computed first: '-f' binds tighter than '*' (string * 100 = repeated text)
    $modalNotes += ('가장 낮은 핀 모드: 조화 지수 {0}, 핀 끝/벽 변위 비 {1:N1}. 조화 지수별 가장 낮은 핀 모드 범위 {2}. 판 식 f = 798.8e3·t/H² = {3:N0} Hz 대비 {4:+0.0;-0.0} %.' -f $res.f_fin_min_HI, [double]$lo.tip_wall_ratio, $range, $plate, $pct)
    if ($Shape) { $modalNotes += "모드 모양: $Shape" }
    if ($f -lt 1662) {
        $modalNotes += '메시 재확인(계획 3.2, 체크리스트 D-4): 하지 않음. 1.25 mm 메시는 진동수를 약 0.4 % 높게 준다(M00). 더 촘촘한 메시는 더 낮은 값을 주므로 탈락 판정은 바뀌지 않는다.'
    } elseif ($f -lt 1670) {
        $modalNotes += '**메시 재확인 필요**(계획 3.2): 1,662~1,670 Hz. 1.25 mm 메시는 진동수를 약 0.4 % 높게 주므로 더 촘촘한 메시에서 탈락할 수 있다.'
    }
}

# notes.md (add)
$add = @('', '## 정리할 때 추가 (organize_d_result.ps1)', '',
    "- Tmax 위치(N$nm): $locWords",
    "- 쓴 메시: $meshUsed (기본 규칙: 1.25 mm, 핀 두께 max(2, ⌈t/1.25⌉)칸, 모든 모서리 Hard)")
$add += @($modalNotes | ForEach-Object { "- $_" })
$add += "- Workbench 프로젝트(올리지 않음): $($meta.computer) 노트북 $($meta.local_work_dir)\<thermal|modal>_N<N>\wb_project\d_step.wbpj. S01·리포트 그림이 끝날 때까지 지우지 않는다(체크리스트 0-3)."
$add += '- 온도 그림 색 범위 고정(25~100 °C, 체크리스트 D-1): 아직 없음. 최경량안 후보와 가장 무거운 통과안은 S01 때 다시 찍는다.'
Add-Content -Path (Join-Path $dst 'notes.md') -Value ($add -join "`r`n") -Encoding UTF8

# README.md (plan 5.2)
$nRun = (@($res.N_run) -join ', ')
$readme = @"
# $($p[0]) $($p[1]) $($p[2]) 열해석·모달 결과

| 항목 | 값 |
|---|---|
| 작업ID | $($p[0]) |
| 경우 | $($p[1].Insert(1, '')) mm, $($p[2]) mm, 손계산 N$($res.N0) → 돌린 N: $nRun |
| 해석 종류 | 열해석 (N 찾기), 모달 (N$nm, 순환 대칭, 조화 지수 0~$([int][math]::Floor($nm / 2)), 조화 지수마다 $($res.modes_per_HI)개) |
| 올린 사람 | $By |
| 해석한 날짜·시각 | $('{0:yyyy-MM-dd HH:mm} ~ {1:HH:mm}' -f $t0, $t1) (걸린 시간 $([math]::Round($meta.minutes)) 분) |
| 올린 날짜 | $(Get-Date -Format 'yyyy-MM-dd') |
| 노트북 / ANSYS 버전 | $($meta.computer) (작업자 $($meta.worker)) / ANSYS Student $($meta.ansys) |
| 돌린 방법 | queue ($Id), 원본 ``results/$Id/``, 스크립트 main $($meta.main_commit) |
| 판정 | $verdict |
| 핀 무게 / 하우징 무게 (N$nm) | $('{0:N1} g / {1:N1} g' -f [double]$res.fin_mass_g, [double]$res.housing_mass_g) |
| Tmax 위치 | $locWords |
| 올린 파일 | summary.csv, modes.csv, mesh_quality.csv, images/, notes.md, result.json, run_meta.json |
| 바꾼 설정 | $changed |
"@
Write-Utf8File (Join-Path $dst 'README.md') ($readme.Replace("`r`n", "`n").Replace("`n", "`r`n"))

# results list line
$list = Join-Path $repo 'ANSYS분석결과\README.md'
$line = "| $($p[0]) | $($p[0]) $($p[1]) $($p[2]) 열해석·모달 결과 | $($p[1]), $($p[2]), N_min $nm | $By | $(Get-Date -Format 'yyyy-MM-dd') | $($verdict.Replace('**','')) | [$folderName]($folderName/) |"
$txt = [IO.File]::ReadAllText($list, [Text.Encoding]::UTF8).TrimEnd() + "`n" + $line + "`n"
Write-Utf8File $list $txt
Write-Host "organized: $dst"
Write-Host "  $verdict"
