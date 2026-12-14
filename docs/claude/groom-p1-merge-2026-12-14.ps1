# Merge groom-p1 (manual route, AUTHORITY change to protected path tools/): add 6 Gemini room launcher files
# (run by the elevated groom-up Windows task) to tools/dev_pipeline/authority-paths.txt (8 lines: blank + comment + 6 paths).
# User approval: decision card 2026-12-14 22:11:30 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9WNZYvGT28wTo3iQjVLCUcA, proposal id
# groom-p1-1214, option index 0 (approve, proceed tonight), account user_01KuMGKfZu1SBYxtMmg4vAiH; record
# docs/claude/groom-p1-proposal-2026-12-14.md section 6 and docs/claude/active-decisions.md gemini-collab-1214 row).
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-14 KST.
# Builder report: docs/claude/groom-p1-report.md (Builder worktree). Judge report: copied from the Judge worktree after its
# hash check (last line VERDICT: PASS). Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GROOM_P1_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

function Test-Window {
    $k = [DateTime]::UtcNow.AddHours(9)
    if ($k.ToString('yyyy-MM-dd') -ne '2026-12-14') { Stop-Merge 'merge approved only on 2026-12-14 KST' }
    $m = $k.Hour * 60 + $k.Minute
    if ($m -ge 1400 -and $m -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
}
Test-Window

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\groom-p1'
$judgeSrc = Join-Path $repo '.claude\worktrees\groom-p1-judge\docs\claude\groom-p1-judge-report.md'
$judgeRel = 'docs/claude/groom-p1-judge-report.md'
$judgeHash = '5bc0f90b04c9c2a7ae27fa41afc3e5e96811e1a308077f25feebc6ca95396b84'
$apRel = 'tools/dev_pipeline/authority-paths.txt'
$apHash = '706bd6bd7dec8040384a22551f4de52f503b1ec1470f6c59b0d74bc032124a09'
$apBlob = '645100bffb2bda35d36ab47c507b7d64a711f45c'
$repRel = 'docs/claude/groom-p1-report.md'
$base = 'd04e7637d0966f877103b7430709ec6c3181c24a'
$branch = 'worktree-groom-p1'
$paths = @($repRel, $apRel)
$allPaths = @(($paths + $judgeRel) | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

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
$moved = @(git -C $repo diff --name-only $base HEAD)
$overlap = @($moved | Where-Object { $allPaths -contains $_ })
if ($overlap.Count -ne 0) { Stop-Merge ('a merged path changed on main since base: ' + ($overlap -join ',')) }
$dirty = @(git -C $repo status --porcelain -- $allPaths)
if ($dirty.Count -ne 0) { Stop-Merge ('uncommitted main change on a merged path: ' + ($dirty -join ' | ')) }

if (-not (Test-Path -LiteralPath $wt)) { Stop-Merge 'worktree missing' }
if ((git -C $wt rev-parse HEAD).Trim() -ne $base) { Stop-Merge 'worktree head is not base' }
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-groom-p1' }
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne (($paths | Sort-Object) -join '|')) { Stop-Merge ('worktree paths: ' + ($status -join ',')) }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $wt $apRel)).Hash.ToLower() -ne $apHash) { Stop-Merge 'authority-paths.txt changed after review' }
Write-Output ('builder report sha256 ' + (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $wt $repRel)).Hash.ToLower())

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
Test-Window

$judgeDst = Join-Path $wt 'docs\claude\groom-p1-judge-report.md'
Copy-Item -LiteralPath $judgeSrc -Destination $judgeDst
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $judgeDst).Hash.ToLower() -ne $judgeHash) { Stop-Merge 'judge report copy hash differs' }

$msgFile = Join-Path $env:TEMP 'groom-p1-commit-message.txt'
$msg = "chore(dev-pipeline): protect the Gemini room launcher files as authority paths (groom-p1)`n`n" +
       "Manual route, authority change to tools/ (user decision card 2026-12-14 22:11:30 KST in the CEO-office project thread,`n" +
       "proposal id groom-p1-1214; merge by the user's own PowerShell line). Adds 6 paths run or copied by the elevated`n" +
       "groom-up Windows task, so later pipeline changes to them end NEEDS_APPROVAL. Condition P1 of`n" +
       "docs/claude/groom-up-xreview-2026-12-14.md. Builder docs/claude/groom-p1-report.md, Judge`n" +
       "docs/claude/groom-p1-judge-report.md (PASS). Proposal docs/claude/groom-p1-proposal-2026-12-14.md.`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKh3ft7mJqyhijE9hwy`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $allPaths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
$ns = [string](git -C $wt diff --numstat $base HEAD -- $apRel | Select-Object -First 1)
$nsPair = (($ns -split "`t")[0..1]) -join ' '
if ($nsPair -ne '8 0') { Stop-Merge ('committed numstat not 8 0: ' + $ns + ' (worktree commit kept, main untouched)') }
$blob = (git -C $wt rev-parse ('HEAD:' + $apRel)).Trim()
if ($blob -ne $apBlob) { Stop-Merge ('committed blob ' + $blob + ' (worktree commit kept, main untouched)') }
Test-Window
git -C $repo merge --no-ff -q -m "Merge groom-p1 (Gemini room launcher files as authority paths; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output 'GROOM_P1_DONE'
