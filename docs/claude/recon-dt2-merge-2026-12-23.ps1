# Merge recon-dt2 (manual route, K3): order-ticket outcomes read the broker order date (ust21150 ord_dt) as the
# U.S. trading day; an order whose day cannot be decided holds that outcome (ORDER_DATE_UNRESOLVED).
# User approval to build: card cmsg_0137MRzn9nuDvvQmVxm6WeX9NKmiYwaryzQ2ZwSQww5rLA option A 2026-12-23 00:14:08 KST
# (record docs/claude/recon-dt2-proposal-2026-12-23.md section 0). That card does not cover this merge: the merge
# approval is a new card in the same thread plus the user running this one line in their own interactive PowerShell.
# Builder report: docs/claude/recon-dt2-report.md (on the branch). Judge: docs/claude/recon-dt2-judge-report.md (PASS).
# Known pre-existing failure allowed: test_real_registry_is_schema_valid_and_every_hash_matches (SOXL card, same on base).
# No order, no Kiwoom, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
# Undo: git revert -m 1 of the merge commit.
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('RECON_DT2_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class ReconDt2ConsoleHandles {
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
    $consoleHandles = [ReconDt2ConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge recon-dt2. Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$kst = [DateTime]::UtcNow.AddHours(9)
$approvedKst = '2026-12-23'
if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST; ask for a new card') }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\recon-dt2'
$base = 'fc864681988f97302ecd67a008b778b6f502846e'
$tip = 'ee1f1b9507befa76a9e4f3a11a304c2cb3fec804'
$branch = 'worktree-recon-dt2'
$judge = Join-Path $repo 'docs\claude\recon-dt2-judge-report.md'
$judgeHash = 'a16f8a0acea317d84fef54cb9c9aad142c4ca6507aac3b5336de4c9814a7ea65'
$paths = @(
    'docs/claude/recon-dt2-report.md'
    'manage-us-stock-strategy/references/auto-core-decision.md'
    'manage-us-stock-strategy/schemas/auto-core-decision.schema.json'
    'manage-us-stock-strategy/scripts/auto_core_decide.py'
    'manage-us-stock-strategy/scripts/auto_core_tickets.py'
    'manage-us-stock-strategy/tests/test_auto_core_decide.py'
    'manage-us-stock-strategy/tests/test_auto_core_preon_fix.py'
    'manage-us-stock-strategy/tests/test_auto_core_t1_safety.py'
    'manage-us-stock-strategy/tests/test_auto_core_tickets.py'
    'manage-us-stock-strategy/tests/test_auto_core_tickets_orddt.py'
) | Sort-Object

$minute = $kst.Hour * 60 + $kst.Minute
if ($minute -ge 360 -and $minute -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (the core runs); try again after 09:00' }
if ($minute -ge 1400 -and $minute -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
if (-not (Test-Path -LiteralPath (Join-Path $repo ('workspace\outputs\auto-core\' + $approvedKst + '\decision.json')))) {
    Stop-Merge 'the decision.json of today is not written yet'
}
if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck')) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task -and $task.State -eq 'Running') { Stop-Merge ($t + ' running') }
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
if ((git -C $repo rev-parse $branch).Trim() -ne $tip) { Stop-Merge 'branch tip is not the judged commit ee1f1b9' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$changed = @(git -C $repo diff --name-only $base $tip | Sort-Object)
if (($changed -join '|') -ne ($paths -join '|')) { Stop-Merge ('branch paths: ' + ($changed -join ',')) }
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { ($paths -contains $_) -or ($_ -match '^manage-us-stock-strategy/(scripts|schemas)/') })
if ($overlap.Count -ne 0) { Stop-Merge ('code or a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }
if ((git -C $wt rev-parse HEAD).Trim() -ne $tip) { Stop-Merge 'worktree head is not ee1f1b9' }
$wtStatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wtStatus.Count -ne 0) { Stop-Merge ('worktree not clean: ' + ($wtStatus -join ' | ')) }
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Write-Output 'Running the tests (about 2 minutes)...'
Push-Location $wt
$out1 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core*" 2>&1 | ForEach-Object { "$_" })
$out2 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_ticket_outcomes.py" 2>&1 | ForEach-Object { "$_" })
$t2 = $LASTEXITCODE
Pop-Location
$out1 | Select-Object -Last 3
$out2 | Select-Object -Last 3
$fail1 = @($out1 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
if (($fail1.Count -ne 1) -or ($fail1[0] -notmatch '^FAIL: test_real_registry_is_schema_valid_and_every_hash_matches ')) {
    Stop-Merge ('test_auto_core: unexpected failures: ' + ($fail1 -join ' | '))
}
if (-not ($out1 | Where-Object { $_ -match '^Ran 720 tests ' })) { Stop-Merge 'test_auto_core did not run 720 tests' }
if (-not ($out1 | Where-Object { $_ -match '^FAILED \(failures=1(, skipped=\d+)?\)$' })) { Stop-Merge 'test_auto_core summary is not failures=1' }
if ($t2 -ne 0) { Stop-Merge 'test_score_ticket_outcomes failed before merge' }
Write-Output 'CHECKS_OK'

git -C $repo merge --no-ff -q -m "Merge recon-dt2 (order-ticket outcomes read ord_dt as the U.S. trading day; undecided order days are held; K3, Judge PASS)" `
    -m "Build card 2026-12-23 00:14:08 KST option A (recon-dt2-proposal-2026-12-23.md section 0); merged by the user in their own PowerShell. Builder docs/claude/recon-dt2-report.md, Judge docs/claude/recon-dt2-judge-report.md (PASS)." `
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKhTpwUYxuHbbvff1C6" $tip
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
git -C $repo diff --quiet $tip HEAD -- $paths
if ($LASTEXITCODE -ne 0) { Write-Output 'RECON_DT2_WARN merged files differ from the judged commit; tell the project thread' }
Write-Output ('MERGED commit=' + $tip.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'RECON_DT2_DONE'
