# Experiment 02b: while the campaign runs, every $Minutes minutes rebuild the progress README
# (update_progress.py) and, if anything changed, commit and push Experiment_02b_Radiation (README, results,
# scripts) and the top-level README. Fluent case/data files and the Fluent console log (logs/) are not committed.
# Stops after the commit that follows "CAMPAIGN DONE" for the 72, 36, 9, 12 campaign.
param([int]$Minutes = 15)
$env:PATH += ';C:\Program Files\Git\cmd'
$py = "$env:USERPROFILE\ansys-work\.venv\Scripts\python.exe"
$env:USERPROFILE = 'C:\cfdwork'
$repo = 'C:\cfdwork\fin-housing-cae'
$exp = Join-Path $repo 'Experiment_02b_Radiation'
$camp = Join-Path $exp 'logs\campaign_log.txt'
$alog = Join-Path $exp 'logs\auto_commit_log.txt'
function Write-Log($m) { Add-Content -Path $alog -Encoding UTF8 -Value ("{0:yyyy-MM-dd HH:mm:ss}  {1}" -f (Get-Date), $m) }
Set-Location $repo
git config user.name nowphil0529
git config user.email 250983481+nowphil0529@users.noreply.github.com
Write-Log "auto-commit started, every $Minutes min"
while ($true) {
    $finished = (Select-String -Path $camp -Pattern 'CAMPAIGN DONE \(72:' -Quiet)
    $verdict = & $py (Join-Path $exp 'scripts\update_progress.py') 2>&1
    git add -- README.md Experiment_02b_Radiation/README.md Experiment_02b_Radiation/results `
        Experiment_02b_Radiation/scripts/*.py Experiment_02b_Radiation/scripts/*.ps1
    git diff --cached --quiet
    if ($LASTEXITCODE -ne 0) {
        $n = @(Import-Csv (Join-Path $exp 'results\exp02b_cases.csv')).Count
        git commit -q -m "Exp02b: progress $(Get-Date -Format 'yyyy-MM-dd HH:mm') ($n of 5 cases done)" -m "$verdict"
        git fetch -q origin
        git merge -q --no-edit origin/main
        $p = Start-Process powershell -Wait -PassThru -WindowStyle Minimized -ArgumentList @(
            '-NoProfile', '-Command',
            "`$env:GCM_INTERACTIVE='auto'; `$env:PATH += ';C:\Program Files\Git\cmd'; Set-Location '$repo'; git push origin main main:exp09; exit `$LASTEXITCODE")
        Write-Log "commit $(git rev-parse --short HEAD) ($n cases), push exit $($p.ExitCode); $verdict"
    } else { Write-Log "no change" }
    if ($finished) { Write-Log "campaign done, auto-commit stops"; break }
    Start-Sleep ($Minutes * 60)
}
