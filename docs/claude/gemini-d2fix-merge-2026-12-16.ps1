# Merge gemini-d2fix (manual route, AUTHORITY paths): pre-switch-on fixes for the Gemini dedicated-account runner.
# Latches are written before out writes (TOOL_RAN, CHECK_FAILED, CRASHED for RUNNING-only folders whatever the gates,
# usage child integrity before usage.json), --preflight prints group=, install.json gets group_sid, the register script
# re-checks the bin ACL (BIN_WRITABLE) and names failures REGISTER_FAILED, the feeder rejects empty files (FILE_EMPTY)
# and queue numbers 90-99 (ID_RESERVED).
# User approval: decision card 2026-12-16 00:12:33 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9QfpfVX1QkmFuttV5PcoLBt, proposal
# gemini-d2fix-1215, option 0), account user_01KuMGKfZu1SBYxtMmg4vAiH; records
# docs/claude/gemini-d2fix-proposal-2026-12-15.md section 5, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# Builder 8142530 -> Judge round 1 FAIL (usage latch order) -> fix 25be350 -> new Judge round 2 PASS.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-16 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run the register script, create any task,
# group or ACL, or touch any right. After the merge the runner bin copy is still the old one until the user re-runs
# register_gemini_d2_tasks.ps1 -MergeCommit <new main>. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2FIX_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

function Test-Window {
    $k = [DateTime]::UtcNow.AddHours(9)
    if ($k.ToString('yyyy-MM-dd') -ne '2026-12-16') { Stop-Merge 'merge approved only on 2026-12-16 KST' }
    $m = $k.Hour * 60 + $k.Minute
    if ($m -ge 360 -and $m -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (pause window)' }
    if ($m -ge 1400 -and $m -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
}
Test-Window

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\gemini-d2fix'
$judgeRel = 'docs/claude/gemini-d2fix-judge2-report.md'
$base = 'cf68485b7a99a15db6586559af5da062f870eda6'
$head = '25be350c62aaa11f6dc307d5d85ffdfd3d81c740'
$branch = 'worktree-gemini-d2fix'
# reviewed, still uncommitted in the worktree (the two Judge reports)
$hashes = @{
    'docs/claude/gemini-d2fix-judge-report.md' = 'c12589400a9fd728b929c21f9f6c85c557560408ac891707f4e946a5f2186cde';
    'docs/claude/gemini-d2fix-judge2-report.md' = 'df52afc010ec6e8d40e02736a8356dc19b72db03d421f2bf63d37ca802a4fed9'
}
# committed by the Builder (8142530, 25be350), checked by git blob id
$blobs = @{
    'docs/claude/gemini-d2fix-report.md' = 'ec65b49b29ace68948ad0d5865db4ab956d2c811';
    'manage-us-stock-strategy/scripts/gemini_d2_feeder.py' = '1ae487f61483d10bd33fbfe5bfa353eb4acd9daa';
    'manage-us-stock-strategy/scripts/gemini_d2_runner.py' = 'e7d3848de0bec27157199390cb3e45c8df36d60d';
    'manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1' = 'e0df75e004e141eaf7dbf9ee937949bfae3cffd7';
    'manage-us-stock-strategy/tests/test_gemini_d2.py' = '4139ea440173502afe0d4c59ed97d52b3e31a23f'
}
$ps1s = @('manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1')
$judgePaths = @($hashes.Keys | Sort-Object)
$codePaths = @($blobs.Keys | Sort-Object)
$allPaths = @(($judgePaths + $codePaths) | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

function Get-Sha([string]$p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck', 'InvestmentV2-GeminiRoomUp', 'InvestmentV2-GeminiD2Feeder')) {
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

if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'worktree missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $head) { Stop-Merge 'worktree head is not 25be350' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2fix' }
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($codePaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',')) }
foreach ($p in $blobs.Keys) {
    if ((git -C $wt rev-parse ('HEAD:' + $p)).Trim() -ne $blobs[$p]) { Stop-Merge ('committed blob differs: ' + $p) }
}
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne ($judgePaths -join '|')) { Stop-Merge ('worktree uncommitted paths: ' + ($status -join ',')) }
foreach ($p in $hashes.Keys) {
    if ((Get-Sha (Join-Path $wt $p)) -ne $hashes[$p]) { Stop-Merge ($p + ' changed after review') }
}
$last = (Get-Content -LiteralPath (Join-Path $wt $judgeRel) -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Write-Output 'TESTS_RUNNING (about 5 minutes)'
Push-Location $wt
$outD = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py" 2>&1 | ForEach-Object { "$_" })
$outB = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*" 2>&1 | ForEach-Object { "$_" })
$outL = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*" 2>&1 | ForEach-Object { "$_" })
$outP = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
foreach ($pair in @(@('test_gemini_d2.py', $outD), @('test_gemini_d2_box*', $outB), @('test_language_contract*', $outL))) {
    $o = $pair[1]
    $o | Select-Object -Last 3
    $tail = ($o | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
    if ($tail -ne 'OK') { Stop-Merge ($pair[0] + ' not OK: ' + $tail) }
}
$outP | Select-Object -Last 3
$failP = @($outP | Where-Object { $_ -match '^(FAIL|ERROR): ' })
$tailP = ($outP | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
$okP = ($tailP -eq 'OK') -or (($tailP -eq 'FAILED (failures=1)') -and ($failP.Count -eq 1) -and ($failP[0] -match $allowedFail))
if (-not $okP) { Stop-Merge ('test_dev_pipeline* new failure: ' + ($failP -join ' | ') + ' / ' + $tailP) }
foreach ($p in $ps1s) {
    $errs = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile((Join-Path $wt $p), [ref]$null, [ref]$errs)
    if (@($errs).Count -ne 0) { Stop-Merge ('parse errors in ' + $p) }
}
Write-Output 'CHECKS_OK'
Test-Window

$msgFile = Join-Path $env:TEMP 'gemini-d2fix-commit-message.txt'
$msg = "docs(gemini-d2): gemini-d2fix Judge reports (round 1 FAIL, round 2 PASS)`n`n" +
       "Manual route, authority paths (user decision card 2026-12-16 00:12:33 KST, proposal gemini-d2fix-1215; merge by`n" +
       "the user's own PowerShell line). Builder docs/claude/gemini-d2fix-report.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKhfebqSg2WPWjGTFNU`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $judgePaths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',') + ' (worktree commit kept, main untouched)') }
foreach ($p in $hashes.Keys) {
    if ((Get-Sha (Join-Path $wt $p)) -ne $hashes[$p]) { Stop-Merge ($p + ' changed during commit (worktree commit kept, main untouched)') }
}
Test-Window
git -C $repo merge --no-ff -q -m "Merge gemini-d2fix (pre-switch-on fail-closed latches and preflight group check; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output ('NEXT re-register with -MergeCommit ' + $mainHead)
Write-Output 'GEMINI_D2FIX_DONE'
