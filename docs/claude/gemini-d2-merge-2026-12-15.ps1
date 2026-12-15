# Merge gemini-d2 (manual route, AUTHORITY paths): Gemini dedicated-account job runner (Donghan2, Interactive task,
# admin bin copy), feeder (user account), kind table, trials, install/register script; self-test scripts lose the S4U
# attempt and the batch logon grant; t1_target drops non-global addresses.
# User approval: decision card 2026-12-15 21:12:35 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9JNCPaKYQHbrQ9P1VaRrp1J, proposal
# gemini-d2main-1215, option 0), account user_01KuMGKfZu1SBYxtMmg4vAiH; records
# docs/claude/gemini-d2main-proposal-2026-12-15.md section 6, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# Judge round 1 FAIL (TOOL_RAN latch on failed runs) -> fix round 1 -> new Judge round 2 PASS.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-15 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run the register script, create any task,
# group or ACL, or touch any right. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2_STOP ' + $why); exit 2 }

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
$wt = Join-Path $repo '.claude\worktrees\gemini-d2'
$judgeRel = 'docs/claude/gemini-d2-judge2-report.md'
$hashes = @{
    'docs/claude/gemini-d2-judge2-report.md' = '21db65fe1bef6c71d352a1178964cc1d0c8faedb773c110c33f9bea8918fb31e';
    'docs/claude/gemini-d2-judge-report.md' = '65027b53dd535a7c70abed4020c81f8895304b6b303be5d601bf3a91d011cc6a';
    'docs/claude/gemini-d2-report.md' = '788d68130c57a44e0e5c7c9ae5a8c7ee90dde0666a10a5f4de245d61dfcdfaca';
    'manage-us-stock-strategy/assets/gemini-d2-kinds.json' = '1aebe087647ef1d939d09d985fcd957c7b6579457bacee7cf3e6f9bf10cc8bcf';
    'manage-us-stock-strategy/assets/gemini-d2-limits.example.json' = 'e022c7bcafbf051c8d864356bb16cf018165e7801daba2e7ad5ead8dcd4b4048';
    'manage-us-stock-strategy/assets/gemini-d2-trials/v11-induce.md' = 'feaefea7760463cd8ad24f93e0051c56aafbb90cb975f288fd09c78241dd5b41';
    'manage-us-stock-strategy/assets/gemini-d2-trials/v3-ledger.md' = '38f91b7cc030205ad0c9296d1e2a05178065c38a14d485c195b343f374e57acb';
    'manage-us-stock-strategy/assets/gemini-d2-trials/v3-table.md' = 'ddb445b88e8cb33cd24d0c93b8374a713ad7f445d93a9814a0a1d5be9118a841';
    'manage-us-stock-strategy/scripts/gemini_d2_box.py' = 'ada4106ec411848c29b2ee8233d707af612eaecc03d793ab9936ffa2dd4d390e';
    'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1' = 'f1b2dfd517eb9f5f4e3e826daee458f1b34f648524eaadf6df4ac773f4d9eb66';
    'manage-us-stock-strategy/scripts/gemini_d2_common.py' = '2a28898dea44975556098b8677fbe315a77dbaa98767725ceef46e227923d1d7';
    'manage-us-stock-strategy/scripts/gemini_d2_feeder.py' = 'be6f531a9e6f10c95040129f1f56466749d9f48a1719159706ef032c79ec6420';
    'manage-us-stock-strategy/scripts/gemini_d2_runner.py' = '28eeab5f855132619cac78b731ba9b64dfffbaa2a697293c59f0e5614565bdf1';
    'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1' = '0accd78d2a18ce303ecd94689bad6bdab869303146cfa76a6b9a51acd6ff2081';
    'manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1' = '51d542fb88baae606d88ca8d3ba1a6c8e64a86f13600f76f16f210919e326e96';
    'manage-us-stock-strategy/tests/test_gemini_d2.py' = '4d970382dd8a9535291a31fbcbe85e151b5b65f28f9fedd3227bd3f29f87f16f';
    'manage-us-stock-strategy/tests/test_gemini_d2_box.py' = 'b39aa97e44d25bf2179f424f32745c4f173a0be2eb78fda31a849103a2db5dff';
    'tools/dev_pipeline/authority-paths.txt' = '7c4ce7b1998c1129bad006e49e0d197dda68574d89ffb0007c736dd671aa5686'
}
$blobs = @{
    'manage-us-stock-strategy/scripts/gemini_d2_box.py' = '1e4a2b9a84c4a55d1689c6e581d423fdfadd8611';
    'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1' = '022a5123c74745ce74b59bb44fc6763e4f30a4a5';
    'manage-us-stock-strategy/scripts/gemini_d2_common.py' = '4c5659e3514532f8133c34d4178536787fb519b7';
    'manage-us-stock-strategy/scripts/gemini_d2_feeder.py' = '354d6f2563f2e1a7e3ad8f6d203a90e9cae2cb11';
    'manage-us-stock-strategy/scripts/gemini_d2_runner.py' = '5a20802ec18d81c3c67599c17819f21bcfd5f95b';
    'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1' = 'dee2ada22e87f6569290960f62f8382661dd95b0';
    'manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1' = '6dfc66c2355a4933eae0c996e59f9eb38b2893a0';
    'manage-us-stock-strategy/tests/test_gemini_d2.py' = 'b9ef943be9b4b379292bf16f5adfda99dbf94804';
    'manage-us-stock-strategy/tests/test_gemini_d2_box.py' = '51f62fa640d468fcea1e9eb7fe5e4f8c1bb59f1e';
    'tools/dev_pipeline/authority-paths.txt' = 'fe7ea608a59d101aa858ae8b6c9a09aef1a0361a'
}
$ps1s = @('manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1',
          'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1',
          'manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1')
$base = 'e41f2587d4b1999312bc11f89cd7855415444b6b'
$branch = 'worktree-gemini-d2'
$allPaths = @($hashes.Keys | Sort-Object)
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
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2' }
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('worktree paths: ' + ($status -join ',')) }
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

$msgFile = Join-Path $env:TEMP 'gemini-d2-commit-message.txt'
$msg = "feat(gemini-d2): Gemini dedicated-account job runner, feeder and install script (Interactive run mode)`n`n" +
       "Runner gemini_d2_runner.py runs as the Gemini account in its signed-in session (Interactive task, admin bin copy,`n" +
       "pythonw, no stored password): limits/STOP/latch checks, re-check of each job, child = gemini_worker tool-less`n" +
       "restricted Low child, TOOL_RAN latch on hook mismatch or non-strict mode whatever the run status. Feeder`n" +
       "gemini_d2_feeder.py (user account) checks the queue, holds, review log and runner heartbeat (RUNNER_STALE,`n" +
       "RUNNER_RESTING). register_gemini_d2_tasks.ps1 registers the runner disabled first, removes the Donghan2 batch logon`n" +
       "right, adds ACLs only, prints RELOGON_NEEDED when the group is new; -Remove deletes the two tasks. Self-test`n" +
       "scripts drop the S4U attempt and the batch logon grant; t1_target drops non-global addresses. Nothing is enabled:`n" +
       "STOP files stay until a separate enable card.`n" +
       "Manual route, authority paths (user decision card 2026-12-15 21:12:35 KST, proposal gemini-d2main-1215; merge by`n" +
       "the user's own PowerShell line). Builder docs/claude/gemini-d2-report.md; Judge docs/claude/gemini-d2-judge-report.md`n" +
       "(FAIL) and docs/claude/gemini-d2-judge2-report.md (PASS).`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKhgh7DebRd5RG7Ebgy`n"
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
git -C $repo merge --no-ff -q -m "Merge gemini-d2 (Gemini dedicated-account runner, feeder and install script; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output 'GEMINI_D2_DONE'
