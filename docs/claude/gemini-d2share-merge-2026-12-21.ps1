# Merge gemini-d2share + gemini-d2share2 (manual route, AUTHORITY paths): the Gemini dedicated-account recheck redefines
# P3 for that account only - order-ticket marks and account-number marks are always checked, holdings words are
# allowed, digit shapes are wider (spaced, masked, full-width), and the wide side (task, excerpt, source_note) also
# checks a folded copy (invisible chars, all dashes, other-script digits, mask glyphs, look-alike letters), front masks
# and mark variants. The narrow side (attached files) is unchanged. gemini_worker.py is unchanged.
# User approval: decision cards 2026-12-21 KST, account user_01KuMGKfZu1SBYxtMmg4vAiH: 16:58:31 direction
# (cmsg_0137MRzn9nuDvvQmVxm6WeX9H51GwtnhSv7aCbFBakrJ52), 17:31:17 start (cmsg_0137MRzn9nuDvvQmVxm6WeX9C4xBvjrJsaVtDQoshRmzdd),
# 18:22:30 follow-up (cmsg_0137MRzn9nuDvvQmVxm6WeX9KDDJ7GeDQKnMwLcaajySAH), 19:16:55 speed criterion
# (cmsg_0137MRzn9nuDvvQmVxm6WeX9P4BSocJHLEsoYFPMEpY99t), queue stop (cmsg_0137MRzn9nuDvvQmVxm6WeX9XC9XcJd8QyWDvPUCRi1Ekr)
# and merge (cmsg_0137MRzn9nuDvvQmVxm6WeX9LkQD8QUfM42e2AoPtBDArd); records
# docs/claude/gemini-d2share-proposal-2026-12-21.md section 13, docs/claude/active-decisions.md gemini-d2share-1221 row.
# Builder 3020bbc -> independent Judge PASS; follow-up Builder 7f7f159 -> independent Judge PASS.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-21 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run the register script, create any task,
# group or ACL, write limits, remove any STOP or HOLD file, or touch any right. After the merge the feeder (owner
# account, repo copy) uses the new recheck at once (it stays stopped by the queue STOP); the runner bin copy stays old
# until the user re-runs register_gemini_d2_tasks.ps1 -MergeCommit <new main>.
# ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2SHARE_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

function Test-Window {
    $k = [DateTime]::UtcNow.AddHours(9)
    if ($k.ToString('yyyy-MM-dd') -ne '2026-12-21') { Stop-Merge 'merge approved only on 2026-12-21 KST' }
    $m = $k.Hour * 60 + $k.Minute
    if ($m -ge 360 -and $m -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (pause window)' }
    if ($m -ge 1400 -and $m -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
}
Test-Window

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\gemini-d2share2'
$wt1 = Join-Path $repo '.claude\worktrees\gemini-d2share'
$judgeRel = 'docs/claude/gemini-d2share2-judge-report.md'
$judge1Rel = 'docs/claude/gemini-d2share-judge-report.md'
$base = 'b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e'
$mid = '3020bbc558aae9a987ec80913854e36f67b6e44f'
$head = '7f7f159616c2621b37976e32a1632b145a123623'
$branch = 'worktree-gemini-d2share2'
# reviewed, still uncommitted (the two Judge reports; the first one is copied from the gemini-d2share worktree)
$hashes = @{
    'docs/claude/gemini-d2share-judge-report.md' = '608c4da7dd549f092fcaccaa8d3aec8e77d7cb37554d626eb199f9d2eac8e2cc';
    'docs/claude/gemini-d2share2-judge-report.md' = '955a8fcdde20aab4b41e02968d42ab5c78a796cb9f4f95457d2da0ceedefc650'
}
# committed by the Builders (3020bbc, 7f7f159), checked by git blob id at 7f7f159
$blobs = @{
    '.gitignore' = '432d9377b27a9b9636f420f08d827cfd71323854';
    'docs/claude/gemini-d2share-report.md' = 'de6d6b17a24fb53568527c421d4a0a7098610560';
    'docs/claude/gemini-d2share2-report.md' = 'a8924323658d6416953a263a82117ca8c225a496';
    'manage-us-stock-strategy/scripts/gemini_d2_common.py' = '927bc68c3e46644685acb1ab3ce5fc345ab60e53';
    'manage-us-stock-strategy/tests/test_gemini_d2.py' = 'cfbf666e1387a4489d7475da41c1c45a8fdb3055'
}
$judgePaths = @($hashes.Keys | Sort-Object)
$codePaths = @($blobs.Keys | Sort-Object)
$allPaths = @(($judgePaths + $codePaths) | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

function Get-Sha([string]$p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

if (-not (Test-Path -LiteralPath (Join-Path $repo 'docs\claude\_gemini-d2-queue\STOP'))) { Stop-Merge 'queue STOP file missing' }
if (-not (Test-Path -LiteralPath 'C:\gemini-share\in\STOP')) { Stop-Merge 'C:\gemini-share\in\STOP missing (wait 5 minutes for the feeder, then run again)' }
if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck', 'InvestmentV2-GeminiRoomUp', 'InvestmentV2-GeminiD2Feeder',
                 'InvestmentV2-GeminiD2Runner')) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task -and $task.State -eq 'Running') { Stop-Merge ($t + ' running (wait a minute, then run again)') }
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

if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'worktree gemini-d2share2 missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $head) { Stop-Merge 'worktree head is not 7f7f159' }
if ((git -C $wt rev-parse 'HEAD~1').Trim() -ne $mid) { Stop-Merge 'worktree parent is not 3020bbc' }
if ((git -C $wt rev-parse 'HEAD~2').Trim() -ne $base) { Stop-Merge 'worktree grandparent is not b98e6bc' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2share2' }
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($codePaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',')) }
foreach ($p in $blobs.Keys) {
    if ((git -C $wt rev-parse ('HEAD:' + $p)).Trim() -ne $blobs[$p]) { Stop-Merge ('committed blob differs: ' + $p) }
}

# bring the first Judge report into this worktree (only if it is not there yet), checked before and after
$j1Target = Join-Path $wt $judge1Rel
if (-not (Test-Path -LiteralPath $j1Target)) {
    $j1Source = Join-Path $wt1 $judge1Rel
    if (-not (Test-Path -LiteralPath $j1Source)) { Stop-Merge 'first Judge report missing in worktree gemini-d2share' }
    if ((Get-Sha $j1Source) -ne $hashes[$judge1Rel]) { Stop-Merge 'first Judge report changed after review (source)' }
    Copy-Item -LiteralPath $j1Source -Destination $j1Target
}
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne ($judgePaths -join '|')) { Stop-Merge ('worktree uncommitted paths: ' + ($status -join ',')) }
foreach ($p in $hashes.Keys) {
    if ((Get-Sha (Join-Path $wt $p)) -ne $hashes[$p]) { Stop-Merge ($p + ' changed after review') }
}
foreach ($rel in @($judgeRel, $judge1Rel)) {
    $last = (Get-Content -LiteralPath (Join-Path $wt $rel) -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
    if ($last -ne 'VERDICT: PASS') { Stop-Merge ($rel + ' verdict: ' + $last) }
}

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Write-Output 'TESTS_RUNNING (about 5-10 minutes)'
Push-Location $wt
$outD = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py" 2>&1 | ForEach-Object { "$_" })
$outX = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py" 2>&1 | ForEach-Object { "$_" })
$outW = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py" 2>&1 | ForEach-Object { "$_" })
$outB = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py" 2>&1 | ForEach-Object { "$_" })
$outL = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py" 2>&1 | ForEach-Object { "$_" })
$outP = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py" 2>&1 | ForEach-Object { "$_" })
Pop-Location
# The unittest summary goes to stderr while some modules print to stdout (gemini_worker prints gemini-probe lines),
# so the merged output does not end with the summary line: read the summary lines wherever they are.
function Get-Summary($o) {
    $lines = @($o | ForEach-Object { $_.Trim() })
    return @{
        ran = @($lines | Where-Object { $_ -cmatch '^Ran [0-9]+ tests? in ' });
        ok = @($lines | Where-Object { $_ -cmatch '^OK( \([a-z =0-9,]+\))?$' });
        failed = @($lines | Where-Object { $_ -cmatch '^FAILED ' });
        bad = @($lines | Where-Object { $_ -cmatch '^(FAIL|ERROR): ' })
    }
}
foreach ($pair in @(@('test_gemini_d2.py', $outD), @('test_gemini_d2_box.py', $outX), @('test_gemini_worker.py', $outW),
                    @('test_gemini_sub4d.py', $outB), @('test_language_contract.py', $outL))) {
    $s = Get-Summary $pair[1]
    Write-Output ($pair[0] + ': ' + ($s.ran -join ' ') + ' / ' + ($s.ok -join ' ') + ($s.failed -join ' '))
    if (($s.ran.Count -lt 1) -or ($s.ok.Count -lt 1) -or ($s.failed.Count -ne 0) -or ($s.bad.Count -ne 0)) {
        Stop-Merge ($pair[0] + ' not OK: ' + (($s.failed + $s.bad) -join ' | '))
    }
}
$s = Get-Summary $outP
Write-Output ('test_dev_pipeline.py: ' + ($s.ran -join ' ') + ' / ' + ($s.ok -join ' ') + ($s.failed -join ' '))
$cleanP = ($s.ran.Count -ge 1) -and ($s.ok.Count -ge 1) -and ($s.failed.Count -eq 0) -and ($s.bad.Count -eq 0)
$knownP = ($s.ran.Count -ge 1) -and ($s.ok.Count -eq 0) -and ($s.failed.Count -eq 1) -and ($s.failed[0] -eq 'FAILED (failures=1)') -and `
    ($s.bad.Count -eq 1) -and ($s.bad[0] -cmatch ('^FAIL: ' + $allowedFail + ' '))
if (-not ($cleanP -or $knownP)) { Stop-Merge ('test_dev_pipeline.py new failure: ' + (($s.failed + $s.bad) -join ' | ')) }
Write-Output 'CHECKS_OK'
Test-Window

$msgFile = Join-Path $env:TEMP 'gemini-d2share-commit-message.txt'
$msg = "docs(gemini-d2): gemini-d2share and gemini-d2share2 Judge reports (both PASS)`n`n" +
       "Manual route, authority paths (user decision cards 2026-12-21 KST, proposal gemini-d2share-1221 section 13;`n" +
       "merge by the user's own PowerShell line). Builder reports docs/claude/gemini-d2share-report.md and`n" +
       "docs/claude/gemini-d2share2-report.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKiCpaKCGmBuTswVsab`n"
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
git -C $repo merge --no-ff -q -m "Merge gemini-d2share (dedicated-account P3 narrowed to order tickets and account numbers, wider wide-side checks; manual route, two Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainHead = (git -C $repo rev-parse HEAD).Trim()
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + $mainHead)
$keep = Join-Path $repo 'workspace\outputs\gemini-d2\expect-before-d2share-2026-12-21.json'
$reg = Join-Path $repo 'manage-us-stock-strategy\scripts\register_gemini_d2_tasks.ps1'
Write-Output 'NEXT (open an elevated PowerShell window; copy each line below as it is, one at a time):'
Write-Output ("Copy-Item -LiteralPath 'C:\gemini-d2-bin\expect.json' -Destination '" + $keep + "'")
Write-Output ("Set-Location -LiteralPath '" + $repo + "'")
Write-Output ("& '" + $reg + "' -MergeCommit " + $mainHead)
Write-Output 'GEMINI_D2SHARE_DONE'
