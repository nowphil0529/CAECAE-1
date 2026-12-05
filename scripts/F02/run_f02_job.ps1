# F02 job (plan docs/해석계획/ANSYS_해석계획.md 2.3, 2.4, 6.1) for the CAECAE-1 worker, lightest design, NO fillet:
#   per mesh level: thermal -> thermal stress (imported temperature) -> modal WITH pre-stress, + modal WITHOUT
#   pre-stress on the same mesh (wb_f02_level.wbjn + mech_f02.py, one Workbench session per level)
#   several levels (default 1.25:2, 0.8:3, 0.625:4 = M00 levels) so that the stress paths show which part of
#   the fin-root corner converges (flat) and which keeps growing (singular), plan 2.3 "Path"
# Job params: f_id, d_id, H, t, N, levels ("size_mm:fin_t_div,..."), modes (per harmonic index)
# Outputs: result.json (worker checks), summary.csv (one row per level), notes.md,
#          levels\L<size>_{level_result.json, modes_prestress.csv, modes_free.csv, path_*.csv, mesh_quality.csv},
#          images\L<size>_*.png, logs\
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"

$job = Read-JsonFile $JobFile
$pr = $job.params
$H = [double]$pr.H; $T = [double]$pr.t; $N = [int]$pr.N
$levels = if ($pr.levels) { [string]$pr.levels } else { '1.25:2,0.8:3,0.625:4' }
$modes = if ($pr.modes) { [int]$pr.modes } else { 6 }
New-Item -ItemType Directory -Force $OutDir, "$OutDir\images", "$OutDir\logs", "$OutDir\levels" | Out-Null
$script:LogFile = Join-Path $OutDir 'logs\run_f02_job.log'
function Say($m) { Write-Log $m; Write-Host $m }

$root = $env:CAE_ANSYS_ROOT
if (-not $root) { $root = @(Get-AnsysInstalls)[0].Root }
$wb = Join-Path $root 'Framework\bin\Win64\RunWB2.exe'
if (-not (Test-Path $wb)) { throw "RunWB2.exe not found under $root" }
$code = $env:CAE_ANSYS_CODE
if (-not $code -and $root -match 'v(\d{3})') { $code = $Matches[1] }
$env:CAE_ANSYS_CODE = $code
$dscripts = [IO.Path]::GetFullPath("$PSScriptRoot\..\D_design")
$scExtra = ''
if ($code -and $code -ne '261') {     # same as run_d_job.ps1: SpaceClaim API version of the installed ANSYS
    New-Item -ItemType Directory -Force $WorkDir | Out-Null
    $scv = Join-Path $WorkDir "sc_d_sector_v$code.py"
    $sc = [IO.File]::ReadAllText("$dscripts\sc_d_sector.py").Replace('API Version = V261', "API Version = V$code").Replace('SpaceClaim.Api.V261', "SpaceClaim.Api.V$code")
    [IO.File]::WriteAllText($scv, $sc, (New-Object Text.UTF8Encoding $false))
    $scExtra = "scfile=$scv`r`n"
}
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
Say "job $($job.id): $($pr.d_id) H $H t $T N $N, levels $levels, modes per HI $modes, ANSYS $env:CAE_ANSYS_NAME"

# report screenshots (task F06): job param capture = 1 -> mech_capture.py runs inside the Mechanical script
if ($pr.capture) { $env:CAE_CAPTURE = '1'; $env:CAE_CAPTURE_FILE = [IO.Path]::GetFullPath("$PSScriptRoot\mech_capture.py") } else { $env:CAE_CAPTURE = '0' }
$res = @()
$status = 'Done'
$notes = @()
foreach ($lv in ($levels -split ',')) {
    $size, $tdiv = $lv.Split(':')
    $tag = 'L' + $size
    $dir = Join-Path $WorkDir $tag
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force $dir | Out-Null
    Write-Utf8File "$dir\step.txt" ("H=$H`r`nt=$T`r`nN=$N`r`nsize_mm=$size`r`nfin_t_div=$tdiv`r`nmodes=$modes`r`nstepdir=$dir`r`n" +
                                    "scripts=$PSScriptRoot`r`ndscripts=$dscripts`r`nedge_hard=1`r`nansys_code=$code`r`n$scExtra" +
                                    "figs=$(if ($tag -eq 'L1.25') { 1 } else { 0 })`r`n")
    $env:D_STEP_FILE = "$dir\step.txt"
    $t0 = Get-Date
    Say "level $size mm / fin thickness $tdiv ..."
    $p = Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$PSScriptRoot\wb_f02_level.wbjn`"" -PassThru -WindowStyle Minimized
    if (-not $p.WaitForExit(120 * 60 * 1000)) { Say "  no end after 120 min, stopped"; Stop-Process -Id $p.Id -Force }
    Start-Sleep -Seconds 3
    Stop-AnsysProcesses -Since $t0 | Out-Null
    foreach ($f in 'wb_log.txt', 'sc_log.txt', 'mech_log.txt') { if (Test-Path "$dir\$f") { Copy-Item "$dir\$f" "$OutDir\logs\${tag}_$f" } }
    Get-ChildItem $dir -File | Where-Object { $_.Name -match '^(level_result\.json|mesh_quality\.csv|modes_.*\.csv|path_.*\.csv|geometry\.txt)$' } |
        ForEach-Object { Copy-Item $_.FullName "$OutDir\levels\${tag}_$($_.Name)" }
    if (Test-Path "$dir\images") { Get-ChildItem "$dir\images" | ForEach-Object { Copy-Item $_.FullName "$OutDir\images\${tag}_$($_.Name)" } }
    $r = Read-JsonFile "$dir\level_result.json"
    $min = [math]::Round(((Get-Date) - $t0).TotalMinutes, 1)
    if ($r -and $r.ok) {
        Set-Prop $r 'minutes' $min
        Set-Prop $r 'level' $tag
        $res += $r
        $fmt = '  {0} min: nodes {1}, Tmax {2:F4} C, balance {3:F4} %, wall mid (no corner) {4:F3} MPa, max {5:F1} MPa, ' +
               'f free {6:F2} Hz, f pre-stress {7:F2} Hz (HI {8}), change {9:F4} %'
        Say ($fmt -f $min, $r.nodes, $r.Tmax_C, $r.energy_balance_pct, $r.seqv_wall_mid_nocorner_avg_MPa, $r.seqv_max_avg_MPa,
             $r.f_fin_min_free_Hz, $r.f_fin_min_prestress_Hz, $r.f_fin_min_prestress_HI, $r.f_change_pct)
    } else {
        $why = if ($r) { if ($r.skipped) { $r.skipped } else { $r.error } } else { 'no level_result.json' }
        Say "  $min min: NOT solved: $why"
        # logs\ is not committed (.gitignore): print the important lines so that run_stdout.txt carries them
        foreach ($f in 'wb_log.txt', 'mech_log.txt') {
            if (Test-Path "$dir\$f") {
                $ll = @(Get-Content "$dir\$f" -ErrorAction SilentlyContinue)
                $fl = [array]::IndexOf($ll, @($ll | Where-Object { $_ -match 'FAILED' } | Select-Object -First 1)[0])
                $ex = if ($fl -ge 0) { $ll[([math]::Max(0, $fl - 12))..([math]::Min($ll.Count - 1, $fl + 25))] } else { $ll | Select-Object -Last 12 }
                Say "  --- $f ($($ll.Count) lines) ---"
                $ex | ForEach-Object { Say "    $_" }
            } else { Say "  --- $f missing ---" }
        }
        $notes += "$tag 실패: $why (logs\${tag}_*.txt)"
        $status = 'Failed'
    }
}

$runBy = if ($env:CAE_WORKER) { $env:CAE_WORKER } else { $env:COMPUTERNAME }
$date = Get-Date -Format 'yyyy-MM-dd'
$cols = 'level', 'size_mm', 'fin_t_div', 'nodes', 'elements', 'Tmax_C', 'energy_balance_pct', 'seqv_wall_mid_nocorner_avg_MPa',
        'seqv_wall_mid_avg_MPa', 'seqv_fin_root_mid_avg_MPa', 'seqv_max_avg_MPa', 'seqv_max_unavg_MPa', 'seqv_max_r_mm', 'seqv_max_z_mm',
        'uz_front_absmax_mm', 'ur_fin_tip_absmax_mm', 'path_wallsurf_end_MPa', 'path_wallthru_max_MPa', 'path_finside_max_MPa',
        'path_rootline_max_MPa', 'f_fin_min_free_Hz', 'f_fin_min_free_HI', 'f_fin_min_prestress_Hz', 'f_fin_min_prestress_HI',
        'f_change_pct', 'f_change_fin_modes_min_pct', 'f_change_fin_modes_max_pct', 'modal_pass_prestress', 'minutes'
$rows = @(($cols + 'run_by', 'run_date') -join ',')
foreach ($r in $res) { $rows += ((@($cols | ForEach-Object { Get-Prop $r $_ '' }) + $runBy, $date) -join ',') }
Write-Utf8File (Join-Path $OutDir 'summary.csv') (($rows -join "`r`n") + "`r`n")

$last = if ($res.Count) { $res[-1] } else { $null }
$out = [ordered]@{
    status = $status; f_id = $pr.f_id; d_id = $pr.d_id; H_mm = $H; t_mm = $T; N = $N; levels = $levels; modes_per_HI = $modes
    levels_done = @($res | ForEach-Object { $_.level })
    nodes_max = if ($res.Count) { (@($res | ForEach-Object { [int]$_.nodes }) | Measure-Object -Maximum).Maximum } else { $null }
    energy_balance_max_abs_pct = if ($res.Count) { (@($res | ForEach-Object { [math]::Abs([double]$_.energy_balance_pct) }) | Measure-Object -Maximum).Maximum } else { $null }
    Tmax_C = if ($last) { $last.Tmax_C } else { $null }
    seqv_wall_mid_nocorner_avg_MPa = if ($last) { $last.seqv_wall_mid_nocorner_avg_MPa } else { $null }
    f_fin_min_free_Hz = if ($last) { $last.f_fin_min_free_Hz } else { $null }
    f_fin_min_prestress_Hz = if ($last) { $last.f_fin_min_prestress_Hz } else { $null }
    f_change_pct = if ($last) { $last.f_change_pct } else { $null }
    ansys = $env:CAE_ANSYS_NAME; notes = $notes
}
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$out)
$md = @("# $($job.id) 메모", '',
        "- 경우: $($pr.d_id) H $H mm, t $T mm, N$N, 필렛 없음. 메시 단계 $levels, 조화 지수마다 모드 $modes 개",
        "- 해석: 열해석 → 열응력(온도 가져오기, 뒤 벽 끝면 고정) → 예응력 모달 + 같은 메시의 예응력 없는 모달",
        "- 응력 경로 4개(길이 중앙 벽 표면, 핀 옆면, 벽 두께, 핀 뿌리 선): levels\L*_path_*.csv")
$md += @($notes | ForEach-Object { "- $_" })
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
Say "end: status $status"
if ($status -ne 'Done') { exit 1 }
exit 0
