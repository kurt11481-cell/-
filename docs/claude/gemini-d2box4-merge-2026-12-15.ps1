# Merge gemini-d2box4 (manual route, AUTHORITY paths): the compute box environment block gets the launch keys
# Windows needs to start an AppContainer process (TEMP, TMP, LOCALAPPDATA, APPDATA, USERPROFILE, ComSpec, PATHEXT,
# windir; copied from the parent only when missing, no PATH) - error 203 reproduced and fixed by one real call each;
# the Donghan2 self-test prints the S4U failure reason and falls back to Interactive on a start failure too; the admin
# script removes an old args file first.
# User approval: decision card 2026-12-15 20:22:51 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9Pqsqw2eXCwrQQPn87aq3Nn, proposal
# gemini-d2box4-1215, option 0), account user_01KuMGKfZu1SBYxtMmg4vAiH; records
# docs/claude/gemini-d2box4-proposal-2026-12-15.md section 6, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-15 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run either self-test script, register
# any task, grant any right or change any ACL. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2BOX4_STOP ' + $why); exit 2 }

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
$wt = Join-Path $repo '.claude\worktrees\gemini-d2box4'
$boxRel = 'manage-us-stock-strategy/scripts/gemini_d2_box.py'
$ps1Rel = 'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1'
$userRel = 'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1'
$testRel = 'manage-us-stock-strategy/tests/test_gemini_d2_box.py'
$repRel = 'docs/claude/gemini-d2box4-report.md'
$judgeRel = 'docs/claude/gemini-d2box4-judge-report.md'
$hashes = @{
    $boxRel   = 'd471bfd593dbdfa19b77dc624d94a2543fed3f4f4a69d3bf44e2a36f10b2a4bf';
    $ps1Rel   = 'ccb5d069e2ef5960790b06cc0aa3724fb9b8444df9f5ad1a2faadc3180efa34a';
    $userRel  = '06c667fc0c14c08b61f2f4d7dbd39c1fc7b546556775de67f9e5cde7e6d84d45';
    $testRel  = 'c4f9d9983ff6b128e09464b3ca706b6d79a21288e310290bdf5771a142e9ac97';
    $repRel   = 'dc2272e487b10b6e60669410fc295750be55f3a45048a91828adb12857844883';
    $judgeRel = '5176975c406acbd21049218594db35e04ae6e04fef9088ce31a8e526e368fb69'
}
$blobs = @{
    $boxRel  = '4e2b0ce80360aa964c5d14cc2632892d8595c63d';
    $ps1Rel  = '1f726304ef19b637ac878175fd8f1ac2f0f26cb5';
    $userRel = '8600d0ad68a946530aed4a79dbbe24d9dd7aa4b8';
    $testRel = '9f09ca3db4af6870872fde04729a33a853ccd9a3'
}
$base = 'fd53151182d7bd42e5b08f19e12c4800c2acba83'
$branch = 'worktree-gemini-d2box4'
$allPaths = @(@($repRel, $judgeRel, $boxRel, $ps1Rel, $userRel, $testRel) | Sort-Object)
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
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2box4' }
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

$msgFile = Join-Path $env:TEMP 'gemini-d2box4-commit-message.txt'
$msg = "fix(gemini-d2): box launch environment keys (error 203) and self-test failure reasons (gemini-d2box4)`n`n" +
       "CreateProcessW for the AppContainer box failed with 203 (ERROR_ENVVAR_NOT_FOUND) because the given environment`n" +
       "block held only SystemRoot and SYSTEMDRIVE. boxed_env now also copies TEMP, TMP, LOCALAPPDATA, APPDATA,`n" +
       "USERPROFILE, ComSpec, PATHEXT and windir from the parent when missing (no PATH, no other key); one real call`n" +
       "before and after the change showed 203 then OK. The Donghan2 self-test prints the S4U failure reason, falls`n" +
       "back to Interactive on a start failure too, and the admin script removes an old args file first.`n" +
       "Manual route, authority paths (user decision card 2026-12-15 20:22:51 KST, proposal gemini-d2box4-1215; merge`n" +
       "by the user's own PowerShell line). Builder docs/claude/gemini-d2box4-report.md; Judge`n" +
       "docs/claude/gemini-d2box4-judge-report.md (PASS).`n`n" +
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
git -C $repo merge --no-ff -q -m "Merge gemini-d2box4 (compute box launch environment and self-test failure reasons; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output ('main gemini_d2_box.py sha256 ' + (Get-Sha (Join-Path $repo $boxRel)))
Write-Output 'GEMINI_D2BOX4_DONE'
