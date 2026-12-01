# Merge panw-k3 (manual route, K3 product approval): add PANW to the new-buy approved products.
# Changes: APPROVED_BUY + PANW (auto_core_tickets.py), PANW canonical identity verified from the SEC 10-K filed 2026-09-10
# (instrument_registry.json, new_buy_instrument_approved stays false, registry_version unchanged), alert_policy.json
# required_canonical_sha256 + nominal multiplier PANW 1 + card_stock_core ends with PANW, one new and two adjusted tests.
# Approval: owner typed 2026-11-28 15:17:27 KST (panw-k3-1128), owner card 2026-12-01 09:14:25 KST 'start (panw-k3-1128)'
# (docs/claude/panw-k3-proposal-2026-11-28.md section 6); merge = the owner's own run of this script, on 2026-12-01 KST only.
# Builder: worktree .claude/worktrees/panw-k3 (branch worktree-panw-k3, HEAD 4e3bdc1, UNCOMMITTED changes).
# Judge: independent read-only session, VERDICT: PASS (docs/claude/panw-k3-judge-report.md, placed in the main tree).
# Main moved after the base (0942b3e evcal-path changed event_calendar.py and its test; the ceo-view dev-run of 2026-12-01
# may add ceo_view_extract.py and its test): moved paths outside docs/claude are
# allowed only when they are not merged paths, and the targeted tests run on the main tree after the copy (rolled back on
# failure). Every check runs before anything is changed; any mismatch stops with no change (fail-closed). No order, no
# Kiwoom, no auto_core run, no state, ledger or journal write. ASCII only (PS 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('PANW_K3_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class PanwK3ConsoleHandles {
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
    $consoleHandles = [PanwK3ConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge panw-k3 (PANW new-buy product approval). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$kst = [DateTime]::UtcNow.AddHours(9)
$approvedKst = '2026-12-01'
if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST') }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\panw-k3'
$wtBranch = 'worktree-panw-k3'
$baseCommit = '4e3bdc1b1a9fd71cfefa062af6069a988923cebc'
$judgeSrc = Join-Path $repo 'docs\claude\panw-k3-judge-report.md'
$judgeRel = 'docs/claude/panw-k3-judge-report.md'
$judgeSha = 'da73c39a907f2854a8b51b37b6afcf3a9fccf520fc99262bd57b35bbef325ee1'
# sha256 of each Builder worktree file as reviewed by the Judge (Judge report sha256 table, CRLF bytes).
$expected = [ordered]@{
    'workspace/policies/instrument_registry.json'                  = '28ecf478760518d2d0a89128232fdab6d5087101c7f5653a11ef19e7977b46cb'
    'stock-strategy-system/alert_policy.json'                      = '584b6dd7d4a113d2606b15ab3f1bad14185e4daca40b04cb3daca6503edb568f'
    'manage-us-stock-strategy/scripts/auto_core_tickets.py'        = '6cdd3edc4f2a636bebe2666d7a477236ccf24d8304f06d0f1fb7ba823def44a4'
    'manage-us-stock-strategy/tests/test_panw_k3_registration.py'  = '18d70529172ebb99307f09e46a2b597b04393b6ec5ee6351b10e528ece2a309e'
    'manage-us-stock-strategy/tests/test_swing_k3_registration.py' = '46874d563a0f1d193feb4faa85337270febaf2f6c300965f000b5e492aa68912'
    'manage-us-stock-strategy/tests/test_portfolio_exposure.py'    = '093f27482c188ab075935952d8336a36363527782db17e7e03560292e0578ec4'
    'docs/claude/panw-k3-report.md'                                = 'b49b22435080552f2ac89f5c234808f310afcfd09bdfffe45b6d3d654a4105d5'
}
$paths = @($expected.Keys)
$allPaths = @($paths + $judgeRel)
$docPaths = @($allPaths | Where-Object { $_.StartsWith('docs/claude/') })
$codePaths = @($allPaths | Where-Object { -not $_.StartsWith('docs/claude/') })
function Get-Sha([string]$full) {
    if (-not (Test-Path -LiteralPath $full -PathType Leaf)) { return '' }
    return (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLowerInvariant()
}
function Get-Full([string]$root, [string]$rel) { return (Join-Path $root ($rel -replace '/', '\')) }
function Get-Expected([string]$rel) { if ($rel -eq $judgeRel) { return $judgeSha } return $expected[$rel] }

# --- operating windows and locks (checked at start and again right before the copy) ---
function Test-Windows {
    $now = [DateTime]::UtcNow.AddHours(9)
    if ($now.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST') }
    $tueSat = @('Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday') -contains $now.DayOfWeek.ToString()
    $minute = $now.Hour * 60 + $now.Minute
    if ($tueSat -and $minute -ge 345 -and $minute -lt 540) { Stop-Merge 'inside Tue-Sat 05:45-09:00 KST (auto-core)' }
    # 22:50 start limit so the main-tree tests end before the 23:05 docs-commit window
    if ($minute -ge 1370 -and $minute -lt 1425) { Stop-Merge 'inside 22:50-23:45 KST (docs-commit window and test time)' }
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

# --- Judge report (main tree, untracked until this commit) ---
if ((Get-Sha $judgeSrc) -ne $judgeSha) { Stop-Merge 'judge report missing or changed since review' }
$judgeLast = @(Get-Content -LiteralPath $judgeSrc -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1)
if ($judgeLast.Count -ne 1 -or $judgeLast[0].Trim() -ne 'VERDICT: PASS') { Stop-Merge 'judge verdict is not PASS' }
if (-not (Select-String -LiteralPath $judgeSrc -SimpleMatch '4e3bdc1b1a9fd71cfefa062af6069a988923cebc' -Quiet)) { Stop-Merge 'judge report does not name the reviewed base' }

# --- main tree: branch, base, clean target paths ---
$mainBranch = (git -C $repo rev-parse --abbrev-ref HEAD).Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $baseCommit HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'main HEAD does not contain the reviewed base 4e3bdc1' }
$moved = @(git -C $repo diff --name-only $baseCommit HEAD)
$notDocs = @($moved | Where-Object { $_ -and (-not $_.StartsWith('docs/claude/')) })
$notDocsTargets = @($notDocs | Where-Object { $codePaths -contains $_ })
if ($notDocsTargets.Count -ne 0) { Stop-Merge ('a merged code path changed on main since 4e3bdc1: ' + ($notDocsTargets -join ',')) }
# only the reviewed evcal-path commit (0942b3e) may have moved code since the base (Judge report, remaining risk 1),
# plus the two new files the ceo-view dev-run may merge today (its own Builder/Judge; not merged paths, tested after copy)
$allowedMoved = @('manage-us-stock-strategy/scripts/event_calendar.py', 'manage-us-stock-strategy/tests/test_event_calendar.py',
                  'manage-us-stock-strategy/scripts/ceo_view_extract.py', 'manage-us-stock-strategy/tests/test_ceo_view_extract.py')
$notDocsOther = @($notDocs | Where-Object { ($allowedMoved -notcontains $_) -and (-not $_.StartsWith('"docs/claude/')) })
if ($notDocsOther.Count -ne 0) { Stop-Merge ('main changed outside docs/claude since 4e3bdc1 beyond the evcal-path and ceo-view files: ' + ($notDocsOther -join ',')) }
if ($notDocs.Count -ne 0) { Write-Output ('NOTE main changed outside docs/claude since 4e3bdc1 (not merged paths, tested after copy): ' + ($notDocs -join ',')) }
$movedTargets = @($moved | Where-Object { $allPaths -contains $_ })
foreach ($m in $movedTargets) {
    if ((Get-Sha (Get-Full $repo $m)) -ne (Get-Expected $m)) { Stop-Merge ('a merged doc path changed on main since base: ' + $m) }
}
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$dirtyCode = @(git -C $repo status --porcelain --untracked-files=all -- $codePaths)
if ($dirtyCode.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirtyCode -join ' | ')) }
$otherCode = @(git -C $repo status --porcelain --untracked-files=no -- manage-us-stock-strategy stock-strategy-system workspace/policies)
if ($otherCode.Count -ne 0) { Stop-Merge ('main has other uncommitted code changes: ' + ($otherCode -join ' | ')) }
foreach ($d in $docPaths) {
    $h = Get-Sha (Get-Full $repo $d)
    if ($h -ne '' -and $h -ne (Get-Expected $d)) { Stop-Merge ('main copy differs from the reviewed file: ' + $d) }
}

# --- Builder worktree: head, exact change set, hashes ---
if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'Builder worktree missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $baseCommit) { Stop-Merge 'worktree head is not 4e3bdc1' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $wtBranch) { Stop-Merge 'worktree branch is not worktree-panw-k3' }
function Test-WorktreeSet {
    $st = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3).Trim('"') } | Sort-Object)
    if (($st -join '|') -ne (($paths | Sort-Object) -join '|')) { Stop-Merge ('worktree change set: ' + ($st -join ',')) }
    foreach ($p in $paths) {
        if ((Get-Sha (Get-Full $wt $p)) -ne $expected[$p]) { Stop-Merge ('worktree file changed since Judge: ' + $p) }
    }
}
Test-WorktreeSet

# --- targeted tests (Builder prompt list; one known baseline failure allowed in test_auto_core*.py) ---
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
function Invoke-Targeted([string]$root) {
    Push-Location $root
    $n = 0
    $patterns = @('test_panw_k3_registration.py', 'test_swing_k3_registration.py', 'test_portfolio_exposure*.py',
                  'test_qqq_registration.py', 'test_policy_a.py', 'test_reconcile_broker_state.py',
                  'test_validate_decision_record.py', 'test_v2_2_tactical_radar.py', 'test_instrument_identity_authority.py',
                  'test_portfolio_decision_order_intent.py', 'test_event_calendar*.py')
    if (Test-Path -LiteralPath (Join-Path $root 'manage-us-stock-strategy\tests\test_ceo_view_extract.py')) { $patterns += 'test_ceo_view_extract*.py' }
    foreach ($p in $patterns) {
        python -B -m unittest discover -s manage-us-stock-strategy/tests -p $p 2>&1 | Select-Object -Last 3
        if ($LASTEXITCODE -ne 0) { $n += 1; Write-Output ('FAILED ' + $p) }
    }
    # test_auto_core*.py: exactly the one baseline failure is allowed = RegistryTests real registry, subTest SOXL,
    # assertIsNone(trim_target_weight) on the SOXL card TRIM 0.10 (Judge report item 7, same line on the base).
    $coreOut = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p 'test_auto_core*.py' 2>&1 | ForEach-Object { "$_".TrimEnd() })
    $coreExit = $LASTEXITCODE
    $coreOut | Select-Object -Last 3
    $bad = @($coreOut | Where-Object { $_ -match '^(FAIL|ERROR): ' })
    $asserts = @($coreOut | Where-Object { $_ -match '^AssertionError' })
    $baselineLine = '^FAIL: test_real_registry_is_schema_valid_and_every_hash_matches \(.*RegistryTests\.test_real_registry_is_schema_valid_and_every_hash_matches\) \(symbol=''SOXL''\)$'
    $baselineAssert = '^AssertionError: 0\.1 is not None$'
    if ($bad.Count -gt 1 -or ($bad.Count -eq 1 -and ($bad[0] -notmatch $baselineLine -or $asserts.Count -ne 1 -or $asserts[0] -notmatch $baselineAssert))) {
        $n += 1; Write-Output ('FAILED test_auto_core*.py beyond the baseline: ' + (($bad + $asserts) -join ' | '))
    }
    if ((@(0, 1) -notcontains $coreExit) -or (-not ($coreOut -match '^Ran \d+ tests? in ')) -or
        (-not ($coreOut -match '^(OK( \(.*\))?|FAILED \(failures=1(, skipped=\d+)?\))$'))) {
        $n += 1; Write-Output 'FAILED test_auto_core*.py did not finish as expected'
    }
    python -B manage-us-stock-strategy/scripts/validate_schema_contracts.py 2>&1 | Select-Object -Last 3
    if ($LASTEXITCODE -ne 0) { $n += 1; Write-Output 'FAILED validate_schema_contracts' }
    python -B manage-us-stock-strategy/scripts/validate_registry_consistency.py --registry workspace/policies/instrument_registry.json --policy stock-strategy-system/alert_policy.json 2>&1 | Select-Object -Last 3
    if ($LASTEXITCODE -ne 0) { $n += 1; Write-Output 'FAILED validate_registry_consistency' }
    Pop-Location
    return $n
}
# quick check in the worktree before anything changes (the full set runs on main after the copy)
Push-Location $wt
$fails = 0
python -B -m unittest discover -s manage-us-stock-strategy/tests -p 'test_panw_k3_registration.py' 2>&1 | Select-Object -Last 3
if ($LASTEXITCODE -ne 0) { $fails += 1; Write-Output 'FAILED test_panw_k3_registration.py (worktree)' }
Pop-Location
if ($fails -ne 0) { Stop-Merge 'targeted tests failed before merge' }
Test-WorktreeSet
if ((Get-Sha $judgeSrc) -ne $judgeSha) { Stop-Merge 'judge report changed during checks' }
Test-Windows
Write-Output 'CHECKS_OK'

# --- apply: copy the 7 files (Judge report already in main), verify, test on main, one commit; roll back on any failure ---
$existed = @{}
foreach ($p in $allPaths) { $existed[$p] = Test-Path -LiteralPath (Get-Full $repo $p) -PathType Leaf }
function Restore-Main {
    git -C $repo reset -q -- $allPaths 2>&1 | Out-Null
    foreach ($p in $allPaths) {
        $full = Get-Full $repo $p
        if ($existed[$p]) {
            git -C $repo cat-file -e ('HEAD:' + $p) 2>$null
            if ($LASTEXITCODE -eq 0) { git -C $repo checkout -q HEAD -- $p 2>&1 | Out-Null }
        } elseif (Test-Path -LiteralPath $full) {
            Remove-Item -LiteralPath $full -Force -ErrorAction SilentlyContinue
        }
    }
    $left = @(git -C $repo status --porcelain --untracked-files=all -- $allPaths | Where-Object { $_ -notmatch '^\?\? docs/claude/' })
    $leftNew = @($allPaths | Where-Object { (-not $existed[$_]) -and (Test-Path -LiteralPath (Get-Full $repo $_)) })
    if ($left.Count -ne 0 -or $leftNew.Count -ne 0) { Write-Host ('ROLLBACK_INCOMPLETE ' + (($left + $leftNew) -join ' | ')) }
}
$committed = $false
function Undo-Copy([string]$why) { Restore-Main; $script:committed = $true; Stop-Merge ($why + ' (rolled back)') }
try {
foreach ($p in $paths) {
    try {
        Copy-Item -LiteralPath (Get-Full $wt $p) -Destination (Get-Full $repo $p) -Force -ErrorAction Stop
    } catch {
        Undo-Copy ('copy failed: ' + $p)
    }
}
foreach ($p in $allPaths) {
    if ((Get-Sha (Get-Full $repo $p)) -ne (Get-Expected $p)) { Undo-Copy ('main copy hash mismatch: ' + $p) }
}
Write-Host 'TESTING main tree with the copied files (several minutes, output shown at the end). Do not close this window; Ctrl+C only.'
$mainFails = @(Invoke-Targeted $repo)
$mainFailCount = $mainFails[-1]
$mainFails | Select-Object -SkipLast 1
if (($mainFailCount -isnot [int]) -or ($mainFailCount -ne 0)) { Undo-Copy 'targeted tests failed on main copies' }
git -C $repo add -- $allPaths
if ($LASTEXITCODE -ne 0) { Undo-Copy 'git add failed' }
$stagedNow = @(git -C $repo diff --cached --name-only)
$extra = @($stagedNow | Where-Object { $allPaths -notcontains $_ })
if ($extra.Count -ne 0) { Undo-Copy ('unexpected staged path: ' + ($extra -join ',')) }
foreach ($c in $codePaths) {
    if ($stagedNow -notcontains $c) { Undo-Copy ('code path not staged: ' + $c) }
}
git -C $repo commit -q -m 'policy(panw-k3): approve PANW for new buys (APPROVED_BUY, verified SEC 10-K identity, multiplier 1, card_stock_core)' -m 'Owner typed 2026-11-28 15:17 KST and owner card 2026-12-01 09:14 KST (panw-k3-1128). Judge: docs/claude/panw-k3-judge-report.md PASS'
if ($LASTEXITCODE -ne 0) { Undo-Copy 'git commit failed' }
$committed = $true
} finally {
    if (-not $committed) { Restore-Main; Write-Host 'PANW_K3_INTERRUPTED (main restored)' }
}
$after = @(git -C $repo status --porcelain -- $allPaths)
if ($after.Count -ne 0) { Write-Output ('WARN paths not clean after commit: ' + ($after -join ' | ')) }
Write-Output ('COMMITTED main=' + (git -C $repo rev-parse --short HEAD).Trim() + ' files=' + $stagedNow.Count)
Write-Output 'PANW_K3_DONE'
