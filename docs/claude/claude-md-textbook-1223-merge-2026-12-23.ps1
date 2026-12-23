# Merge claude-md-textbook-1223 (manual route, protected path CLAUDE.md, wording only): five lines brought up to date.
# User approval to build: typed line in the project thread 2026-12-23 07:37:27 KST
# (record docs/claude/claude-md-textbook-proposal-2026-12-23.md section 9). It does not cover this merge: the merge
# approval is the user running this one line in their own PowerShell on the same day.
# Builder report: docs/claude/claude-md-textbook-1223-report.md. Judge: docs/claude/claude-md-textbook-1223-judge-report.md (PASS).
# No order, no Kiwoom, no policy, state, ledger or journal write. ASCII only (Windows PowerShell 5.1).
# Undo: git revert of the commit this script makes.
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('CLAUDE_MD_TEXTBOOK_STOP ' + $why); exit 2 }
function Get-Sha([string]$p) {
    if (-not (Test-Path -LiteralPath $p)) { return 'missing' }
    return (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower()
}

$kst = [DateTime]::UtcNow.AddHours(9)
$approvedKst = '2026-12-23'
if ($kst.ToString('yyyy-MM-dd') -ne $approvedKst) { Stop-Merge ('approved only on ' + $approvedKst + ' KST; ask again in the thread') }
$minute = $kst.Hour * 60 + $kst.Minute
if ($minute -ge 360 -and $minute -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (the core runs); try again after 09:00' }
if ($minute -ge 1400 -and $minute -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\claude-md-textbook'
$base = 'eb63fb5d7783131324ae72992b0cfb65a219da67'
$oldHash = '0b584d372cee2fa91e88e1dbfab84cb1410b06c4775391112c940648f3e4e29a'
$newHash = '9fc991579f6c1169693d6cface2e84492f2e15945ea796579626f818e9558028'
$reportHash = '4af0a3ccfbb51eb472cd315a487f61dc04451fd7ab3d4032c3e84d208cb866af'
$judgeHash = 'e2ef5fe0be0691ab8c28ce9b11d2ee6b79f6b077e167f591cb04848efb5dd081'
$mainMd = Join-Path $repo 'CLAUDE.md'
$wtMd = Join-Path $wt 'CLAUDE.md'
$mainReport = Join-Path $repo 'docs\claude\claude-md-textbook-1223-report.md'
$wtReport = Join-Path $wt 'docs\claude\claude-md-textbook-1223-report.md'
$judge = Join-Path $repo 'docs\claude\claude-md-textbook-1223-judge-report.md'
$paths = @(
    'CLAUDE.md'
    'docs/claude/claude-md-textbook-1223-report.md'
    'docs/claude/claude-md-textbook-1223-judge-report.md'
)

if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck')) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task -and $task.State -eq 'Running') { Stop-Merge ($t + ' running') }
}
if ((Get-Sha $judge) -ne $judgeHash) { Stop-Merge 'judge report missing or changed after review' }
$last = (Get-Content -LiteralPath $judge -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($last -ne 'VERDICT: PASS') { Stop-Merge ('judge verdict: ' + $last) }
$mainBranch = "$(git -C $repo rev-parse --abbrev-ref HEAD)".Trim()
if ($mainBranch -ne 'codex/master-recovery-expansion') { Stop-Merge ('main branch ' + $mainBranch) }
git -C $repo merge-base --is-ancestor $base HEAD
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base is not an ancestor of main' }
$staged = @(git -C $repo diff --cached --name-only)
if ($staged.Count -ne 0) { Stop-Merge ('main has staged changes: ' + ($staged -join ',')) }
$dirty = @(git -C $repo status --porcelain -- CLAUDE.md)
if ($dirty.Count -ne 0) { Stop-Merge 'main CLAUDE.md has uncommitted changes' }
if ((Get-Sha $mainMd) -ne $oldHash) { Stop-Merge 'main CLAUDE.md is not the reviewed old version' }
if ((Get-Sha $wtMd) -ne $newHash) { Stop-Merge 'worktree CLAUDE.md is not the judged version' }
if ((Get-Sha $wtReport) -ne $reportHash) { Stop-Merge 'builder report changed after review' }
if (Test-Path -LiteralPath $mainReport) { Stop-Merge 'builder report already exists on main' }
Write-Output 'CHECKS_OK'

Copy-Item -LiteralPath $wtMd -Destination $mainMd -Force
Copy-Item -LiteralPath $wtReport -Destination $mainReport
if (((Get-Sha $mainMd) -ne $newHash) -or ((Get-Sha $mainReport) -ne $reportHash)) {
    Stop-Merge 'copy hash mismatch; nothing committed; tell the project thread'
}
git -C $repo add -- $paths
if ($LASTEXITCODE -ne 0) { Stop-Merge 'git add failed; nothing committed; tell the project thread' }
git -C $repo commit -q -m "docs(rules): CLAUDE.md five lines brought up to date (claude-md-textbook-1223, manual route, Judge PASS)" `
    -m "decision_mode is read from the policy file, guarded core files wording, docs entry pages, effort wording for Opus/Sonnet 5.5 and later, dev-duty board writes. No authority, limit or approval change." `
    -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_01KuMGKhPBtvb2GrfC3Y9KCx" -- $paths
if ($LASTEXITCODE -ne 0) { Stop-Merge 'git commit failed; tell the project thread' }
$after = @(git -C $repo status --porcelain -- $paths)
if ($after.Count -ne 0) { Write-Output ('CLAUDE_MD_TEXTBOOK_WARN not clean after commit: ' + ($after -join ' | ')) }
if ((Get-Sha $mainMd) -ne $newHash) { Write-Output 'CLAUDE_MD_TEXTBOOK_WARN CLAUDE.md differs from the judged version; tell the project thread' }
git -C $repo log -1 --format="%h %s"
Write-Output 'CLAUDE_MD_TEXTBOOK_DONE'
