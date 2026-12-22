# Merge devq-bapi (manual route, K3): dev-queue API cap 90 over the last 31 days, closed marker per KST day,
# optional Builder route via the Agent SDK. Merged SWITCHED OFF (docs/claude/devq-api-builder-route.json builder_enabled false).
# User approval: card cmsg_0137MRzn9nuDvvQmVxm6WeX97GnR4KXJqcCAykFrrXHW3k option A 2026-12-22 02:05:44 KST
# (proposal devq-bapi, record docs/claude/devq-bapi-proposal-2026-12-22.md section 8; one-time exception to the
# one-authority-change rule while gemini-d2he waits). Branch commit 776b241 was typed by the user on 2026-12-22 07:29 KST.
# Builder report: docs/claude/devq-bapi-report.md (on the branch). Judge: docs/claude/devq-bapi-judge-report.md (PASS).
# Known pre-existing failure allowed: test_repository_switch_is_off (Judge switch on since 2025-11-25 card; Judge X2).
# The merge itself is the user's one line in their own interactive Windows PowerShell.
# No order, no Kiwoom, no API call, no key read, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('DEVQ_BAPI_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class DevqBapiConsoleHandles {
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
    $consoleHandles = [DevqBapiConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Authority merge devq-bapi (switched off). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

$kst = [DateTime]::UtcNow.AddHours(9)
$approvedKst = '2026-12-22'
if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST; ask for a new card') }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\devq-bapi'
$base = '30484972156739b114a6a3f68be95ee7c8d4b74e'
$tip = '776b241a5ccf29e602ce2a98c2ea55e2b1b98c81'
$branch = 'worktree-devq-bapi'
$judge = Join-Path $repo 'docs\claude\devq-bapi-judge-report.md'
$judgeHash = 'ba422f699b1f5b951efcd4778b3d0535a50418594cabbb703bc548fb2e8c25ae'
$hashes = @{
    'docs/claude/devq-api-builder-route.json' = '709dbe507dca528196ef37232750f287274db9511f48d9861788d678abd16b7d'
    'docs/claude/devq-bapi-report.md' = 'b68199c9495ba617c4693c325f3c1a15944518f5eba8eb8376fba29040eeecb0'
    'manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py' = '274353054e500d8d0255d32651bd94e4a850aebf450a0603305665d4b4d10288'
    'manage-us-stock-strategy/tests/test_dev_pipeline_key_absent.py' = '8e5f71a39a12c468db290cdae87e4ad2ac097493121838e5a49e9ef95d5af937'
    'tools/dev-run.ps1' = '8024c609efb181ea2edd9e283dc701ca0ad62079bb78a48eaec3f2dd9043ed18'
    'tools/dev_pipeline/README.md' = '38101b1a01fd35e3589a4a49b9e603b922147c0c9c58f810761bee2bf5d6f7c5'
    'tools/dev_pipeline/devpipe.py' = '49dbfc35a6dda0838122b5e87a6322055cff4f78f53892e657d0002f43e9a548'
    'tools/dev_pipeline/sdk_agent.py' = 'e684a401f9c7977d3310db7f311b925fb6ce851fcd243b3d72a75c7455c94d7c'
    'tools/devq-api-probe.ps1' = '9ba0995f3e0d124adf74337a017263aaee4412cf44d9d82735061cf9e7e8c3d8'
}
$paths = @($hashes.Keys | Sort-Object)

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
if ((git -C $repo rev-parse $branch).Trim() -ne $tip) { Stop-Merge 'branch tip is not the judged commit 776b241' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { $paths -contains $_ })
if ($overlap.Count -ne 0) { Stop-Merge ('a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain --untracked-files=all -- $paths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }
$changed = @(git -C $repo diff --name-only $base $tip | Sort-Object)
if (($changed -join '|') -ne ($paths -join '|')) { Stop-Merge ('branch paths: ' + ($changed -join ',')) }
if ((git -C $wt rev-parse HEAD).Trim() -ne $tip) { Stop-Merge 'worktree head is not 776b241' }
$wtStatus = @(git -C $wt status --porcelain --untracked-files=all)
if ($wtStatus.Count -ne 0) { Stop-Merge ('worktree not clean: ' + ($wtStatus -join ' | ')) }
foreach ($p in $paths) {
    $h = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $wt $p)).Hash.ToLower()
    if ($h -ne $hashes[$p]) { Stop-Merge ('hash changed after review: ' + $p) }
}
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
$gitRunning = $null
Write-Output 'CHECKS_OK'

git -C $repo merge --no-ff -q -m "Merge devq-bapi (dev-queue API cap 90/31 days, Builder API route switched off; K3, Judge PASS)" `
    -m "User card 2026-12-22 02:05:44 KST option A (devq-bapi-proposal-2026-12-22.md section 8). Builder docs/claude/devq-bapi-report.md, Judge docs/claude/devq-bapi-judge-report.md (PASS)." `
    -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKgvPqdDdxsaWa5GtwL" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
Write-Output ('MERGED branch=' + $tip.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'DEVQ_BAPI_DONE'
