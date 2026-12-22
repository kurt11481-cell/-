# Merge devq-bapi2 (manual route, K3): API Builder edit rule Edit(./**) under the env scrub, and the two-call probe.
# Merged SWITCHED OFF (docs/claude/devq-api-builder-route.json builder_enabled stays false).
# User approval to build: card cmsg_0137MRzn9nuDvvQmVxm6WeX9AeZhj1GVR6W89M3rDbeLJN option A 2026-12-22 10:04:35 KST
# (proposal devq-bapi2, record docs/claude/devq-bapi2-proposal-2026-12-22.md section 8; one-time exception to the
# one-authority-change rule while gemini-d2he waits). That card does not cover this merge: the merge approval is the
# user running this one line in their own interactive Windows PowerShell.
# Builder report: docs/claude/devq-bapi2-report.md (on the branch). Judge: docs/claude/devq-bapi2-judge-report.md (PASS).
# The branch content is pinned by the judged commit hash and a clean worktree.
# Known pre-existing failure allowed: test_repository_switch_is_off (Judge switch on since the 2026-11-25 card; Judge X2).
# No order, no Kiwoom, no API call, no key read, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('DEVQ_BAPI2_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class DevqBapi2ConsoleHandles {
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
    $consoleHandles = [DevqBapi2ConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge devq-bapi2 (switched off). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$kst = [DateTime]::UtcNow.AddHours(9)
$approvedKst = '2026-12-22'
if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST; ask for a new card') }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\devq-bapi2'
$base = '9b99fedbd9bc31545efdc432c15ae7b604444822'
$tip = 'd2a404a0f3c7bf701482bf1ccf828fa785153002'
$branch = 'worktree-devq-bapi2'
$judge = Join-Path $repo 'docs\claude\devq-bapi2-judge-report.md'
$judgeHash = '4233f0e4ced6bb07e3ba4a009c2c0896ebe7ceef700062c5396afa402cb52e1d'
$paths = @(
    'docs/claude/devq-bapi2-report.md'
    'manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py'
    'manage-us-stock-strategy/tests/test_dev_pipeline_key_absent.py'
    'tools/dev_pipeline/README.md'
    'tools/dev_pipeline/sdk_agent.py'
    'tools/devq-api-probe.ps1'
) | Sort-Object

$tueSat = @('Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday') -contains $kst.DayOfWeek.ToString()
$minute = $kst.Hour * 60 + $kst.Minute
if ($tueSat -and $minute -ge 360 -and $minute -lt 540) { Stop-Merge 'inside Tue-Sat 06:00-09:00 KST' }
if ($minute -ge 1400 -and $minute -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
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
$mainBranch = (git -C $repo rev-parse --abbrev-ref HEAD).Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $base HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base is not an ancestor of main' }
if ((git -C $repo rev-parse $branch).Trim() -ne $tip) { Stop-Merge 'branch tip is not the judged commit d2a404a' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { $paths -contains $_ })
if ($overlap.Count -ne 0) { Stop-Merge ('a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }
$changed = @(git -C $repo diff --name-only $base $tip | Sort-Object)
if (($changed -join '|') -ne ($paths -join '|')) { Stop-Merge ('branch paths: ' + ($changed -join ',')) }
if ((git -C $wt rev-parse HEAD).Trim() -ne $tip) { Stop-Merge 'worktree head is not d2a404a' }
$wtStatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wtStatus.Count -ne 0) { Stop-Merge ('worktree not clean: ' + ($wtStatus -join ' | ')) }
$routeJson = Get-Content -LiteralPath (Join-Path $wt 'docs\claude\devq-api-builder-route.json') -Raw | ConvertFrom-Json
if ($routeJson.builder_enabled -ne $false) { Stop-Merge 'devq-api-builder-route.json is not switched off' }
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Push-Location $wt
$out1 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py" 2>&1 | ForEach-Object { "$_" })
$out2 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py" 2>&1 | ForEach-Object { "$_" })
$t2 = $LASTEXITCODE
Pop-Location
$out1 | Select-Object -Last 3
$out2 | Select-Object -Last 3
$fail1 = @($out1 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
if (($fail1.Count -ne 1) -or ($fail1[0] -notmatch '^FAIL: test_repository_switch_is_off ')) {
    Stop-Merge ('test_dev_pipeline_api_route: unexpected failures: ' + ($fail1 -join ' | '))
}
if (-not ($out1 | Where-Object { $_ -match '^FAILED \(failures=1\)$' })) { Stop-Merge 'test_dev_pipeline_api_route summary is not failures=1' }
if ($t2 -ne 0) { Stop-Merge 'test_dev_pipeline failed before merge' }
Write-Output 'CHECKS_OK'

git -C $repo merge --no-ff -q -m "Merge devq-bapi2 (API Builder edit rule under env scrub, two-call probe; Builder API route still off; K3, Judge PASS)" `
    -m "Build card 2026-12-22 10:04:35 KST option A (devq-bapi2-proposal-2026-12-22.md section 8); merged by the user in their own PowerShell. Builder docs/claude/devq-bapi2-report.md, Judge docs/claude/devq-bapi2-judge-report.md (PASS)." `
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKgvPqdDdxsaWa5GtwL" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
Write-Output ('MERGED branch=' + $tip.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'DEVQ_BAPI2_DONE'
