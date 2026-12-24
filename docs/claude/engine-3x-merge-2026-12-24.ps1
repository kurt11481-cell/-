# Merge engine-3x (manual route, K3): index engine (TQQQ above the 200-day line at month end, else QQQ) - state, one
# to-do line and alerts only. It stays OFF: there is no start record, and this merge does not create one.
# User approval to build: card cmsg_0137MRzn9nuDvvQmVxm6WeX9ChZJX7se2Nrz3Ah4SiWArU 'start now' 2026-12-24 06:40:55 KST
# (record docs/claude/engine-3x-proposal-2026-12-22.md section 11). That card does not cover this merge: the merge
# approval is a new card in the same thread plus the user running this one line in their own interactive PowerShell.
# Two commits: e50adaef (build; first Judge FAIL M1, docs/claude/engine-3x-judge-report.md) and 4aaed77b (fix 1).
# Builder report: docs/claude/engine-3x-report.md (on the branch). Judge of fix 1: docs/claude/engine-3x-judge-report-2.md (PASS).
# Known pre-existing failure allowed: test_real_registry_is_schema_valid_and_every_hash_matches (SOXL card, same on base).
# This merge changes two policy files (alert_policy.json growth_engine section, auto_core.json symbols_extra TQQQ), one
# sentence of the recovery gate document and the pinned hash of the independent check. No order, no Kiwoom, no state,
# ledger or journal write. ASCII only (Windows PowerShell 5.1).
# Undo: git revert -m 1 of the merge commit.
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('ENGINE_3X_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class Engine3xConsoleHandles {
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
    $consoleHandles = [Engine3xConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge engine-3x (engine stays OFF). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$approvedKst = '2026-12-24'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\engine-3x'
$base = 'ed0d9dc001e28406c4fd78c1850bb2b33e04f0df'
$tip = '4aaed77be6dd6c6641652dd86c0d917f24db92e2'
$branch = 'worktree-engine-3x'
$judge = Join-Path $repo 'docs\claude\engine-3x-judge-report-2.md'
$judgeHash = '357a51ea8744ac9284cb340e2ebc052689381ef804a06c1b3f43d2ad72423f17'
$paths = @(
    '.gitignore'
    'docs/claude/engine-3x-report.md'
    'docs/claude/recovery-gate-R-REC1-2026-10-09.md'
    'docs/claude/t2rc-check-run.ps1'
    'docs/claude/t2rc-oracle.py'
    'manage-us-stock-strategy/schemas/auto-core-decision.schema.json'
    'manage-us-stock-strategy/schemas/portfolio-exposure-review.schema.json'
    'manage-us-stock-strategy/scripts/auto_core_decide.py'
    'manage-us-stock-strategy/scripts/growth_engine.py'
    'manage-us-stock-strategy/scripts/growth_engine_inputs.py'
    'manage-us-stock-strategy/scripts/portfolio_exposure.py'
    'manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py'
    'manage-us-stock-strategy/tests/test_growth_engine.py'
    'manage-us-stock-strategy/tests/test_growth_engine_decide.py'
    'manage-us-stock-strategy/tests/test_growth_engine_oracle.py'
    'manage-us-stock-strategy/tests/test_growth_engine_review.py'
    'manage-us-stock-strategy/tests/test_qqq_registration.py'
    'stock-strategy-system/alert_policy.json'
    'workspace/policies/auto_core.json'
    'workspace/policies/growth-engine-qqq-closes-2026.json'
) | Sort-Object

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
if (-not (Test-Path -LiteralPath (Join-Path $repo ('workspace\outputs\auto-core\' + $approvedKst + '\decision.json')))) {
    Stop-Merge 'the decision.json of today is not written yet'
}
if (Test-Path -LiteralPath (Join-Path $repo 'stock-strategy-system\growth_engine_start.json')) {
    Stop-Merge 'an engine start record already exists; this merge expects the engine to be off'
}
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
$overlap = @($moved | Where-Object { ($paths -contains $_) -or ($_ -match '^(manage-us-stock-strategy/(scripts|schemas)|stock-strategy-system|workspace/policies)/') })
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
Write-Output 'Running the tests (about 3 minutes)...'
Push-Location $wt
$fails = @()
foreach ($p in @('test_growth_engine*.py', 'test_portfolio_exposure*.py', 'test_run_portfolio_exposure_review*.py',
                 'test_t2rc*.py', 'test_qqq_registration.py')) {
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
if ($fails.Count -ne 0) { Stop-Merge ('tests failed before merge: ' + ($fails -join ',')) }
$fail1 = @($out1 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
if (($fail1.Count -ne 1) -or ($fail1[0] -notmatch '^FAIL: test_real_registry_is_schema_valid_and_every_hash_matches ')) {
    Stop-Merge ('test_auto_core: unexpected failures: ' + ($fail1 -join ' | '))
}
if (-not ($out1 | Where-Object { $_ -match '^Ran 720 tests ' })) { Stop-Merge 'test_auto_core did not run 720 tests' }
if (-not ($out1 | Where-Object { $_ -match '^FAILED \(failures=1(, skipped=\d+)?\)$' })) { Stop-Merge 'test_auto_core summary is not failures=1' }
$wtStatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wtStatus.Count -ne 0) { Stop-Merge ('worktree not clean after the tests: ' + ($wtStatus -join ' | ')) }
Test-Windows
Write-Output 'CHECKS_OK'

git -C $repo merge --no-ff -q -m "Merge engine-3x (index engine: month-end 200-day line picks TQQQ or QQQ; state, to-do line and alerts only; off until a start record; K3, Judge PASS)" `
    -m "Build card 2026-12-24 06:40:55 KST (engine-3x-proposal-2026-12-22.md section 11); merged by the user in their own PowerShell. Builder docs/claude/engine-3x-report.md, Judge docs/claude/engine-3x-judge-report-2.md (PASS after fix 1; first report docs/claude/engine-3x-judge-report.md)." `
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKfWQvSwhRVqW3azmic" $tip
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
git -C $repo diff --quiet $tip HEAD -- $paths
if ($LASTEXITCODE -ne 0) { Write-Output 'ENGINE_3X_WARN merged files differ from the judged commit; tell the project thread' }
$left = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($left.Count -ne 0) { Write-Output ('ENGINE_3X_WARN merged paths not clean: ' + ($left -join ' | ')) }
Write-Output ('MERGED commit=' + $tip.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'ENGINE_3X_DONE'
