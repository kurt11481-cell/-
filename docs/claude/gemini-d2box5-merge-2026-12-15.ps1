# Merge gemini-d2box5 (manual route, AUTHORITY paths): the self-test T1 outside-443 probe uses the IPv4 address the
# parent just resolved for www.microsoft.com (8.8.8.8 when that fails) instead of 1.1.1.1, which this office network
# does not open; the result records t1_ip. Judging rules, probes and box properties are unchanged.
# User approval: decision card 2026-12-15 20:43:14 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9U3kmEEtxbLwuAB32pCTapv, proposal
# gemini-d2box5-1215, option 0), account user_01KuMGKfZu1SBYxtMmg4vAiH; records
# docs/claude/gemini-d2box5-proposal-2026-12-15.md section 6, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-15 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run either self-test script, register
# any task, grant any right or change any ACL. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2BOX5_STOP ' + $why); exit 2 }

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
$wt = Join-Path $repo '.claude\worktrees\gemini-d2box5'
$boxRel = 'manage-us-stock-strategy/scripts/gemini_d2_box.py'
$ps1Rel = 'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1'
$userRel = 'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1'
$testRel = 'manage-us-stock-strategy/tests/test_gemini_d2_box.py'
$repRel = 'docs/claude/gemini-d2box5-report.md'
$judgeRel = 'docs/claude/gemini-d2box5-judge-report.md'
$hashes = @{
    $boxRel   = 'b18d5a1a7e78f209c62b5a6c62d10a25a2125f7c799332229dfb98f7fa114c3b';
    $testRel  = '9bc6978ad2c4eb1189e00ded4a3b10f941bb9dea3fffa1df2819f8f33e379d1f';
    $repRel   = '0219d55ba90ec398fd51e7b9bbf9c8c2e939f28c54af57ac6fbc0eaac504d2c3';
    $judgeRel = '87d4a3b8e4bbc67b1eae24b5bb103e76eb85706f7fa1990c281b81922621875b'
}
$blobs = @{
    $boxRel  = '98d78234d14e66f4dd4e8b552c91321da5bec349';
    $testRel = 'd64d945136b78365a454805a25ef2ba0ffa4f3b6'
}
$base = '2714b48abc94337de8a550a6bf65e1cc6915347d'
$branch = 'worktree-gemini-d2box5'
$allPaths = @(@($repRel, $judgeRel, $boxRel, $testRel) | Sort-Object)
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
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2box5' }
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

$msgFile = Join-Path $env:TEMP 'gemini-d2box5-commit-message.txt'
$msg = "fix(gemini-d2): self-test T1 target is a just-resolved public address, not 1.1.1.1 (gemini-d2box5)`n`n" +
       "This office network does not open 1.1.1.1:443, so the control run of T1 failed and the box verdict stayed`n" +
       "BOX_UNPROVEN. t1_target() resolves www.microsoft.com to IPv4 in the parent (8.8.8.8 when that fails), the same`n" +
       "address goes to the control and the box runs, and the result records t1_ip. Judging rules, probe list and box`n" +
       "properties are unchanged. One real call resolved 104.76.80.143 and connected on 443.`n" +
       "Manual route, authority paths (user decision card 2026-12-15 20:43:14 KST, proposal gemini-d2box5-1215; merge`n" +
       "by the user's own PowerShell line). Builder docs/claude/gemini-d2box5-report.md; Judge`n" +
       "docs/claude/gemini-d2box5-judge-report.md (PASS).`n`n" +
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
git -C $repo merge --no-ff -q -m "Merge gemini-d2box5 (self-test T1 target reachable on this network; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output ('main gemini_d2_box.py sha256 ' + (Get-Sha (Join-Path $repo $boxRel)))
Write-Output 'GEMINI_D2BOX5_DONE'
