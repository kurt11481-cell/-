# Merge gemini-d2box (manual route, AUTHORITY paths): Gemini dedicated account compute box (AppContainer with
# zero capabilities + Job object) runner and its one-time Donghan2 S4U self-test script, with tests.
# User approvals: decision card 2026-12-15 16:57:37 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9QyPSzf3ATy9VbV7utzY5Up, proposal
# gemini-d2box-1215, option 0) and, after the first Judge FAIL, decision card 2026-12-15 18:35:41 KST
# (cmsg_0137MRzn9nuDvvQmVxm6WeX98BNXHtdr7h5SUkE7aBUzcs, proposal gemini-d2box2-1215, option 0), account
# user_01KuMGKfZu1SBYxtMmg4vAiH; records docs/claude/gemini-d2box-proposal-2026-12-15.md section 6,
# docs/claude/gemini-d2box2-proposal-2026-12-15.md section 7, docs/claude/active-decisions.md gemini-d2-auto-1215 row.
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-15 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not run the self-test, register any task,
# create C:\gemini-d2-bin or C:\gemini-d2-state, or change any ACL. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GEMINI_D2BOX_STOP ' + $why); exit 2 }

if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }

function Test-Window {
    $k = [DateTime]::UtcNow.AddHours(9)
    if ($k.ToString('yyyy-MM-dd') -ne '2026-12-15') { Stop-Merge 'merge approved only on 2026-12-15 KST' }
    $m = $k.Hour * 60 + $k.Minute
    if ($m -ge 360 -and $m -lt 540) { Stop-Merge 'inside 06:00-09:00 KST (pause window)' }
    if ($m -ge 1400 -and $m -lt 1425) { Stop-Merge 'inside 23:20-23:45 KST (docs-commit)' }
}
Test-Window

$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$wt = Join-Path $repo '.claude\worktrees\gemini-d2box'
$judge1Src = Join-Path $repo '.claude\worktrees\gemini-d2box-judge\docs\claude\gemini-d2box-judge-report.md'
$judge2Src = Join-Path $repo '.claude\worktrees\gemini-d2box2-judge\docs\claude\gemini-d2box2-judge-report.md'
$judge1Rel = 'docs/claude/gemini-d2box-judge-report.md'
$judge2Rel = 'docs/claude/gemini-d2box2-judge-report.md'
$judge1Hash = '0f7b5c9761f4d3123b07d0b0d1d8273767a96687860915a2b495056a55169cb0'
$judge2Hash = 'b90d647869c856246d1f60d94a7d3833297001bdc8d79341ac5ea9eaeba78fa3'
$boxRel = 'manage-us-stock-strategy/scripts/gemini_d2_box.py'
$ps1Rel = 'manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1'
$testRel = 'manage-us-stock-strategy/tests/test_gemini_d2_box.py'
$authRel = 'tools/dev_pipeline/authority-paths.txt'
$repRel = 'docs/claude/gemini-d2box-report.md'
$hashes = @{
    $boxRel  = 'cf4bf5a60fb92071f186155b3e9bfdc55127f902c979d79fe730f09a70c9accb';
    $ps1Rel  = '87db71ba55384b612d0fbc287d2124a1664baccf2f316585b56e5f9af7d7cd7c';
    $testRel = '25aed75c30df935017f5bd1eef9f165375fe8193f14dd8767cb392faf049176a';
    $authRel = '904b77b51547e794ecce9806d9db6264fb07da8434b7e16933bb0f4eb0a0af28';
    $repRel  = 'bc1ed5082959fa9f62ef8b2dbec8d6e3e35a97a7e5bddebe2a5392b68a101204'
}
$blobs = @{
    $boxRel  = 'adc14fb33e9c88e32480085a777dc8e8a0d4b1e3';
    $ps1Rel  = '6b0b1dfbcb57f3434eb14bbe01f4c1f7e60f73f0';
    $testRel = '3b564caa1ce87327858dc71646d4abd128788cb0';
    $authRel = '72b2024dd0fddd3265517680a5e68f9beca7b2bb'
}
$base = 'cfe3beab7c98c9d82b53f6329218efa558b8e77c'
$branch = 'worktree-gemini-d2box'
$paths = @($repRel, $boxRel, $ps1Rel, $testRel, $authRel)
$allPaths = @(($paths + $judge1Rel + $judge2Rel) | Sort-Object)
$allowedFail = 'test_repository_switch_is_off'

function Get-Sha([string]$p) { (Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLower() }

if (Test-Path -LiteralPath (Join-Path $repo 'workspace\outputs\dev-runs\_lock')) { Stop-Merge 'dev-run lock held' }
$queued = @(Get-ChildItem -LiteralPath (Join-Path $repo 'docs\claude\_dev-queue') -Filter '*.txt' -File -ErrorAction SilentlyContinue)
if ($queued.Count -ne 0) { Stop-Merge 'dev queue not empty' }
foreach ($t in @('InvestmentV2-AutoCore', 'InvestmentV2-AutoCoreDecide', 'InvestmentV2-DevQueue', 'InvestmentV2-DocsCommit',
                 'InvestmentV2-T2rcCheck', 'InvestmentV2-GeminiRoomUp')) {
    $task = Get-ScheduledTask -TaskName $t -ErrorAction SilentlyContinue
    if ($task -and $task.State -eq 'Running') { Stop-Merge ($t + ' running') }
}

foreach ($j in @(@($judge2Src, $judge2Hash, 'VERDICT: PASS'), @($judge1Src, $judge1Hash, ''))) {
    if (-not (Test-Path -LiteralPath $j[0])) { Stop-Merge ('judge report missing: ' + (Split-Path -Leaf $j[0])) }
    if ((Get-Sha $j[0]) -ne $j[1]) { Stop-Merge ('judge report changed after review: ' + (Split-Path -Leaf $j[0])) }
}
$last = (Get-Content -LiteralPath $judge2Src -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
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
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-gemini-d2box' }
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne (($paths | Sort-Object) -join '|')) { Stop-Merge ('worktree paths: ' + ($status -join ',')) }
foreach ($p in $hashes.Keys) {
    if ((Get-Sha (Join-Path $wt $p)) -ne $hashes[$p]) { Stop-Merge ($p + ' changed after review') }
}

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Push-Location $wt
$out1 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*" 2>&1 | ForEach-Object { "$_" })
$out2 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
$out1 | Select-Object -Last 3
$tail1 = ($out1 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($tail1 -ne 'OK') { Stop-Merge ('test_gemini_d2_box* not OK: ' + $tail1) }
$out2 | Select-Object -Last 3
$fail2 = @($out2 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
$tail2 = ($out2 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
$ok2 = ($tail2 -eq 'OK') -or (($tail2 -eq 'FAILED (failures=1)') -and ($fail2.Count -eq 1) -and ($fail2[0] -match $allowedFail))
if (-not $ok2) { Stop-Merge ('test_dev_pipeline* new failure: ' + ($fail2 -join ' | ') + ' / ' + $tail2) }
Write-Output 'CHECKS_OK'
Test-Window

foreach ($j in @(@($judge1Src, $judge1Rel, $judge1Hash), @($judge2Src, $judge2Rel, $judge2Hash))) {
    $dst = Join-Path $wt ($j[1] -replace '/', '\')
    Copy-Item -LiteralPath $j[0] -Destination $dst
    if ((Get-Sha $dst) -ne $j[2]) { Stop-Merge ('judge report copy hash differs: ' + $j[1]) }
}

$msgFile = Join-Path $env:TEMP 'gemini-d2box-commit-message.txt'
$msg = "feat(gemini-d2): compute box runner (AppContainer, zero capabilities, Job object) and Donghan2 S4U self-test (gemini-d2box)`n`n" +
       "gemini_d2_box.run_boxed starts code in an AppContainer with no capabilities, child-process creation blocked,`n" +
       "a two-handle inherit list and a Job (kill on close, one active process, no breakaway), assigned before resume;`n" +
       "token facts are checked before resume or the process is terminated (NOT_BOXED). --selftest runs fixed probes`n" +
       "outside the box (control) then inside it; BOX_PASS only when every probe is proven (control ok, box blocked),`n" +
       "otherwise BOX_UNPROVEN; forbidden-file targets the account itself cannot read are reported as an account-boundary`n" +
       "line (HOLDS/BROKEN/UNMEASURED). register_gemini_d2_boxtest.ps1 is the one-time admin self-test (not run here).`n" +
       "Manual route, authority paths (user decision cards 2026-12-15 16:57:37 and 18:35:41 KST, proposals`n" +
       "gemini-d2box-1215 and gemini-d2box2-1215; merge by the user's own PowerShell line). Builder`n" +
       "docs/claude/gemini-d2box-report.md; Judge docs/claude/gemini-d2box-judge-report.md (FAIL, fixed) and`n" +
       "docs/claude/gemini-d2box2-judge-report.md (PASS).`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKgNEoyR8DL8Ef1cxrW`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $allPaths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
foreach ($p in $blobs.Keys) {
    if ((git -C $wt rev-parse ('HEAD:' + $p)).Trim() -ne $blobs[$p]) { Stop-Merge ('committed blob differs: ' + $p + ' (worktree commit kept, main untouched)') }
}
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',') + ' (worktree commit kept, main untouched)') }
Test-Window
git -C $repo merge --no-ff -q -m "Merge gemini-d2box (Gemini dedicated account compute box and S4U self-test; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output ('main gemini_d2_box.py sha256 ' + (Get-Sha (Join-Path $repo $boxRel)))
Write-Output 'GEMINI_D2BOX_DONE'
