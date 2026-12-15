# Merge gemini-d2box3 (manual route, AUTHORITY paths): the compute box self-test becomes two steps. The admin
# script only prepares (bin, py, boxtest ACL, byte copies with hash check, labelled denied targets, the batch logon
# right for the Donghan2 SID only, an args file in bin); the new user script, run by Donghan2 itself, registers its
# own S4U task without a password (Interactive once more if S4U gives no result), prints the verdict lines and
# removes the task.
# User approval: direct input 2026-12-15 19:49 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9NEKnL7xeAqcjxpotQz4DS2, proposal
# gemini-d2box3-1215, option (ga)); records docs/claude/gemini-d2box3-proposal-2026-12-15.md sections 2 and 6,
# docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-15 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run either self-test script, register
# any task, grant any right or change any ACL. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2BOX3_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

function Test-Window {
    $k = [DateTime]::UtcNow.AddHours(9)
    if ($k.ToString('yyyy-MM-dd') -ne '2026-12-15') { Stop-Merge 'merge approved only on 2026-12-15 KST' }
    $m = $k.Hour * 60 + $k.Minute
    if ($m -ge 360 -and $m -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (pause window)' }
    if ($m -ge 1400 -and $m -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
}
Test-Window

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\gemini-d2box3'
$ps1Rel = 'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1'
$userRel = 'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1'
$testRel = 'manage-us-stock-strategy/tests/test_gemini_d2_box.py'
$authRel = 'tools/dev_pipeline/authority-paths.txt'
$repRel = 'docs/claude/gemini-d2box3-report.md'
$judgeRel = 'docs/claude/gemini-d2box3-judge-report.md'
$hashes = @{
    $ps1Rel   = '9de011c072c035f5e212b857eebc2d70d37de79038a352434c164c2caa595a4d';
    $userRel  = '9c7d5b53c014c17bf21b2af19a0e5b7976b1e772eb54ea41ec09e8f5873ad83c';
    $testRel  = 'cfe6edf0aa16fb92803742af809e5416a71406a22eb098199122be8c9af110f5';
    $authRel  = 'a780c068791f35a29cc61c10b9b9b92cb410dd79aa9148c407b3821469f871b0';
    $repRel   = '3678d1a24b5f4e84c3b288ab5938bd3d6a1bc8905f02e860b654e2ce334baea4';
    $judgeRel = '89afa2d3c96b1065fe090a80cb79edfc962bd7f34295e8f764d12b4c15f74f8e'
}
$blobs = @{
    $ps1Rel  = '586419a39a76e25235893ea86b86e637ea964b26';
    $userRel = '5ae1133f34073b6a6f5424595aa4a9727ef8f207';
    $testRel = '9135550d65e8be1c22dd75387e8ea05876ed1806';
    $authRel = 'a7130af6be85f822367cfa72b36476a3c917a040'
}
$base = '1bb9494a1e17e3a8e8770768e2268ad82fc73645'
$branch = 'worktree-gemini-d2box3'
$allPaths = @(@($repRel, $judgeRel, $ps1Rel, $userRel, $testRel, $authRel) | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

function Get-Sha([string]$p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck', 'InvestmentV2-GeminiRoomUp')) {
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
if ((git -C $wt rev-parse HEAD).Trim() -ne $base) { Stop-Merge 'worktree head is not base' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2box3' }
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('worktree paths: ' + ($status -join ',')) }
foreach ($p in $hashes.Keys) {
    if ((Get-Sha (Join-Path $wt $p)) -ne $hashes[$p]) { Stop-Merge ($p + ' changed after review') }
}
$last = (Get-Content -LiteralPath (Join-Path $wt $judgeRel) -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Push-Location $wt
$out1 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*" 2>&1 | ForEach-Object { "$_" })
$out3 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*" 2>&1 | ForEach-Object { "$_" })
$out2 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
$out1 | Select-Object -Last 3
$tail1 = ($out1 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($tail1 -ne 'OK') { Stop-Merge ('test_gemini_d2_box* not OK: ' + $tail1) }
$out3 | Select-Object -Last 3
$tail3 = ($out3 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($tail3 -ne 'OK') { Stop-Merge ('test_language_contract* not OK: ' + $tail3) }
$out2 | Select-Object -Last 3
$fail2 = @($out2 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
$tail2 = ($out2 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
$ok2 = ($tail2 -eq 'OK') -or (($tail2 -eq 'FAILED (failures=1)') -and ($fail2.Count -eq 1) -and ($fail2[0] -match $allowedFail))
if (-not $ok2) { Stop-Merge ('test_dev_pipeline* new failure: ' + ($fail2 -join ' | ') + ' / ' + $tail2) }
foreach ($p in @($ps1Rel, $userRel)) {
    $errs = $null
    [void][System.Management.Automation.Language.Parser]::ParseFile((Join-Path $wt $p), [ref]$null, [ref]$errs)
    if (@($errs).Count -ne 0) { Stop-Merge ('parse errors in ' + $p) }
}
Write-Output 'CHECKS_OK'
Test-Window

$msgFile = Join-Path $env:TEMP 'gemini-d2box3-commit-message.txt'
$msg = "fix(gemini-d2): self-test registered by Donghan2 itself (no password), admin script only prepares (gemini-d2box3)`n`n" +
       "An admin cannot register another user's S4U task without that user's password (MS-TSCH 3.2.5.1.1), and the`n" +
       "Gemini account has none. register_gemini_d2_boxtest.ps1 now prepares only: byte copies of the module and the`n" +
       "new user script (hash check), bin and boxtest ACL, labelled denied targets (token is the exact oauth file,`n" +
       "more kiwoom candidates), the batch logon right for the Donghan2 SID only (stops on a deny entry, re-reads after`n" +
       "the grant) and an args file in bin. gemini_d2_boxtest_user.ps1, run in a Donghan2 window, registers its own S4U`n" +
       "task (Limited, 10 minutes; Interactive once more without a result), prints the verdict and account-boundary`n" +
       "lines and removes the task. Failures print the step and HResult.`n" +
       "Manual route, authority paths (user direct input 2026-12-15 19:49 KST, proposal gemini-d2box3-1215; merge by`n" +
       "the user's own PowerShell line). Builder docs/claude/gemini-d2box3-report.md; Judge`n" +
       "docs/claude/gemini-d2box3-judge-report.md (PASS).`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKgNEoyR8DL8Ef1cxrW`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $allPaths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
foreach ($p in $blobs.Keys) {
    if ((git -C $wt rev-parse ('HEAD:' + $p)).Trim() -ne $blobs[$p]) { Stop-Merge ('committed blob differs: ' + $p + ' (worktree commit kept, main untouched)') }
}
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',') + ' (worktree commit kept, main untouched)') }
Test-Window
git -C $repo merge --no-ff -q -m "Merge gemini-d2box3 (Gemini account self-test registered by the account itself; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output ('main register_gemini_d2_boxtest.ps1 sha256 ' + (Get-Sha (Join-Path $repo $ps1Rel)))
Write-Output 'GEMINI_D2BOX3_DONE'
