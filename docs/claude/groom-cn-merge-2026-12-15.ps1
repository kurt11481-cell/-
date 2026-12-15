# Merge groom-cn (manual route, AUTHORITY paths): the Gemini room launcher passes COMPUTERNAME (Windows API
# GetComputerNameExW, physical NetBIOS name) to its fixed PowerShell child environment; tests updated.
# User approval: decision card 2026-12-15 07:49:08 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9RUhrpxbU9U8jDdCXkewSHd, proposal id
# groom-cn-1215, option index 0, account user_01KuMGKfZu1SBYxtMmg4vAiH; record
# docs/claude/groom-cn-proposal-2026-12-15.md section 7 and docs/claude/active-decisions.md gemini-collab-1214 row).
# The merge itself is the user's one line in their own interactive PowerShell, only on 2026-12-15 KST, outside
# 06:00-09:00 and 23:20-23:45 KST. Known pre-existing failure allowed: test_repository_switch_is_off.
# No order, no Kiwoom, no policy, state, ledger or journal write. Does not install: the admin copy changes only
# with the separate install line. ASCII only (Windows PowerShell 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('GROOM_CN_STOP ' + $why); exit 2 }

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
$wt = Join-Path $repo '.claude\worktrees\groom-cn'
$judgeSrc = Join-Path $repo '.claude\worktrees\groom-cn-judge\docs\claude\groom-cn-judge-report.md'
$judgeRel = 'docs/claude/groom-cn-judge-report.md'
$judgeHash = '5883aee2c457d7fe9d25fc8f221825f4be1264d45208d1a119d4223862481f9d'
$upRel = 'manage-us-stock-strategy/scripts/gemini_room_up.py'
$testRel = 'manage-us-stock-strategy/tests/test_gemini_room_up.py'
$upHash = 'ba93a5c974ba60cf67de35338cb6218554e1a885e8ffdb5e402818fd627f6dc6'
$testHash = 'f8d2cd3667e17673284c7a544b9ae12158ef2cfbc5cc554337b7daecd12063b9'
$upBlob = 'f69d30d7d7d2b147c76a2b7286d61b6f731672a3'
$testBlob = '8101a62fc3cf4b4d15a3e2acfbee9ad44660706e'
$repRel = 'docs/claude/groom-cn-report.md'
$base = '5601403e53b0729e65e7e70b3ec9423091c367c1'
$branch = 'worktree-groom-cn'
$paths = @($repRel, $upRel, $testRel)
$allPaths = @(($paths + $judgeRel) | Sort-Object)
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

if (-not (Test-Path -LiteralPath $judgeSrc)) { Stop-Merge 'judge report missing' }
if ((Get-Sha $judgeSrc) -ne $judgeHash) { Stop-Merge 'judge report changed after review' }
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
if ((git -C $wt rev-parse --abbrev-ref HEAD).Trim() -ne $branch) { Stop-Merge 'worktree branch is not worktree-groom-cn' }
$status = @(git -C $wt status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3) } | Sort-Object)
if (($status -join '|') -ne (($paths | Sort-Object) -join '|')) { Stop-Merge ('worktree paths: ' + ($status -join ',')) }
if ((Get-Sha (Join-Path $wt $upRel)) -ne $upHash) { Stop-Merge 'gemini_room_up.py changed after review' }
if ((Get-Sha (Join-Path $wt $testRel)) -ne $testHash) { Stop-Merge 'test_gemini_room_up.py changed after review' }
Write-Output ('builder report sha256 ' + (Get-Sha (Join-Path $wt $repRel)))

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }
Push-Location $wt
$out1 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room*" 2>&1 | ForEach-Object { "$_" })
$out2 = @(python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*" 2>&1 | ForEach-Object { "$_" })
Pop-Location
$out1 | Select-Object -Last 3
$tail1 = ($out1 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
if ($tail1 -ne 'OK') { Stop-Merge ('test_gemini_room* not OK: ' + $tail1) }
$out2 | Select-Object -Last 3
$fail2 = @($out2 | Where-Object { $_ -match '^(FAIL|ERROR): ' })
$tail2 = ($out2 | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1).Trim()
$ok2 = ($tail2 -eq 'OK') -or (($tail2 -eq 'FAILED (failures=1)') -and ($fail2.Count -eq 1) -and ($fail2[0] -match $allowedFail))
if (-not $ok2) { Stop-Merge ('test_dev_pipeline* new failure: ' + ($fail2 -join ' | ') + ' / ' + $tail2) }
Write-Output 'CHECKS_OK'
Test-Window

$judgeDst = Join-Path $wt 'docs\claude\groom-cn-judge-report.md'
Copy-Item -LiteralPath $judgeSrc -Destination $judgeDst
if ((Get-Sha $judgeDst) -ne $judgeHash) { Stop-Merge 'judge report copy hash differs' }

$msgFile = Join-Path $env:TEMP 'groom-cn-commit-message.txt'
$msg = "fix(gemini-room): pass COMPUTERNAME from the Windows API to the launcher's PowerShell child (groom-cn)`n`n" +
       "Hyper-V cmdlets failed in the fixed child environment ('Value cannot be null. Parameter name: name') because`n" +
       "COMPUTERNAME was missing (preflight 2026-12-14 23:31 KST, diagnosis diag-ps2). child_env now adds it from`n" +
       "GetComputerNameExW(ComputerNamePhysicalNetBIOS), never from the parent environment; an invalid or missing name`n" +
       "leaves the key out and the Hyper-V reads fail closed. Manual route, authority paths (user decision card`n" +
       "2026-12-15 07:49:08 KST, proposal id groom-cn-1215; merge by the user's own PowerShell line). Builder`n" +
       "docs/claude/groom-cn-report.md, Judge docs/claude/groom-cn-judge-report.md (PASS).`n`n" +
       "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`n" +
       "Claude-Session: https://claude.ai/code/session_01KuMGKibDyNtSX3b32HDhPT`n"
[System.IO.File]::WriteAllText($msgFile, $msg, (New-Object System.Text.UTF8Encoding($false)))
git -C $wt add -- $allPaths
git -C $wt commit -q -F $msgFile
if ($LASTEXITCODE -ne 0) { Stop-Merge 'worktree commit failed' }
$commit = (git -C $wt rev-parse HEAD).Trim()
if ((git -C $wt rev-parse ('HEAD:' + $upRel)).Trim() -ne $upBlob) { Stop-Merge 'committed up.py blob differs (worktree commit kept, main untouched)' }
if ((git -C $wt rev-parse ('HEAD:' + $testRel)).Trim() -ne $testBlob) { Stop-Merge 'committed test blob differs (worktree commit kept, main untouched)' }
$names = @(git -C $wt diff --name-only $base HEAD | Sort-Object)
if (($names -join '|') -ne ($allPaths -join '|')) { Stop-Merge ('committed paths: ' + ($names -join ',') + ' (worktree commit kept, main untouched)') }
Test-Window
git -C $repo merge --no-ff -q -m "Merge groom-cn (Gemini room launcher passes COMPUTERNAME from the Windows API; manual route, Judge PASS)" $branch
if ($LASTEXITCODE -ne 0) { git -C $repo merge --abort; Stop-Merge 'merge failed (aborted)' }
$mainUp = Get-Sha (Join-Path $repo $upRel)
Write-Output ('MERGED worktree_commit=' + $commit.Substring(0, 8) + ' main=' + (git -C $repo rev-parse --short HEAD).Trim())
Write-Output ('main gemini_room_up.py sha256 ' + $mainUp)
Write-Output 'GROOM_CN_DONE'
