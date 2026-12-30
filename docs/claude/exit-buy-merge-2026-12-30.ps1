# Merge exit-buy (manual route, K3): a symbol whose card says sell takes no buy, one whose card says trim takes a buy up to
# the card size only; a stopped morning hands on its facts and alerts. The independent check (t2rc-oracle.py) follows the
# same rules on its own.
# User approval to build: card cmsg_0137MRzn9nuDvvQmVxm6WeX9PU83kMmks31ZreGWhAKgZZ 2026-12-30 01:31:33 KST (record
# docs/claude/exit-buy-proposal-2026-12-25.md section 0). That card does not cover this merge: the merge approval is a
# new card in the same thread plus the user running this one line in their own interactive PowerShell.
# One commit: 1524b2f9. Builder report: docs/claude/exit-buy-report.md (on the branch). Judge:
# docs/claude/exit-buy-judge-report.md (PASS).
# The merge is built and tested in a temporary worktree first; main then moves to exactly that tested commit.
# No known failure is allowed: the one of the base (SOXL card expectation) is corrected by the reviewed commit.
# No policy, order, Kiwoom, state, ledger or journal change. The pinned hash of the independent check changes, so its
# "confirmed before" record starts again for buys and sells. ASCII only (Windows PowerShell 5.1).
# Undo: git revert -m 1 of the merge commit.
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('EXIT_BUY_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class ExitBuyConsoleHandles {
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
    $consoleHandles = [ExitBuyConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge exit-buy (no buy of a symbol whose card says sell; a trim card caps it). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$approvedKst = '2026-12-30'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\exit-buy'
$mt = Join-Path $repo '.claude\worktrees\xb-merged'
$base = '05d958974643870206aae025c3ef094650250f3e'
$tip = '1524b2f9b39ce6df512fd01437534f5160897529'
$branch = 'worktree-exit-buy'
$judge = Join-Path $repo 'docs\claude\exit-buy-judge-report.md'
$judgeHash = '985fa44e2c76ef7f98de243be1208c6614adddc019a746701308ccbb8efb9974'
$paths = @(
    'docs/claude/exit-buy-report.md'
    'docs/claude/t2rc-check-run.ps1'
    'docs/claude/t2rc-oracle.py'
    'manage-us-stock-strategy/references/auto-core-decision.md'
    'manage-us-stock-strategy/scripts/auto_core_decide.py'
    'manage-us-stock-strategy/scripts/auto_core_replay.py'
    'manage-us-stock-strategy/scripts/auto_core_tickets.py'
    'manage-us-stock-strategy/tests/test_auto_core_decide.py'
    'manage-us-stock-strategy/tests/test_auto_core_exit_buy.py'
    'manage-us-stock-strategy/tests/test_t2rc_exit_buy.py'
    'manage-us-stock-strategy/tests/test_t2rc_isolate.py'
) | Sort-Object

function Test-Windows {
    $kst = [DateTime]::UtcNow.AddHours(9)
    if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST; ask for a new card') }
    $minute = $kst.Hour * 60 + $kst.Minute
    if ($minute -lt 540) { Stop-Merge 'before 09:00 KST (the core of today runs first); try again after 09:00' }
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
# This merge starts the "confirmed before" record of the independent check anew: a ticket of today would lose its
# confirmation in the next alert. So a day with a ticket waits.
$waiting = @($core.tickets | Where-Object { $_ }).Count + @($core.dashboard.orders | Where-Object { $_ }).Count
if ($waiting -ne 0) { Stop-Merge 'a ticket of today waits for its session; do not merge today, tell the project thread' }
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
$overlap = @($moved | Where-Object { ($paths -contains $_) -or ($_ -match '^(manage-us-stock-strategy|stock-strategy-system|workspace/policies|tools)/') })
if ($overlap.Count -ne 0) { Stop-Merge ('code, policy or a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }
$otherCode = @(git -C $repo status --porcelain --untracked-files=no -- manage-us-stock-strategy stock-strategy-system workspace/policies tools)
if ($otherCode.Count -ne 0) { Stop-Merge ('main has other uncommitted code or policy changes: ' + ($otherCode -join ' | ')) }
if ((git -C $wt rev-parse HEAD).Trim() -ne $tip) { Stop-Merge ('worktree head is not ' + $tip.Substring(0, 8)) }
$wtStatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wtStatus.Count -ne 0) { Stop-Merge ('worktree not clean: ' + ($wtStatus -join ' | ')) }
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
if (Test-Path -LiteralPath $mt) { Stop-Merge 'the temporary worktree xb-merged already exists; tell the project thread' }
$start = (git -C $repo rev-parse HEAD).Trim()
git -C $repo worktree add -q --detach $mt $start
if ($LASTEXITCODE -ne 0) { Stop-Merge 'could not make the temporary worktree' }
git -C $mt merge --no-ff -q -m "Merge exit-buy (a sell card takes no buy, a trim card caps it, a stopped morning hands on its facts and alerts; the independent check follows; K3, Judge PASS)" `
    -m "Build card 2026-12-30 01:31:33 KST (exit-buy-proposal-2026-12-25.md section 0); merged by the user in their own PowerShell. Builder docs/claude/exit-buy-report.md, Judge docs/claude/exit-buy-judge-report.md (PASS)." `
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKidtD7yrXQ6iPvu8vn" $tip
if ($LASTEXITCODE -ne 0) { git -C $mt merge --abort; git -C $repo worktree remove $mt; Stop-Merge 'merge failed in the temporary worktree; main is unchanged' }
$merged = (git -C $mt rev-parse HEAD).Trim()
git -C $repo diff --quiet $tip $merged -- $paths
if ($LASTEXITCODE -ne 0) { git -C $repo worktree remove $mt; Stop-Merge 'merged files differ from the judged commit; main is unchanged' }
Write-Output 'Running the tests on the merged state (about 10 minutes; nothing on main changes meanwhile)...'
Push-Location $mt
$fails = @()
foreach ($p in @('test_growth_engine*.py', 'test_portfolio_exposure*.py', 'test_policy_a*.py', 'test_t2rc*.py',
                 'test_reconcile*.py', 'test_*registration*.py', 'test_score*.py', 'test_ic_core*.py')) {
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
if ($LASTEXITCODE -ne 0) { Write-Output 'EXIT_BUY_WARN temporary worktree not removed; tell the project thread' }
if ($mtStatus.Count -ne 0) { Stop-Merge ('temporary worktree not clean after the tests: ' + ($mtStatus -join ' | ')) }
if ($fails.Count -ne 0) { Stop-Merge ('tests failed before merge: ' + ($fails -join ',')) }
$fail1 = @($out1 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
if ($fail1.Count -ne 0) { Stop-Merge ('test_auto_core: failures: ' + ($fail1 -join ' | ')) }
if (-not ($out1 | Where-Object { $_ -match '^Ran 761 tests ' })) { Stop-Merge 'test_auto_core did not run 761 tests' }
if (-not ($out1 | Where-Object { $_ -match '^OK( \(skipped=\d+\))?$' })) { Stop-Merge 'test_auto_core summary is not OK' }
Test-Windows
Write-Output 'CHECKS_OK'

if ((git -C $repo rev-parse HEAD).Trim() -ne $start) { Stop-Merge 'main moved while the tests ran; run the same line again' }
git -C $repo merge --ff-only -q $merged
if ($LASTEXITCODE -ne 0) { Stop-Merge 'fast-forward to the tested merge failed; main is unchanged' }
$left = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($left.Count -ne 0) { Write-Output ('EXIT_BUY_WARN merged paths not clean: ' + ($left -join ' | ')) }
Write-Output ('MERGED commit=' + $tip.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'EXIT_BUY_DONE'
