# Merge s7-calgap (manual route, AUTHORITY path run_portfolio_exposure_review.py): load_close_histories reproduces a
# close history from the saved pages with this run's calendar when only the calendar hash differs, and uses it only
# when it matches the stored history (same key as the equal-hash path). No close-history, policy or state file write.
# User approvals: start card 2026-12-17 09:55:13 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9T4SgsPo1jgg3k5seEK28ar), merge card
# 2026-12-17 10:10:52 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9WprVkBtcHsA3ADyQw1HtKR), account user_01KuMGKfZu1SBYxtMmg4vAiH;
# records docs/claude/s7-calendar-gap-2026-12-17.md section 6, docs/claude/active-decisions.md s7-calgap-1217 row.
# Builder c34f306 -> independent Judge PASS (report copied from the Judge worktree, sha256 pinned below).
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-17 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. No order, no Kiwoom, no policy, state, ledger or journal write.
# ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('S7_CALGAP_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

function Test-Window {
    $k = [DateTime]::UtcNow.AddHours(9)
    if ($k.ToString('yyyy-MM-dd') -ne '2026-12-17') { Stop-Merge 'merge approved only on 2026-12-17 KST' }
    $m = $k.Hour * 60 + $k.Minute
    if ($m -ge 360 -and $m -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (pause window)' }
    if ($m -ge 1400 -and $m -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
}
Test-Window

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$parent = Split-Path -Parent $repo
$wt = Join-Path $parent 's7-calgap-wt'
$jwt = Join-Path $parent 's7-calgap-judge-wt'
$judgeRel = 'docs/claude/s7-calgap-judge-report.md'
$judgeSha = '45d91c9aa7d2557600c2e4b4f1f0325082c99d3ce2caa4e59b106b47995bf74b'
$base = '02047d9abf30900abce116033cf38bb1add7aa9a'
$head = 'c34f306eeba0a96bbb2475ee3228fd49f3065c2d'
$branch = 'worktree-s7-calgap'
$blobs = @{
    'docs/claude/s7-calgap-report.md' = '1881a4637c46ce9f7e8dcf4357987c7abc225ea7';
    'manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py' = 'dd4bfd975322b1d099c08a628ada7769a953a756';
    'manage-us-stock-strategy/tests/test_run_portfolio_exposure_review.py' = '8d5543041910834bf16703ab9e237911e03c1889'
}
$codePaths = @($blobs.Keys | Sort-Object)
$allPaths = @(($codePaths + @($judgeRel)) | Sort-Object)

function Get-Sha([string]$p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck')) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task -and $task.State -eq 'Running') { Stop-Merge ($t + ' running') }
}

$mainBranch = (git -C $repo rev-parse --abbrev-ref HEAD).Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $base HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base is not an ancestor of main' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { $allPaths -contains $_ })
if ($overlap.Count -ne 0) { Stop-Merge ('a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain -- $allPaths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }

if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'builder worktree missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $head) { Stop-Merge 'builder worktree head is not c34f306' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'builder worktree branch is not worktree-s7-calgap' }
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($codePaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',')) }
foreach ($p in $blobs.Keys) {
    if ((git -C $wt rev-parse ('HEAD:' + $p)).Trim() -ne $blobs[$p]) { Stop-Merge ('committed blob differs: ' + $p) }
}
$wstatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wstatus.Count -ne 0) { Stop-Merge ('builder worktree not clean: ' + ($wstatus -join ',')) }

$jsrc = Join-Path $jwt $judgeRel
if (-not (Test-Path -LiteralPath $jsrc)) { Stop-Merge 'judge report missing' }
if ((Get-Sha $jsrc) -ne $judgeSha) { Stop-Merge 'judge report changed after review' }
$last = (Get-Content -LiteralPath $jsrc -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Write-Output 'TESTS_RUNNING (a few minutes)'
Push-Location $wt
$runs = @(
    @('test_run_portfolio_exposure_review*.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_run_portfolio_exposure_review*.py" 2>&1 | ForEach-Object { "$_" })),
    @('test_portfolio_exposure*.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_portfolio_exposure*.py" 2>&1 | ForEach-Object { "$_" })),
    @('test_regular_session_close_history.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_regular_session_close_history.py" 2>&1 | ForEach-Object { "$_" })),
    @('test_s7_calendar_binding*.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_s7_calendar_binding*.py" 2>&1 | ForEach-Object { "$_" })),
    @('test_score*.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_score*.py" 2>&1 | ForEach-Object { "$_" })),
    @('test_journal_score*.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_journal_score*.py" 2>&1 | ForEach-Object { "$_" })),
    @('test_language_contract.py', @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py" 2>&1 | ForEach-Object { "$_" }))
)
Pop-Location
foreach ($pair in $runs) {
    $o = $pair[1]
    $o | Select-Object -Last 3
    $tail = ($o | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
    if ($tail -ne 'OK') { Stop-Merge ($pair[0] + ' not OK: ' + $tail) }
}
Write-Output 'CHECKS_OK'
Test-Window

$jdst = Join-Path $wt $judgeRel
Copy-Item -LiteralPath $jsrc -Destination $jdst -Force
if ((Get-Sha $jdst) -ne $judgeSha) { Stop-Merge 'judge report copy differs' }
$msgFile = Join-Path $env:TEMP 's7-calgap-commit-message.txt'
$msg = "docs(s7): s7-calgap Judge report (PASS)`n`n" +
       "Manual route, authority path (user decision cards 2026-12-17 09:55:13 and 10:10:52 KST; merge by the user's`n" +
       "own PowerShell line). Builder docs/claude/s7-calgap-report.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKiQzKW1wbot8htLYeZ`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $judgeRel
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',') + ' (worktree commit kept, main untouched)') }
Test-Window
git -C $repo merge --no-ff -q -m "Merge s7-calgap (reproduce a close history from saved pages when only the calendar hash differs; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output 'S7_CALGAP_DONE'
