# F03 job for the CAECAE-1 worker (plan 2.5): Fluent conjugate laminar forced convection of the lightest design,
# one sector + air. Builds the mesh (f03_mesh.py, pure Python), solves with PyFluent (f03_fluent.py), and writes
# result.json (worker checks), summary.csv, notes.md, images\ into the job output folder.
# PyFluent: uses $env:CAE_PYFLUENT_PYTHON, else %USERPROFILE%\ansys-work\.venv, else C:\cfdwork\cae-worker\pyfluent-venv;
# when none has ansys-fluent-core, creates C:\cfdwork\cae-worker\pyfluent-venv and pip-installs it (needs internet).
# Job params: H, t, N, scale (mesh density, 1 = base), domain (1 = plan size), processors,
#   model (laminar = plan 2.5 | sst), tu, tlen_mm (sst inlet turbulence), nose_mm (spinner length, 0 = flat front)
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"
$ErrorActionPreference = 'Continue'   # native tools (python, pip, py) write to stderr; PS 5.1 would stop on it. Failures are checked by exit code.
$job = Read-JsonFile $JobFile
$pr = $job.params
New-Item -ItemType Directory -Force $OutDir | Out-Null
$script:LogFile = Join-Path $OutDir 'run_f03.log'
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
function Say($m) { Write-Log $m; Write-Host $m }
$PYF_VERSION = '0.43.1'
$notes = @(); $status = 'Failed'; $r = $null
$scale = if ($pr.scale) { [double]$pr.scale } else { 1.0 }
$domain = if ($pr.domain) { [double]$pr.domain } else { 1.0 }
$nproc = if ($pr.processors) { [int]$pr.processors } else { 4 }
$model = if ($pr.model) { [string]$pr.model } else { 'laminar' }
$tu = if ($pr.tu) { [double]$pr.tu } else { 0.10 }
$tlen = if ($pr.tlen_mm) { [double]$pr.tlen_mm } else { 10.0 }
$nose = if ($pr.nose_mm) { [double]$pr.nose_mm } else { 0.0 }
$env:F03_MODEL = $model; $env:F03_TU = "$tu"; $env:F03_TLEN = "$($tlen / 1000.0)"
$tag = "s$($scale)_d$($domain)" + $(if ($model -ne 'laminar') { "_$model" } else { '' }) + $(if ($nose -gt 0) { "_nose$nose" } else { '' })

function Test-PyFluent([string]$py) {
    if (-not $py -or -not (Test-Path $py)) { return $false }
    & $py -c "import ansys.fluent.core" 2>$null
    return ($LASTEXITCODE -eq 0)
}

try {
    # ---- python with PyFluent
    $cands = @($env:CAE_PYFLUENT_PYTHON, (Join-Path $env:USERPROFILE 'ansys-work\.venv\Scripts\python.exe'),
               'C:\cfdwork\cae-worker\pyfluent-venv\Scripts\python.exe')
    $py = $cands | Where-Object { Test-PyFluent $_ } | Select-Object -First 1
    if (-not $py) {
        Say "PyFluent not found: creating C:\cfdwork\cae-worker\pyfluent-venv (ansys-fluent-core $PYF_VERSION)"
        $base = $null
        foreach ($v in '-3.11', '-3.12', '-3.13', '-3') {
            & py $v -c "import sys; print(sys.version)" 2>$null
            if ($LASTEXITCODE -eq 0) { $base = @('py', $v); break }
        }
        if (-not $base) {
            $pyexe = (Get-Command python -ErrorAction SilentlyContinue).Source
            if ($pyexe -and $pyexe -notmatch 'WindowsApps') { $base = @($pyexe) }
        }
        if (-not $base) { throw 'no Python found (install Python 3.11+ from python.org)' }
        $venv = 'C:\cfdwork\cae-worker\pyfluent-venv'
        if (Test-Path $venv) { Remove-Item -Recurse -Force $venv }
        $exe = $base[0]; $rest = @($base | Select-Object -Skip 1)
        & $exe @rest -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw 'python -m venv failed' }
        $py = "$venv\Scripts\python.exe"
        & $py -m pip install --disable-pip-version-check -q "ansys-fluent-core==$PYF_VERSION" *>> (Join-Path $OutDir 'pip_install.txt')
        if (-not (Test-PyFluent $py)) { throw "pip install ansys-fluent-core $PYF_VERSION failed (see pip_install.txt)" }
        Say "PyFluent installed: $py"
    }
    Say "python: $py"

    # ---- mesh
    $case = Join-Path $WorkDir 'case'
    if (Test-Path $case) { Remove-Item -Recurse -Force $case }
    New-Item -ItemType Directory -Force $case | Out-Null
    $minfo = & $py "$PSScriptRoot\f03_mesh.py" "$case\mesh.msh" $pr.H $pr.t $pr.N --scale $scale --domain $domain --nose $nose
    if ($LASTEXITCODE -ne 0) { throw 'f03_mesh.py failed' }
    $minfo = @($minfo)[-1]
    Write-Utf8File (Join-Path $OutDir 'mesh_info.json') ($minfo + "`r`n")
    Say "mesh: $minfo"
    $mi = $minfo | ConvertFrom-Json

    # ---- Fluent
    $t0 = Get-Date
    & $py "$PSScriptRoot\f03_fluent.py" $case $nproc *> (Join-Path $OutDir 'fluent_stdout.txt')
    $code = $LASTEXITCODE
    Stop-AnsysProcesses -Since $t0 | Out-Null
    foreach ($f in 'result.json', 'iterations.csv', 'f03_log.txt') { if (Test-Path "$case\$f") { Copy-Item "$case\$f" $OutDir -Force } }
    if (Test-Path "$case\images") { Copy-Item "$case\images" $OutDir -Recurse -Force }
    $r = Read-JsonFile "$case\result.json"
    if (-not $r) { throw "no result.json (python exit $code)" }
    if (-not $r.ok) { throw "Fluent run failed: $($r.error)" }
    if (-not $r.converged) { $notes += "반복 $($r.iterations)회에서 정상 수렴도, 평균 수렴 기준도 만족하지 못함" }
    else { $status = 'Done' }
} catch { $notes += "실패: $($_.Exception.Message)"; Say "FAILED: $($_.Exception.Message)" }

$res = [ordered]@{ status = $status; f_id = 'F03'; H_mm = $pr.H; t_mm = $pr.t; N = $pr.N; scale = $scale; domain = $domain
    model = $model; inlet_tu = $(if ($model -ne 'laminar') { $tu }); inlet_length_mm = $(if ($model -ne 'laminar') { $tlen }); spinner_mm = $nose
    cells = $(if ($mi) { $mi.cells }); ansys = $env:CAE_ANSYS_NAME; notes = $notes }
if ($r -and $r.ok) {
    foreach ($k in 'converged', 'convergence', 'iterations', 'Tmax_min_C', 'Tmax_maxval_C', 'h_all_min', 'h_all_max', 'Tmax_C', 'T_inner_avg_C', 'h_all', 'h_front_face', 'h_front_half', 'h_rear_half',
                   'h_sides', 'Q_all_W', 'q_in_sector_W', 'balance_pct', 'T_all_avg_C', 'A_all_mm2', 'p_inlet_Pa', 'minutes') { $res[$k] = $r.$k }
    $res['balance_abs_pct'] = [math]::Abs([double]$r.balance_pct)
    $rows = @('tag,model,spinner_mm,scale,domain,cells,iterations,Tmax_C,T_inner_avg_C,T_surface_avg_C,h_all,h_front_face,h_front_half,h_rear_half,balance_pct,minutes',
              ('{13},{14},{15},{0},{1},{2},{3},{4:F3},{5:F3},{6:F3},{7:F3},{8:F3},{9:F3},{10:F3},{11:F4},{12:F1}' -f $scale, $domain, $mi.cells,
               $r.iterations, [double]$r.Tmax_C, [double]$r.T_inner_avg_C, [double]$r.T_all_avg_C, [double]$r.h_all, [double]$r.h_front_face,
               [double]$r.h_front_half, [double]$r.h_rear_half, [double]$r.balance_pct, [double]$r.minutes, $tag, $model, $nose))
    Write-Utf8File (Join-Path $OutDir 'summary.csv') (($rows -join "`r`n") + "`r`n")
}
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$res)
$md = @('# F03 Fluent h 확인 메모', '',
        "- 경우: 최경량안 H $($pr.H) mm, t $($pr.t) mm, N$($pr.N). 메시 배율 $scale, 영역 배율 $domain (1 = 계획 2.5절: 입구 L 앞, 출구 3L 뒤, 바깥 반지름 핀 끝 2배)",
        $(if ($model -eq 'sst') { "- 민감도 확인: 흐름 k-ω SST 난류, 입구 난류 강도 $([math]::Round($tu * 100, 1)) %, 길이 척도 $tlen mm (계획 2.5절은 층류)" } else { '- 흐름: 층류 (계획 2.5절)' }),
        $(if ($nose -gt 0) { "- 민감도 확인: 앞면에 반타원 스피너(길이 $nose mm, 밑면 지름 55 mm, 단열) 추가. 스피너에 덮인 앞 덮개 면은 단열 (계획 2.5절은 평평한 앞면)" } else { '- 앞면: 평평한 앞 덮개 (계획 2.5절)' }),
        '- 모델: 핀 1개 조각 + 공기, 구조 육면체 격자(scripts/F03/f03_mesh.py), 정상 해석, 고체–공기 연성. 조각 양옆은 대칭(이 조각은 거울 대칭이라 정상해에서 주기 경계와 같음)',
        '- 조건: 입구 10 m/s 25 °C, 출구 0 Pa, 안쪽 열유속 24,163 W/m², 뒤 끝면·프레임(뒤쪽 r < 27.5 mm 원기둥) 단열. 공기 물성 50 °C 상수, Al k 167',
        '- h = Q / (A × (T면평균 − 25 °C)), 고체 쪽 면 기준',
        '- 수렴: Tmax 변화 0.01 K·열 수지 0.1 % 이내면 정상해(steady). 흐름이 진동해 그렇게 안 되면 반복 1500회 이후 마지막 1000회(50회마다 20개) 평균값을 쓴다(averaged: 앞뒤 절반 평균 Tmax 차이 0.5 K, 평균 열 수지 0.5 % 이내). 진동 폭은 Tmax_min/max, h_all_min/max')
if ($r -and $r.ok) { $md += ('- 결과 ({7}): Tmax {0:F2} °C, h 전체 {1:F2} W/m²K (앞 면 {2:F1}, 앞 절반 {3:F1}, 뒤 절반 {4:F1}), 반복 {5}, 열 수지 {6:F3} %' -f
                            [double]$r.Tmax_C, [double]$r.h_all, [double]$r.h_front_face, [double]$r.h_front_half, [double]$r.h_rear_half, $r.iterations, [double]$r.balance_pct, $r.convergence) }
foreach ($n in $notes) { $md += "- $n" }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
if ($status -ne 'Done') { exit 1 }
