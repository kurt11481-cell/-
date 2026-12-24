# Merge buy-joint (manual route, K3): one buy ticket a day; the other buys wait for the next session. The independent
# check (t2rc-oracle.py) follows the same rule on its own.
# User approval to build: card cmsg_0137MRzn9nuDvvQmVxm6WeX9SGLGt72dQnWt7G9CdQnqso 2026-12-24 12:42:28 KST (record
# docs/claude/buy-joint-proposal-2026-12-24.md section 0). That card does not cover this merge: the merge approval is a
# new card in the same thread plus the user running this one line in their own interactive PowerShell.
# One commit: 651c7176. Builder report: docs/claude/buy-joint-report.md (on the branch). Judge:
# docs/claude/buy-joint-judge-report.md (PASS).
# The merge is built and tested in a temporary worktree first; main then moves to exactly that tested commit.
# Known pre-existing failure allowed: test_real_registry_is_schema_valid_and_every_hash_matches (SOXL card, same on base).
# No policy, order, Kiwoom, state, ledger or journal change. The pinned hash of the independent check changes, so its
# "confirmed before" record starts again for buys and sells. ASCII only (Windows PowerShell 5.1).
# Undo: git revert -m 1 of the merge commit.
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('BUY_JOINT_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class BuyJointConsoleHandles {
            [DllImport("kernel32.dll")]
            static extern IntPtr GetStdHandle(int which);
            [DllImport("kernel32.dll")]
            static extern bool GetConsoleMode(IntPtr handle, out uint mode);
            public static bool Both() {
                uint mode;
                return GetConsoleMode(GetStdHandle(-10), out mode) && GetConsoleMode(GetStdHandle(-11), out mode);
            }
        }
'@
    $consoleHandles = [BuyJointConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge buy-joint (one buy ticket a day). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$approvedKst = '2026-12-25'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\buy-joint'
$mt = Join-Path $repo '.claude\worktrees\bj-merged'
$base = '2cdd545fb91f4573a70bb8b4c1589974644ae3c0'
$tip = '651c71762abc5b903b789c73bae3604c6831fb7a'
$branch = 'worktree-buy-joint'
$judge = Join-Path $repo 'docs\claude\buy-joint-judge-report.md'
$judgeHash = '212d6bfa81df3f38fde3eacdc904633df61c723492ff95d84f800de03dd5b845'
$paths = @(
    'docs/claude/buy-joint-report.md'
    'docs/claude/t2rc-check-run.ps1'
    'docs/claude/t2rc-oracle.py'
    'manage-us-stock-strategy/references/auto-core-decision.md'
    'manage-us-stock-strategy/scripts/auto_core_decide.py'
    'manage-us-stock-strategy/scripts/auto_core_tickets.py'
    'manage-us-stock-strategy/tests/test_auto_core_enter_window.py'
    'manage-us-stock-strategy/tests/test_auto_core_hold_range.py'
    'manage-us-stock-strategy/tests/test_auto_core_one_buy.py'
    'manage-us-stock-strategy/tests/test_auto_core_replay.py'
    'manage-us-stock-strategy/tests/test_auto_core_risk1r.py'
    'manage-us-stock-strategy/tests/test_auto_core_t2rc_corefix.py'
    'manage-us-stock-strategy/tests/test_auto_core_tickets.py'
    'manage-us-stock-strategy/tests/test_policy_a.py'
    'manage-us-stock-strategy/tests/test_t2rc_one_buy.py'
) | Sort-Object
# The general fix small-fix (its own pipeline, disjoint files) is on main already; nothing else in the code may be.
$otherMerged = @(
    'manage-us-stock-strategy/scripts/offsite_backup.ps1'
    'manage-us-stock-strategy/scripts/regular_session_close_history.py'
)

function Test-Windows {
    $kst = [DateTime]::UtcNow.AddHours(9)
    if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST; ask for a new card') }
    $minute = $kst.Hour * 60 + $kst.Minute
    if ($minute -ge 360 -and $minute -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (the core runs); try again after 09:00' }
    if ($minute -ge 1400 -and $minute -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
    if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
    $queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
    if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
    foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                     'InvestmentV2-T2rcCheck')) {
        $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
        if ($task -and $task.State -eq 'Running') { Stop-Merge ($t + ' running') }
    }
}
Test-Windows
# The condition of the build card: the 07:45 core and the 08:40 independent check of this morning are normal first.
$day = Join-Path $repo ('workspace\outputs\auto-core\' + $approvedKst)
if (-not (Test-Path -LiteralPath (Join-Path $day 'decision.json'))) { Stop-Merge 'the decision.json of today is not written yet' }
if (-not (Test-Path -LiteralPath (Join-Path $day 't2rc-check.json'))) { Stop-Merge 'the independent check of today is not written yet' }
$core = $null
$check = $null
try {
    $core = Get-Content -LiteralPath (Join-Path $day 'decision.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    $check = Get-Content -LiteralPath (Join-Path $day 't2rc-check.json') -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
    Stop-Merge 'the core or check result of today is not readable'
}
if ($core.status -ne 'OK') { Stop-Merge ('the core of today is not OK: ' + $core.status) }
if ($check.verdict -ne 'MATCH') { Stop-Merge ('the independent check of today is not MATCH: ' + $check.verdict) }
# 12/26 is a morning without a new session: its check cannot confirm a ticket of today again, and this merge starts the
# "confirmed before" record anew. A ticket of today (12/28 session) would turn into "do not enter" in the 12/26 alert.
$waiting = @($core.tickets | Where-Object { $_ }).Count + @($core.dashboard.orders | Where-Object { $_ }).Count
if ($waiting -ne 0) { Stop-Merge 'a ticket of today waits for the 12/28 session; merge after the 12/26 08:50 alert, tell the project thread' }
# small-fix merges first: its merge tool refuses a main that moved outside docs/claude.
$small = $null
try {
    $small = Get-Content -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\small-fix\result.json') -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
    Stop-Merge 'the small-fix result is not readable'
}
if (-not $small.merged_at) { Stop-Merge 'small-fix is not merged yet; wait for its MERGED line, then run this line again' }
if (-not (Test-Path -LiteralPath $judge)) { Stop-Merge 'judge report missing' }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $judge).Hash.ToLower() -ne $judgeHash) { Stop-Merge 'judge report changed after review' }
$last = (Get-Content -LiteralPath $judge -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }
if (-not (Select-String -LiteralPath $judge -SimpleMatch $tip -Quiet)) { Stop-Merge 'judge report does not name the reviewed commit' }
$mainBranch = (git -C $repo rev-parse --abbrev-ref HEAD).Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $base HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base is not an ancestor of main' }
if ((git -C $repo rev-parse $branch).Trim() -ne $tip) { Stop-Merge ('branch tip is not the judged commit ' + $tip.Substring(0, 8)) }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$changed = @(git -C $repo diff --name-only $base $tip | Sort-Object)
if (($changed -join '|') -ne ($paths -join '|')) { Stop-Merge ('branch paths: ' + ($changed -join ',')) }
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { ($paths -contains $_) -or (($otherMerged -notcontains $_) -and ($_ -match '^(manage-us-stock-strategy/(scripts|schemas)|stock-strategy-system|workspace/policies)/')) })
if ($overlap.Count -ne 0) { Stop-Merge ('code, policy or a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }
$otherCode = @(git -C $repo status --porcelain --untracked-files=no -- manage-us-stock-strategy stock-strategy-system workspace/policies)
if ($otherCode.Count -ne 0) { Stop-Merge ('main has other uncommitted code or policy changes: ' + ($otherCode -join ' | ')) }
if ((git -C $wt rev-parse HEAD).Trim() -ne $tip) { Stop-Merge ('worktree head is not ' + $tip.Substring(0, 8)) }
$wtStatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wtStatus.Count -ne 0) { Stop-Merge ('worktree not clean: ' + ($wtStatus -join ' | ')) }
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
if (Test-Path -LiteralPath $mt) { Stop-Merge 'the temporary worktree bj-merged already exists; tell the project thread' }
$start = (git -C $repo rev-parse HEAD).Trim()
git -C $repo worktree add -q --detach $mt $start
if ($LASTEXITCODE -ne 0) { Stop-Merge 'could not make the temporary worktree' }
git -C $mt merge --no-ff -q -m "Merge buy-joint (one buy ticket a day, the others wait for the next session; the independent check follows; K3, Judge PASS)" `
    -m "Build card 2026-12-24 12:42:28 KST (buy-joint-proposal-2026-12-24.md section 0); merged by the user in their own PowerShell. Builder docs/claude/buy-joint-report.md, Judge docs/claude/buy-joint-judge-report.md (PASS)." `
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKiZM76MdJiWe66scXY" $tip
if ($LASTEXITCODE -ne 0) { git -C $mt merge --abort; git -C $repo worktree remove $mt; Stop-Merge 'merge failed in the temporary worktree; main is unchanged' }
$merged = (git -C $mt rev-parse HEAD).Trim()
git -C $repo diff --quiet $tip $merged -- $paths
if ($LASTEXITCODE -ne 0) { git -C $repo worktree remove $mt; Stop-Merge 'merged files differ from the judged commit; main is unchanged' }
Write-Output 'Running the tests on the merged state (about 10 minutes; nothing on main changes meanwhile)...'
Push-Location $mt
$fails = @()
foreach ($p in @('test_growth_engine*.py', 'test_portfolio_exposure*.py', 'test_policy_a*.py', 'test_t2rc*.py',
                 'test_regular_session_close*.py')) {
    $out = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p $p 2>&1 | ForEach-Object { "$_" })
    $code = $LASTEXITCODE
    Write-Output ($p + ': ' + (($out | Select-Object -Last 3) -join ' '))
    if (($code -ne 0) -or (-not ($out | Where-Object { $_ -match '^Ran [1-9]\d* tests? in ' }))) { $fails += $p }
}
$out1 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core*" 2>&1 | ForEach-Object { "$_" })
Write-Output ('test_auto_core*: ' + (($out1 | Select-Object -Last 3) -join ' '))
$schemaOut = @(python -B manage-us-stock-strategy/scripts/validate_schema_contracts.py 2>&1 | ForEach-Object { "$_" })
if ($LASTEXITCODE -ne 0) { $fails += 'validate_schema_contracts' }
Pop-Location
$mtStatus = @(git -C $mt status --porcelain --untracked-files=all)
git -C $repo worktree remove $mt
if ($LASTEXITCODE -ne 0) { Write-Output 'BUY_JOINT_WARN temporary worktree not removed; tell the project thread' }
if ($mtStatus.Count -ne 0) { Stop-Merge ('temporary worktree not clean after the tests: ' + ($mtStatus -join ' | ')) }
if ($fails.Count -ne 0) { Stop-Merge ('tests failed before merge: ' + ($fails -join ',')) }
$fail1 = @($out1 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
if (($fail1.Count -ne 1) -or ($fail1[0] -notmatch '^FAIL: test_real_registry_is_schema_valid_and_every_hash_matches ')) {
    Stop-Merge ('test_auto_core: unexpected failures: ' + ($fail1 -join ' | '))
}
if (-not ($out1 | Where-Object { $_ -match '^Ran 743 tests ' })) { Stop-Merge 'test_auto_core did not run 743 tests' }
if (-not ($out1 | Where-Object { $_ -match '^FAILED \(failures=1(, skipped=\d+)?\)$' })) { Stop-Merge 'test_auto_core summary is not failures=1' }
Test-Windows
Write-Output 'CHECKS_OK'

if ((git -C $repo rev-parse HEAD).Trim() -ne $start) { Stop-Merge 'main moved while the tests ran; run the same line again' }
git -C $repo merge --ff-only -q $merged
if ($LASTEXITCODE -ne 0) { Stop-Merge 'fast-forward to the tested merge failed; main is unchanged' }
$left = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($left.Count -ne 0) { Write-Output ('BUY_JOINT_WARN merged paths not clean: ' + ($left -join ' | ')) }
Write-Output ('MERGED commit=' + $tip.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'BUY_JOINT_DONE'
