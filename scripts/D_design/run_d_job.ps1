# D-job (plan docs/해석계획/ANSYS_해석계획.md 6.2) for the CAECAE-1 worker:
#   1) steady-state thermal with the hand-calculation N and N + 2
#        N fails, N + 2 passes -> also N + 1;  both pass -> N - 1, N - 2, ... until one fails;
#        both fail -> N + 3, N + 4, ... until one passes, stop when the fin gap pi*55/N - t < 3.3 mm ("thermal fail")
#   2) cyclic modal with the smallest passing N
#   3) result.json (worker checks), summary.csv (plan 5.3 columns), modes.csv, mesh_quality.csv, images\, notes.md
# Every analysis step is a separate Workbench run (wb_d_step.wbjn) in <WorkDir>\<kind>_N<n>.
# Job params: d_id, H, t, N0 (hand calculation), size_mm, fin_t_div  (mesh rule: plan 3.2, from M00)
param([Parameter(Mandatory = $true)][string]$JobFile, [Parameter(Mandatory = $true)][string]$OutDir,
      [Parameter(Mandatory = $true)][string]$WorkDir)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\..\..\system\common.ps1"

$job = Read-JsonFile $JobFile
$pr = $job.params
$H = [double]$pr.H; $T = [double]$pr.t; $N0 = [int]$pr.N0
$size = [double]$pr.size_mm; $tdiv = [int]$pr.fin_t_div
$T_LIMIT = 100.0; $GAP_MIN = 3.3; $D_ROOT = 55.0; $RHO = 2700.0
New-Item -ItemType Directory -Force $OutDir, "$OutDir\images", "$OutDir\logs" | Out-Null
if ($pr.provisional -and -not $env:D_ALLOW_PROVISIONAL) {
    Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]@{ status = 'Provisional'; d_id = $pr.d_id
        notes = @('임시 메시 규칙으로 만든 작업 파일이라 돌리지 않았다. M00 규칙으로 make_d_jobs.ps1을 다시 돌려 만든 파일을 넣을 것.') })
    Write-Host 'provisional job file (mesh rule from M00 not set): not run'
    exit 1
}
$script:LogFile = Join-Path $OutDir 'logs\run_d_job.log'
function Say($m) { Write-Log $m; Write-Host $m }
function Get-Gap([int]$n) { [math]::PI * $D_ROOT / $n - $T }

$root = $env:CAE_ANSYS_ROOT
if (-not $root) { $root = @(Get-AnsysInstalls)[0].Root }
$wb = Join-Path $root 'Framework\bin\Win64\RunWB2.exe'
if (-not (Test-Path $wb)) { throw "RunWB2.exe not found under $root" }
# ANSYS version code (261 = 2026 R1, 252 = 2025 R2): the journal sets its script version from it, and for a
# version other than 2026 R1 the SpaceClaim script is copied with its API version changed (V261 -> V<code>)
$code = $env:CAE_ANSYS_CODE
if (-not $code -and $root -match 'v(\d{3})') { $code = $Matches[1] }
$env:CAE_ANSYS_CODE = $code
$scExtra = ''
if ($code -and $code -ne '261') {
    $scv = Join-Path $WorkDir "sc_d_sector_v$code.py"
    New-Item -ItemType Directory -Force $WorkDir | Out-Null
    $sc = [IO.File]::ReadAllText("$PSScriptRoot\sc_d_sector.py").Replace('API Version = V261', "API Version = V$code").Replace('SpaceClaim.Api.V261', "SpaceClaim.Api.V$code")
    [IO.File]::WriteAllText($scv, $sc, (New-Object Text.UTF8Encoding $false))
    $scExtra = "scfile=$scv`r`n"
}
if (Test-NonAsciiPath $env:TEMP) { New-Item -ItemType Directory -Force C:\cfdwork\tmp | Out-Null; $env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp' }
Say "job $($job.id): H $H t $T N0 $N0, mesh $size mm / fin thickness divisions $tdiv, ANSYS $env:CAE_ANSYS_NAME"

function Invoke-Step([string]$Kind, [int]$N, [string]$Extra = '') {
    $dir = Join-Path $WorkDir ("{0}_N{1}" -f $Kind, $N)
    if (Test-Path $dir) { Remove-Item -Recurse -Force $dir }
    New-Item -ItemType Directory -Force $dir | Out-Null
    $txt = "kind=$Kind`r`nH=$H`r`nt=$T`r`nN=$N`r`nsize_mm=$size`r`nfin_t_div=$tdiv`r`nstepdir=$dir`r`nscripts=$PSScriptRoot`r`nansys_code=$code`r`n$scExtra$Extra"
    Write-Utf8File (Join-Path $dir 'step.txt') $txt
    $env:D_STEP_FILE = Join-Path $dir 'step.txt'
    $t0 = Get-Date
    Say "  $Kind N$N ..."
    $p = Start-Process $wb -ArgumentList '-I', '-X', '-R', "`"$PSScriptRoot\wb_d_step.wbjn`"" -PassThru -WindowStyle Minimized
    if (-not $p.WaitForExit(90 * 60 * 1000)) { Say "  $Kind N$N : no end after 90 min, stopped"; Stop-Process -Id $p.Id -Force }
    Start-Sleep -Seconds 3
    Stop-AnsysProcesses -Since $t0 | Out-Null          # leftovers of this step only (student license = one session)
    $r = Read-JsonFile (Join-Path $dir 'mech_result.json')
    foreach ($f in 'wb_log.txt', 'sc_log.txt', 'mech_log.txt') {
        if (Test-Path (Join-Path $dir $f)) { Copy-Item (Join-Path $dir $f) (Join-Path $OutDir ("logs\{0}_N{1}_{2}" -f $Kind, $N, $f)) }
    }
    if (-not $r -or -not $r.ok) {
        $why = if ($r) { $r.error } else { 'no mech_result.json' }
        # logs\ is not committed (.gitignore): print the important lines so that run_stdout.txt carries them
        foreach ($f in 'wb_log.txt', 'mech_log.txt') {
            $lf = Join-Path $dir $f
            if (Test-Path $lf) {
                $ll = @(Get-Content $lf -ErrorAction SilentlyContinue)
                $fl = [array]::IndexOf($ll, @($ll | Where-Object { $_ -match 'FAILED' } | Select-Object -First 1)[0])
                $ex = if ($fl -ge 0) { $ll[([math]::Max(0, $fl - 12))..([math]::Min($ll.Count - 1, $fl + 25))] } else { $ll | Select-Object -Last 15 }
                Say "  --- $Kind N$N $f ($($ll.Count) lines) ---"
                $ex | ForEach-Object { Say "    $_" }
            } else { Say "  --- $Kind N$N $f missing ---" }
        }
        throw "$Kind N$N failed: $why (logs\${Kind}_N${N}_*.txt)"
    }
    $g = @{}
    foreach ($l in [IO.File]::ReadAllLines((Join-Path $dir 'geometry.txt'))) { $k, $v = $l -split '=', 2; if ($v) { $g[$k] = $v } }
    Set-Prop $r 'housing_mass_g' ([double]$g['sector_volume_m3'] * $N * $RHO * 1000)
    Set-Prop $r 'fin_mass_g' ([double]$g['fin_volume_m3'] * $N * $RHO * 1000)
    Set-Prop $r 'minutes' ([math]::Round(((Get-Date) - $t0).TotalMinutes, 1))
    Set-Prop $r 'stepdir' $dir
    return $r
}

$thermal = @{}
function Get-Thermal([int]$n) {
    if (-not $thermal.ContainsKey($n)) {
        $r = Invoke-Step 'thermal' $n
        Set-Prop $r 'thermal_pass' ([double]$r.Tmax_C -le $T_LIMIT)
        Set-Prop $r 'gap_mm' (Get-Gap $n)
        $thermal[$n] = $r
        Say ("    N{0}: Tmax {1:N3} C ({2}), gap {3:N2} mm, energy balance {4:N4} %, nodes {5}, {6} min" -f $n, $r.Tmax_C,
             $(if ($r.thermal_pass) { 'pass' } else { 'fail' }), $r.gap_mm, $r.energy_balance_pct, $r.nodes, $r.minutes)
    }
    return $thermal[$n]
}

$notes = @()
$status = 'Done'
$nMin = $null; $thermalFail = $false; $modal = $null
try {
  if ($pr.fixed_N) {
    # version-check job: one N, no search
    $nMin = [int]$pr.fixed_N
    $null = Get-Thermal $nMin
    $notes += $(if ($pr.fixed_N_note) { [string]$pr.fixed_N_note } else { "버전 확인 작업: N$nMin 고정 (탐색하지 않음)." })
  } else {
    $a = Get-Thermal $N0
    $b = Get-Thermal ($N0 + 2)
    if (-not $a.thermal_pass -and $b.thermal_pass) {
        $c = Get-Thermal ($N0 + 1)
        $nMin = if ($c.thermal_pass) { $N0 + 1 } else { $N0 + 2 }
    } elseif ($a.thermal_pass -and $b.thermal_pass) {
        $n = $N0
        while ($n -gt 3) {
            $r = Get-Thermal ($n - 1)
            if (-not $r.thermal_pass) { break }
            $n--
        }
        $nMin = $n
    } elseif (-not $a.thermal_pass -and -not $b.thermal_pass) {
        $n = $N0 + 3
        while ($true) {
            if ((Get-Gap $n) -lt $GAP_MIN) {
                $thermalFail = $true
                $notes += "N$n 은 핀 간격 $('{0:N2}' -f (Get-Gap $n)) mm < 3.3 mm 이라 멈춤: 열 탈락 (계획 6.2)."
                break
            }
            $r = Get-Thermal $n
            if ($r.thermal_pass) { $nMin = $n; break }
            $n++
        }
    } else {
        $notes += "N$N0 통과, N$($N0 + 2) 탈락: 핀이 많을수록 뜨거워지는 비정상 결과. 사람이 확인해야 함."
        $status = 'Anomaly'
    }
  }
    if ($nMin) {
        $gap = Get-Gap $nMin
        if ($gap -lt $GAP_MIN + 0.3) { $notes += "통과 최소 N$nMin 의 핀 간격 $('{0:N2}' -f $gap) mm: 3.3 mm에 가까움 (계획 7.7, h 보간 대상)." }
        $imgMode = if ($pr.images) { $pr.images } else { 'lowest' }     # lowest (one per harmonic index) / all / 0
        # job param modal_methods (optional): mesh stages for the modal, e.g. "Tet" (mech_d_modal.py; default = all)
        $mmExtra = if ($pr.modal_methods) { "`r`nmodal_methods=$($pr.modal_methods)" } else { '' }
        $modal = Invoke-Step 'modal' $nMin "images=$imgMode$mmExtra"
        Say ("    modal N{0}: lowest fin mode {1:N1} Hz (HI {2}) -> {3}; modes per HI {4}; nodes {5}; {6} min" -f $nMin,
             $modal.f_fin_min_Hz, $modal.f_fin_min_HI, $(if ($modal.modal_pass) { 'pass' } else { 'fail' }),
             $modal.modes_per_HI, $modal.nodes, $modal.minutes)
        if ($modal.mass_fraction_note) { $notes += "모달 유효 질량: $($modal.mass_fraction_note)" }
    }
} catch {
    Say "FAILED: $($_.Exception.Message)"
    $status = 'Failed'
    $notes += "실패: $($_.Exception.Message)"
}

# ---- mesh actually used (plan 3.3: section size enlarged / fin thickness cells reduced when over the limit)
$meshUsed = @(@($thermal.Values) + @($(if ($modal) { $modal })) | Where-Object { $_ } |
    ForEach-Object { '{0} mm / {1} cells{2}{3}' -f $_.mesh_size_used, $_.fin_t_div_used, $(if ($_.edge_hard -eq $false) { ' (body sizing only)' } else { '' }), $(if ($_.decomposition -eq 'ProgramControlled') { ' (ProgramControlled)' } elseif ($_.decomposition -eq 'Tet') { ' (tetrahedra)' } else { '' }) } | Sort-Object -Unique)
$first = '{0} mm / {1} cells' -f $size, [math]::Max($tdiv, [math]::Ceiling($T / $size - 1e-9))
$meshPerN = @(@($thermal.Keys | Sort-Object | ForEach-Object { '열 N{0}: {1} mm / {2}칸 ({3} 절점)' -f $_, $thermal[$_].mesh_size_used, $thermal[$_].fin_t_div_used, $thermal[$_].nodes }) + @($(if ($modal) { '모달 N{0}: {1} mm / {2}칸 ({3} 절점)' -f $nMin, $modal.mesh_size_used, $modal.fin_t_div_used, $modal.nodes })))
$notes += "N별 메시: $($meshPerN -join '; ')"
if ($meshUsed.Count -gt 1 -or ($meshUsed.Count -eq 1 -and $meshUsed[0] -ne $first)) {
    $notes += "메시: 기본 규칙($first) 대신 $($meshUsed -join ', ') 사용 (절점 한도 또는 메시 실패, 계획 3.3)."
}

# ---- outputs
$runBy = if ($env:CAE_WORKER) { $env:CAE_WORKER } else { $env:COMPUTERNAME }
$date = Get-Date -Format 'yyyy-MM-dd'
$rows = @('id,H_mm,t_mm,N,gap_mm,nodes,elements,Tmax_C,Tmax_location,energy_balance_pct,thermal_pass,f_fin_min_Hz,f_fin_min_HI,modal_pass,modes_per_HI,fin_mass_g,housing_mass_g,run_by,run_date')
foreach ($n in ($thermal.Keys | Sort-Object)) {
    $r = $thermal[$n]
    $loc = 'r {0:F2} mm z {1:F2} mm' -f $r.Tmax_r_mm, $r.Tmax_z_mm
    $m = if ($modal -and $n -eq $nMin) { $modal } else { $null }
    $rows += ('{0},{1},{2},{3},{4:F3},{5},{6},{7:F4},{8},{9:F4},{10},{11},{12},{13},{14},{15:F2},{16:F2},{17},{18}' -f
        $job.id, $H, $T, $n, $r.gap_mm, $r.nodes, $r.elements, $r.Tmax_C, $loc, $r.energy_balance_pct, $r.thermal_pass,
        $(if ($m) { '{0:F2}' -f $m.f_fin_min_Hz } else { '' }), $(if ($m) { $m.f_fin_min_HI } else { '' }),
        $(if ($m) { $m.modal_pass } else { '' }), $(if ($m) { $m.modes_per_HI } else { '' }),
        $r.fin_mass_g, $r.housing_mass_g, $runBy, $date)
}
Write-Utf8File (Join-Path $OutDir 'summary.csv') (($rows -join "`r`n") + "`r`n")
foreach ($n in $thermal.Keys) {
    $d = $thermal[$n].stepdir
    foreach ($img in 'temperature', 'mesh') {
        if (Test-Path "$d\$img.png") { Copy-Item "$d\$img.png" "$OutDir\images\thermal_N${n}_$img.png" }
    }
}
if ($modal) {
    Copy-Item "$($modal.stepdir)\modes.csv" "$OutDir\modes.csv"
    if (Test-Path "$($modal.stepdir)\mesh_quality.csv") { Copy-Item "$($modal.stepdir)\mesh_quality.csv" "$OutDir\mesh_quality.csv" }
    if (Test-Path "$($modal.stepdir)\images") { Copy-Item "$($modal.stepdir)\images\*" "$OutDir\images\" }
}

$tn = if ($nMin) { $thermal[$nMin] } else { $null }
$res = [ordered]@{
    status = $status; d_id = $pr.d_id; H_mm = $H; t_mm = $T; N0 = $N0; size_mm = $size; fin_t_div = $tdiv
    N_run = @($thermal.Keys | Sort-Object); N_min = $nMin; thermal_fail = $thermalFail
    Tmax_C_at_N_min = if ($tn) { $tn.Tmax_C } else { $null }
    f_fin_min_Hz = if ($modal) { $modal.f_fin_min_Hz } else { $null }
    f_fin_min_HI = if ($modal) { $modal.f_fin_min_HI } else { $null }
    modal_pass = if ($modal) { $modal.modal_pass } else { $null }
    modes_per_HI = if ($modal) { $modal.modes_per_HI } else { $null }
    fin_mass_g = if ($tn) { $tn.fin_mass_g } else { $null }
    housing_mass_g = if ($tn) { $tn.housing_mass_g } else { $null }
    nodes_max = (@($thermal.Values | ForEach-Object { [int]$_.nodes }) + @($(if ($modal) { [int]$modal.nodes }))) | Measure-Object -Maximum | ForEach-Object Maximum
    energy_balance_max_abs_pct = (@($thermal.Values | ForEach-Object { [math]::Abs([double]$_.energy_balance_pct) }) | Measure-Object -Maximum).Maximum
    mesh_used = $meshUsed
    ansys = $env:CAE_ANSYS_NAME; notes = $notes
}
Write-JsonFile (Join-Path $OutDir 'result.json') ([pscustomobject]$res)
$md = @("# $($job.id) 메모", '', "- 경우: H $H mm, t $T mm, 손계산 N$N0, 메시 $size mm / 핀 두께 $tdiv 칸",
        "- 돌린 N: $((@($thermal.Keys | Sort-Object)) -join ', '), 통과 최소 N: $(if ($nMin) { $nMin } else { '없음' })", '')
$md += @($notes | ForEach-Object { "- $_" })
if (-not $notes.Count) { $md += '- 바꾼 설정 없음' }
Write-Utf8File (Join-Path $OutDir 'notes.md') (($md -join "`r`n") + "`r`n")
Say "end: status $status, N_min $nMin"
if ($status -ne 'Done') { exit 1 }
exit 0
