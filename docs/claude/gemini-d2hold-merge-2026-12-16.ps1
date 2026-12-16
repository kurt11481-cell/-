# Merge gemini-d2hold (manual route, AUTHORITY paths): the Gemini dedicated-account feeder counts rejects only for
# results started after (limits expires_kst - 14 days) and groups the three tool kinds as one bundle apart from the
# model families; the runner's expected task list ignores two fixed Windows notification task name shapes
# (ActionCenter/SoftLanding with a GUID or number); the register script writes the 84-byte projects file when it is
# missing; WEB_URL_RE adds re.ASCII. gemini_worker.py, the kind table and the limits schema are unchanged.
# User approval: decision card 2026-12-16 20:34:08 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9DKHqaFQynMrJA9oKdcNQj5, proposal
# gemini-d2hold-1216, option 0), account user_01KuMGKfZu1SBYxtMmg4vAiH; records
# docs/claude/gemini-d2hold-proposal-2026-12-16.md section 5, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# Builder 132b62d -> independent Judge PASS.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-16 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run the register script, create any task,
# group or ACL, or touch any right. After the merge the feeder (owner account, repo copy) uses the new counting at once;
# the runner bin copy stays old until the user re-runs register_gemini_d2_tasks.ps1 -MergeCommit <new main>.
# The five queue HOLD-<kind> files (Hydrogen kinds) must stay until 2026-12-30 16:19:38 KST.
# ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2HOLD_STOP ' + $why); exit 2 }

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
$wt = Join-Path $repo '.claude\worktrees\gemini-d2hold'
$judgeRel = 'docs/claude/gemini-d2hold-judge-report.md'
$base = 'f42823b7d0ec69c6613bfd215a7e6f785fdb640e'
$head = '132b62d2bf60933ca6c35a99beafeae33091f551'
$branch = 'worktree-gemini-d2hold'
# reviewed, still uncommitted in the worktree (the Judge report)
$hashes = @{
    'docs/claude/gemini-d2hold-judge-report.md' = '6373ec3fb4d8ecbae774ae637be1fe3523b1e4d4863cb7d9ca2c0f0877d5ab7a'
}
# committed by the Builder (132b62d), checked by git blob id
$blobs = @{
    'docs/claude/gemini-d2hold-report.md' = 'fe9b95672ecfee2a3d66c4e537f94203b6a3000b';
    'manage-us-stock-strategy/scripts/gemini_d2_common.py' = '122bc76eee6138aa256481acd781841e909cdd5e';
    'manage-us-stock-strategy/scripts/gemini_d2_feeder.py' = '4e63a2cd1a559fb812fba54d36c73a6e48b4b1a2';
    'manage-us-stock-strategy/scripts/gemini_d2_runner.py' = '508a1c711e7728d7ac4fc4320e410041b1e463b8';
    'manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1' = '4b220c33d417ffa191a9285f2230d8be8b291853';
    'manage-us-stock-strategy/tests/test_gemini_d2.py' = 'b5da00b04f11de0557d8d8c72e57a87d053727fa'
}
$ps1s = @('manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1')
$holdKinds = @('pub_summary', 'ledger_draft', 'table_extract', 'transcript_clean', 'doc_drift')
$judgePaths = @($hashes.Keys | Sort-Object)
$codePaths = @($blobs.Keys | Sort-Object)
$allPaths = @(($judgePaths + $codePaths) | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

function Get-Sha([string]$p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

foreach ($k in $holdKinds) {
    if (-not (Test-Path -LiteralPath (Join-Path $repo ('docs\claude\_gemini-d2-queue\HOLD-' + $k)) -PathType Leaf)) {
        Stop-Merge ('queue HOLD-' + $k + ' missing (keep the five Hydrogen HOLD files until 2026-12-30 16:19:38 KST)')
    }
}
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
if ((git -C $wt rev-parse HEAD).Trim() -ne $head) { Stop-Merge 'worktree head is not 132b62d' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2hold' }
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
$outX = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py" 2>&1 | ForEach-Object { "$_" })
$outB = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py" 2>&1 | ForEach-Object { "$_" })
$outL = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*" 2>&1 | ForEach-Object { "$_" })
$outP = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
foreach ($pair in @(@('test_gemini_d2.py', $outD), @('test_gemini_d2_box.py', $outX), @('test_gemini_sub4d.py', $outB),
                    @('test_language_contract*', $outL))) {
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

$msgFile = Join-Path $env:TEMP 'gemini-d2hold-commit-message.txt'
$msg = "docs(gemini-d2): gemini-d2hold Judge report (PASS)`n`n" +
       "Manual route, authority paths (user decision card 2026-12-16 20:34:08 KST, proposal gemini-d2hold-1216; merge by`n" +
       "the user's own PowerShell line). Builder docs/claude/gemini-d2hold-report.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKis1yx6pAQT2FSJHGg`n"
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
git -C $repo merge --no-ff -q -m "Merge gemini-d2hold (feeder hold counts per trial window and tool bundle, notification task ids, projects file, URL regex ASCII; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output ('NEXT copy C:\gemini-d2-bin\expect.json aside, then re-register with -MergeCommit ' + $mainHead)
Write-Output 'NEXT limits rewrite keeps expires_kst exactly "2026-12-30 16:19:38 KST"'
Write-Output 'GEMINI_D2HOLD_DONE'
