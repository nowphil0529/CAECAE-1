# Experiment 02 campaign: 3D CFD of the H = 20 mm heat sinks at the lowest, middle and highest
# measured dT of Kim et al. (2013) Table 2, then a mesh-sensitivity check (scale 0.75).
# Each run_case.py call reads its mesh fresh; results go to <run>\cases\<tag>\results.csv.
$work = Join-Path $env:USERPROFILE 'ansys-work'          # ASCII-only venv + Fluent run folder
$py = "$work\.venv\Scripts\python.exe"
Set-Location $PSScriptRoot
$log = "$work\exp02_run\campaign_log.txt"
$runs = @(
    @('3D_H20_N9',  '12.4 32.6 49.6'),
    @('3D_H20_N12', '12.9 32 49.3'),
    @('3D_H20_N18', '12.7 32.4 48.8'),
    @('3D_H20_N36', '12.9 32 47.4'),
    @('3D_H20_N72', '12.5 31.8 47.6'),
    @('3D_H20_N18_s0.75', '32.4'),
    @('3D_H20_N72_s0.75', '31.8')
)
foreach ($r in $runs) {
    $tag = $r[0]
    if ($tag -like '*_s0.75' -and -not (Test-Path "$work\exp02_run\cases\$tag\mesh.msh")) {
        $n = ($tag -split '_N')[1] -replace '_s0.75', ''
        & $py make_meshes3d.py $n --scale 0.75 | Out-File -Append $log
    }
    "$(Get-Date -Format s) START $tag" | Out-File -Append $log
    & $py run_case.py $tag ($r[1] -split ' ') 2>&1 | Select-String -Pattern '^\{|Error|Traceback|Exception' | Out-File -Append $log
    "$(Get-Date -Format s) END $tag" | Out-File -Append $log
}
"$(Get-Date -Format s) CAMPAIGN DONE" | Out-File -Append $log
