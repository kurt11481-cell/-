# Merge gemini-d2url (manual route, AUTHORITY paths): the Gemini dedicated-account recheck drops P3_NARROW when the
# account-shaped digits of the file text were only inside http(s) web address tokens (WEB_URL_RE, strip_web_urls).
# Every other rule and the wide check of task and excerpt use the original text. gemini_worker.py is unchanged.
# User approval: decision card 2026-12-16 16:54:15 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX91RRh4L6qBkYnDvbPd75fvz, proposal
# gemini-d2url-1216, option 0), account user_01KuMGKfZu1SBYxtMmg4vAiH; records
# docs/claude/gemini-d2url-proposal-2026-12-16.md section 3, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# Builder 2a16e86 -> independent Judge PASS.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-16 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run the register script, create any task,
# group or ACL, or touch any right. After the merge the feeder (owner account, repo copy) uses the new recheck at once,
# but the runner bin copy stays old until the user re-runs register_gemini_d2_tasks.ps1 -MergeCommit <new main>.
# ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2URL_STOP ' + $why); exit 2 }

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
$wt = Join-Path $repo '.claude\worktrees\gemini-d2url'
$judgeRel = 'docs/claude/gemini-d2url-judge-report.md'
$base = '6095cc704ef3bb0c15d59c3f8a2054c2ad797cd3'
$head = '2a16e868882ff05b23184966831af36d9b9b8a7d'
$branch = 'worktree-gemini-d2url'
# reviewed, still uncommitted in the worktree (the Judge report)
$hashes = @{
    'docs/claude/gemini-d2url-judge-report.md' = '6562ee998a2d4a410e42faae7d344e511f92b9eb064457291e33f81e0cb263c1'
}
# committed by the Builder (2a16e86), checked by git blob id
$blobs = @{
    'docs/claude/gemini-d2url-report.md' = '7913b82c25691ffd924522def072a945e717df38';
    'manage-us-stock-strategy/scripts/gemini_d2_common.py' = '3f882a6f4993b45fed49e8557184d4069b8f5662';
    'manage-us-stock-strategy/tests/test_gemini_d2.py' = 'db744ad212fc267ce62c819a6a1eeeafa20bf81e'
}
$ps1s = @()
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
if ((git -C $wt rev-parse HEAD).Trim() -ne $head) { Stop-Merge 'worktree head is not 2a16e86' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2url' }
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
$outB = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py" 2>&1 | ForEach-Object { "$_" })
$outL = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*" 2>&1 | ForEach-Object { "$_" })
$outP = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
foreach ($pair in @(@('test_gemini_d2.py', $outD), @('test_gemini_sub4d.py', $outB), @('test_language_contract*', $outL))) {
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

$msgFile = Join-Path $env:TEMP 'gemini-d2url-commit-message.txt'
$msg = "docs(gemini-d2): gemini-d2url Judge report (PASS)`n`n" +
       "Manual route, authority paths (user decision card 2026-12-16 16:54:15 KST, proposal gemini-d2url-1216; merge by`n" +
       "the user's own PowerShell line). Builder docs/claude/gemini-d2url-report.md.`n`n" +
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
git -C $repo merge --no-ff -q -m "Merge gemini-d2url (recheck ignores digits inside http(s) web addresses for P3 narrow only; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
Write-Output ('NEXT re-register with -MergeCommit ' + $mainHead)
Write-Output 'GEMINI_D2URL_DONE'
