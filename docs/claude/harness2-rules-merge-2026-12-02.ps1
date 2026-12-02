# Merge harness2-rules (manual route, non-authority change to protected path tools/):
# three rule lines in tools/dev_pipeline/builder-rules.md (2) and tools/dev_pipeline/README.md (1).
# User approval: typed in the CEO-office project thread 2026-12-02 09:26:34 KST
# (record: docs/claude/harness2-rules-proposal-2026-12-02.md section 7). The merge itself is the user's one line in PowerShell.
# Judge: docs/claude/harness2-rules-judge-report.md (last non-empty line must be VERDICT: PASS).
# Known pre-existing failure allowed: test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off (switch on since 63f3819).
# No order, no Kiwoom, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('HARNESS2_RULES_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\harness2-rules'
$base = '78d475885360e4fcbf05524a107456a1abceb337'
$branch = 'worktree-harness2-rules'
$judge = Join-Path $repo 'docs\claude\harness2-rules-judge-report.md'
$hashes = @{
    'docs/claude/harness2-rules-report.md' = '593d82145cda225af5d5a47745a03c75696ee4242e4c4e911bf4b1db91c89da0'
    'tools/dev_pipeline/README.md' = '95376034926da2b89c7e0951f22c0358354fc33dd12cec4056cc258b37f4fae7'
    'tools/dev_pipeline/builder-rules.md' = 'c2fa4b97f4e27787c35afd64c2fb90aea21239466524f749cb5e463c2f013a09'
}
$paths = @($hashes.Keys | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

$kst = [DateTime]::UtcNow.AddHours(9)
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
Write-Output ('judge report sha256 ' + (Get-FileHash -Algorithm SHA256 -LiteralPath $judge).Hash.ToLower())
$last = (Get-Content -LiteralPath $judge -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }
$mainBranch = (git -C $repo rev-parse --abbrev-ref HEAD).Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $base HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base is not an ancestor of main' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { $paths -contains $_ })
if ($overlap.Count -ne 0) { Stop-Merge ('a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain -- $paths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }
if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'worktree missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $base) { Stop-Merge 'worktree head is not base' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-harness2-rules' }
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne ($paths -join '|')) { Stop-Merge ('worktree paths: ' + ($status -join ',')) }
foreach ($p in $paths) {
    $h = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $wt $p)).Hash.ToLower()
    if ($h -ne $hashes[$p]) { Stop-Merge ('hash changed after review: ' + $p) }
}
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Push-Location $wt
$out = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
$out | Select-Object -Last 3
$failLines = @($out | Where-Object { $_ -match '^(FAIL|ERROR): ' })
$tail = ($out | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
$okRun = ($tail -eq 'OK')
$knownOnly = ($tail -eq 'FAILED (failures=1)') -and ($failLines.Count -eq 1) -and ($failLines[0] -match $allowedFail)
if (-not ($okRun -or $knownOnly)) { Stop-Merge ('test_dev_pipeline* new failure: ' + ($failLines -join ' | ') + ' / ' + $tail) }
Write-Output 'CHECKS_OK'

$msgFile = Join-Path $env:TEMP 'harness2-rules-commit-message.txt'
$msg = "docs(dev-pipeline): fix three repeated dev-queue failures as shared rules (harness2-rules)`n`n" +
       "Manual route, non-authority change to tools/ (user typed approval 2026-12-02 09:26:34 KST in the CEO-office project thread;`n" +
       "merge by the user's own PowerShell line). builder-rules.md: core scripts ASCII only; spell out marker names in reports.`n" +
       "README.md: find pinned tests before writing a prompt. Builder docs/claude/harness2-rules-report.md,`n" +
       "Judge docs/claude/harness2-rules-judge-report.md (PASS). Proposal docs/claude/harness2-rules-proposal-2026-12-02.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKi7nxaNKZann1Tjrpr`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $paths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
git -C $repo merge --no-ff -q -m "Merge harness2-rules (three dev-queue rule lines; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'HARNESS2_RULES_DONE'
