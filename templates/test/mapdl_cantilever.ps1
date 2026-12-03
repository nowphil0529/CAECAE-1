# Test job with ANSYS: MAPDL batch run of templates\test\cantilever.inp, tip deflection vs beam theory.
# params: length_mm, b_mm, load_n, ndiv
# result.json: nodes, elements, tip_uy_mm, theory_mm, rel_error, status ("Done" when MAPDL finished normally)
param([string]$JobFile, [string]$OutDir, [string]$WorkDir)
$job = [IO.File]::ReadAllText($JobFile) | ConvertFrom-Json
$p = $job.params
$code = $env:CAE_ANSYS_CODE
$exe = Join-Path $env:CAE_ANSYS_ROOT "ansys\bin\winx64\ANSYS$code.exe"
if (-not (Test-Path $exe)) { Write-Output "MAPDL not found: $exe"; exit 2 }

$run = Join-Path $WorkDir 'mapdl'
New-Item -ItemType Directory -Force $run | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'cantilever.inp') $run
$np = [Math]::Max(1, [Math]::Min(2, [int]$env:CAE_CORES))
$margs = @('-b', '-smp', '-np', "$np", '-j', 'cant', '-dir', $run, '-i', (Join-Path $run 'cantilever.inp'), '-o', (Join-Path $run 'cant.out'),
          '-LBEAM', "$($p.length_mm)", '-BSEC', "$($p.b_mm)", '-PLOAD', "$($p.load_n)", '-NDIV', "$($p.ndiv)")
Write-Output "running $exe ($env:CAE_ANSYS_NAME) in $run"
$proc = Start-Process $exe -ArgumentList $margs -WorkingDirectory $run -PassThru -Wait -WindowStyle Hidden
Write-Output "MAPDL exit code $($proc.ExitCode)"

$out = Join-Path $run 'cant.out'
$csv = Join-Path $run 'cantilever_result.csv'
$finished = (Test-Path $out) -and ((Get-Content $out -Raw) -match 'NORMAL COMPLETION|RUN COMPLETED|END OF INPUT')
if (Test-Path $out) { Copy-Item $out (Join-Path $OutDir 'mapdl_output.txt') }
if (-not (Test-Path $csv)) { Write-Output 'result csv not written'; exit 3 }

$v = ((Get-Content $csv | Select-Object -First 1) -split ',') | ForEach-Object { [double]$_.Trim() }
$E = 200000.0; $I = [math]::Pow([double]$p.b_mm, 4) / 12.0
$theory = -[double]$p.load_n * [math]::Pow([double]$p.length_mm, 3) / (3 * $E * $I)
$res = [ordered]@{
    nodes = [int]$v[0]; elements = [int]$v[1]; tip_uy_mm = $v[2]; theory_mm = $theory
    rel_error = ($v[2] - $theory) / $theory
    status = $(if ($finished) { 'Done' } else { 'NotFinished' })
    ansys = $env:CAE_ANSYS_NAME
}
[IO.File]::WriteAllText((Join-Path $OutDir 'result.json'), (ConvertTo-Json $res), (New-Object Text.UTF8Encoding $false))
Write-Output ("tip {0:G6} mm, theory {1:G6} mm" -f $v[2], $theory)
exit 0
