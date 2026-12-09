# Merge devq-judgefirst (manual route, non-authority change to protected path tools/): dev-run check order becomes
# target tests (+schema, test defs) -> Judge -> full suite (new check-full). READY_TO_MERGE still needs full suite OK + Judge PASS.
# User approval: decision card 2026-12-09 13:06:46 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9TVSF6A6WZAvRcYCPwSu7vz, proposal id
# devq-judgefirst-1209; record docs/claude/dev-queue-judge-first-proposal-2026-12-09.md section 10). The merge itself is the
# user's one line in their own interactive PowerShell, only on 2026-12-09 KST.
# Builder report: docs/claude/devq-judgefirst-report.md (in the Builder worktree, merged with this commit).
# Judge report: copied from the Judge worktree after its hash check, merged with this commit (last line VERDICT: PASS).
# Known pre-existing failure allowed: test_dev_pipeline_api_route test_repository_switch_is_off (switch on since 63f3819).
# No order, no Kiwoom, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('DEVQ_JUDGEFIRST_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

$kst = [DateTime]::UtcNow.AddHours(9)
$approvedKst = '2026-12-09'
if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('merge approved only on ' + $approvedKst + ' KST') }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\devq-judgefirst'
$judgeSrc = Join-Path $repo '.claude\worktrees\devq-judgefirst-judge\docs\claude\devq-judgefirst-judge-report.md'
$judgeRel = 'docs/claude/devq-judgefirst-judge-report.md'
$judgeHash = 'b7058a8aa030b4e391d64baaa5e859b4338466a2d67b4bd6cecfa52903fb24a1'
$base = 'ef4c8cf84a18cabb401ed79dccd56d4084ca8e65'
$branch = 'worktree-devq-judgefirst'
$hashes = @{
    'docs/claude/devq-judgefirst-report.md' = '7f7785b3c2d0c6a6f41a26e3f4f712af36aa7caa0d416eecb903594bce17c014'
    'manage-us-stock-strategy/tests/test_dev_pipeline.py' = 'dd29e6d7d59a63f2f9edec04d9543f09873e06db5e21c541a9d5f50a66eb0832'
    'tools/dev-run.ps1' = '3970e030d5dab669cbfe1d4fca7dd16a09ce5ff336a469333b75c71209f4b21e'
    'tools/dev_pipeline/README.md' = 'aad8cf5a2830eeacfa9497f5905b1f0f4893c6fb030a3a2b419e9ff469dac844'
    'tools/dev_pipeline/devpipe.py' = '65bc80fb33da47d8b18dd8ea093588d4bca104a57d8fbca1844fd495ef4410fe'
    'tools/dev_pipeline/judge-prompt.md' = '631ae788230983a711b551cce06bbba71ded0e5ecc46d842a8f5f9686c3c55cd'
}
$paths = @($hashes.Keys | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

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

if (-not (Test-Path -LiteralPath $judgeSrc)) { Stop-Merge 'judge report missing' }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $judgeSrc).Hash.ToLower() -ne $judgeHash) { Stop-Merge 'judge report changed after review' }
$last = (Get-Content -LiteralPath $judgeSrc -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }

$mainBranch = (git -C $repo rev-parse --abbrev-ref HEAD).Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $base HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base is not an ancestor of main' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
$allPaths = @(($paths + $judgeRel) | Sort-Object)
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { $allPaths -contains $_ })
if ($overlap.Count -ne 0) { Stop-Merge ('a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain -- $allPaths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }

if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'worktree missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $base) { Stop-Merge 'worktree head is not base' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-devq-judgefirst' }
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

$judgeDst = Join-Path $wt 'docs\claude\devq-judgefirst-judge-report.md'
Copy-Item -LiteralPath $judgeSrc -Destination $judgeDst
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $judgeDst).Hash.ToLower() -ne $judgeHash) { Stop-Merge 'judge report copy hash differs' }

$msgFile = Join-Path $env:TEMP 'devq-judgefirst-commit-message.txt'
$msg = "feat(dev-pipeline): run the Judge before the full suite; full suite runs after Judge PASS (devq-judgefirst)`n`n" +
       "Manual route, non-authority change to tools/ (user decision card 2026-12-09 13:06:46 KST in the CEO-office project thread,`n" +
       "proposal id devq-judgefirst-1209; merge by the user's own PowerShell line). New order: target tests, schema audit and test defs,`n" +
       "then Judge, then check-full. A Judge FAIL skips the full suite and goes to the one fix pass. write-result writes READY only after`n" +
       "stage full with a full-suite count; merge retest unchanged. Builder docs/claude/devq-judgefirst-report.md,`n" +
       "Judge docs/claude/devq-judgefirst-judge-report.md (PASS). Proposal docs/claude/dev-queue-judge-first-proposal-2026-12-09.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKhJcZbKWkqkmMrZkXX`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $allPaths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
git -C $repo merge --no-ff -q -m "Merge devq-judgefirst (Judge before full suite; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'DEVQ_JUDGEFIRST_DONE'
