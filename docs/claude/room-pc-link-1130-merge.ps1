# Merge room-pc-link-1130 (manual route, general change on the protected paths .claude/** and CLAUDE.md): add a narrow
# permissions.allow list (6 entries) and two deny lines to .claude/settings.json (ask, existing deny, hooks, worktree and
# effortLevel unchanged), one Session hygiene item in CLAUDE.md (room inbox), the inbox/outbox READMEs, a settings test and
# one pass state in test_kiwoom_order_block_hook.py, and the room state in test_dev_pipeline.py test_settings_json_p9
# (scope added by the owner card 2026-11-30 14:20 KST).
# Start: owner 2026-11-30 13:51 KST, typed in the room thread (docs/claude/room-pc-link-1130-builder-prompt.md status);
# merge = the owner's own run of this script after the Judge wrote VERDICT: PASS in docs/claude/room-pc-link-1130-judge-report.md.
# Every check runs before anything is changed; any mismatch stops with no change (fail-closed). Any failure or
# interruption before the commit restores main to its original bytes. No push, no dev-run / dev-merge / dev-queue,
# no order, no Kiwoom, no state, ledger or journal write. ASCII only (PS 5.1).
$ErrorActionPreference = 'Continue'
function Stop-Merge([string]$why) { Write-Output ('ROOM_STOP ' + $why); exit 2 }

# --- 1. interactive console, then one Enter ---
if ([Console]::IsInputRedirected -or [Console]::IsOutputRedirected -or ($Host.Name -ne 'ConsoleHost') -or `
    (-not [Environment]::UserInteractive)) { Stop-Merge 'not an interactive console' }
$consoleHandles = $false
try {
    Add-Type -TypeDefinition @'
        using System;
        using System.Runtime.InteropServices;
        public static class RoomLinkConsoleHandles {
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
    $consoleHandles = [RoomLinkConsoleHandles]::Both()
} catch {
    $consoleHandles = $false
}
if ($consoleHandles -ne $true) { Stop-Merge 'not an interactive console (handles)' }
$entered = $null
try {
    Write-Host -NoNewline 'Merge room-pc-link-1130 (narrow allow list + 2 deny lines + room inbox item). Press Enter to continue (Ctrl+C cancels): '
    $entered = [Console]::ReadLine()
} catch {
    $entered = $null
}
if ($null -eq $entered) { Stop-Merge 'not an interactive console (input)' }

# --- paths, all relative to this script (no Korean path is read back from git output) ---
$wt = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$repo = (Resolve-Path -LiteralPath (Join-Path $wt '..\..\..')).Path
$selfRel = 'docs/claude/room-pc-link-1130-merge.ps1'
$mainBranchName = 'codex/master-recovery-expansion'
$wtBranchName = 'worktree-room-pc-link-1130'
$baseCommit = '0bd3dee0e3c0ac8adebcf009798a5fc6158f4489'
$baseSettingsSha = 'c341b871a6e0ca473e9ae0d0d1c8fa4c221c359e50e7b1d3c060740015c96a71'
$settingsRel = '.claude/settings.json'
$proposedRel = 'docs/claude/room-pc-link-1130-settings-proposed.json'
$kiwoomRel = 'manage-us-stock-strategy/tests/test_kiwoom_order_block_hook.py'
$claudeRel = 'CLAUDE.md'
$devpipeRel = 'manage-us-stock-strategy/tests/test_dev_pipeline.py'
$judgeRel = 'docs/claude/room-pc-link-1130-judge-report.md'
# Copy list: Builder worktree -> main, same relative path. The proposed settings bytes also go to .claude/settings.json.
# The proposed file itself is copied because both tests read it after the merge.
$copyPaths = @($proposedRel,
               $claudeRel,
               'manage-us-stock-strategy/tests/test_room_pc_link_settings.py',
               $kiwoomRel,
               $devpipeRel,
               'docs/claude/_room-inbox/README.md',
               'docs/claude/_room-outbox/README.md',
               'docs/claude/room-pc-link-1130-builder-report.md',
               $selfRel)
$existingPaths = @($claudeRel, $kiwoomRel, $devpipeRel)
$newPaths = @($copyPaths | Where-Object { $existingPaths -notcontains $_ })
$designPaths = @('docs/claude/room-pc-link-proposal-2026-11-30.md',
                 'docs/claude/room-pc-link-1130-builder-prompt.md',
                 'docs/claude/room-pc-link-1130-judge-prompt.md',
                 'docs/claude/room-pc-link-1130-rc-test.md')
$commitPaths = @($copyPaths + $settingsRel)

function Get-Full([string]$root, [string]$rel) { return (Join-Path $root ($rel -replace '/', '\')) }
function Get-Sha([string]$full) {
    if (-not (Test-Path -LiteralPath $full -PathType Leaf)) { return '' }
    return (Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLowerInvariant()
}
function Get-BytesSha([byte[]]$bytes) {
    $alg = [System.Security.Cryptography.SHA256]::Create()
    try { return (-join ($alg.ComputeHash($bytes) | ForEach-Object { $_.ToString('x2') })) } finally { $alg.Dispose() }
}
# git arguments go in as an array, so PowerShell never consumes a '--' token meant for git.
function Git-Read([string]$dir, [string[]]$argv) { return @(& git --no-optional-locks -C $dir @argv 2>$null) }

$selfFull = Get-Full $wt $selfRel
if (-not $PSCommandPath -or ([IO.Path]::GetFullPath($PSCommandPath) -ne [IO.Path]::GetFullPath($selfFull))) {
    Stop-Merge 'run this script from the Builder worktree copy only'
}
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Stop-Merge 'git not found' }
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { Stop-Merge 'python not found' }

# --- 2. operating windows and locks (checked at start and again right before the copy) ---
function Test-Windows {
    $now = [DateTime]::UtcNow.AddHours(9)
    $tueSat = @('Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday') -contains $now.DayOfWeek.ToString()
    $minute = $now.Hour * 60 + $now.Minute
    if ($tueSat -and $minute -ge 345 -and $minute -lt 540) { Stop-Merge 'inside Tue-Sat 05:45-09:00 KST (auto-core)' }
    if ($minute -ge 1385 -and $minute -lt 1425) { Stop-Merge 'inside 23:05-23:45 KST (docs-commit)' }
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

# --- 3. branches and base ---
$mainBranch = (Git-Read $repo @('rev-parse', '--abbrev-ref', 'HEAD')) -join ''
if ($mainBranch -ne $mainBranchName) { Stop-Merge ('main checkout branch is ' + $mainBranch) }
$wtBranch = (Git-Read $wt @('rev-parse', '--abbrev-ref', 'HEAD')) -join ''
if ($wtBranch -ne $wtBranchName) { Stop-Merge ('Builder worktree branch is ' + $wtBranch) }
$wtHead = (Git-Read $wt @('rev-parse', 'HEAD')) -join ''
if ($wtHead -ne $baseCommit) { Stop-Merge ('Builder worktree HEAD is ' + $wtHead) }
& git --no-optional-locks -C $repo merge-base --is-ancestor $baseCommit HEAD 2>$null
if ($LASTEXITCODE -ne 0) { Stop-Merge 'base commit is not an ancestor of main HEAD' }
$moved = @(Git-Read $repo @('diff', '--name-only', $baseCommit, 'HEAD'))
$notDocs = @($moved | Where-Object { $_ -and (-not $_.StartsWith('docs/claude/')) })
if ($notDocs.Count -ne 0) { Stop-Merge ('main changed outside docs/claude since base: ' + ($notDocs -join ',')) }

# --- 4. Judge report: VERDICT: PASS, base line, merge-sha256 list is the trust source ---
$judgeFull = Get-Full $repo $judgeRel
if (-not (Test-Path -LiteralPath $judgeFull -PathType Leaf)) { Stop-Merge 'judge report missing' }
$judgeLines = @(Get-Content -LiteralPath $judgeFull -Encoding UTF8 | ForEach-Object { "$_".TrimEnd() })
$judgeLast = @($judgeLines | Where-Object { $_.Trim() -ne '' } | Select-Object -Last 1)
if ($judgeLast.Count -ne 1 -or $judgeLast[0].Trim() -ne 'VERDICT: PASS') { Stop-Merge 'judge verdict is not PASS' }
if (@($judgeLines | Where-Object { $_ -ceq ('base: ' + $baseCommit) }).Count -lt 1) { Stop-Merge 'judge report has no base line for the reviewed base' }
$start = -1
for ($i = 0; $i -lt $judgeLines.Count; $i++) { if ($judgeLines[$i] -ceq '## merge-sha256') { $start = $i; break } }
if ($start -lt 0) { Stop-Merge 'judge report has no ## merge-sha256 section' }
$judgeSha = @{}
$dupes = @()
for ($i = $start + 1; $i -lt $judgeLines.Count; $i++) {
    $line = $judgeLines[$i]
    if ($line.StartsWith('## ')) { break }
    if ($line -cmatch '^([0-9a-f]{64})  (\S+)$') {
        if ($judgeSha.ContainsKey($Matches[2])) { $dupes += $Matches[2] } else { $judgeSha[$Matches[2]] = $Matches[1] }
    }
}
$required = @($copyPaths + $designPaths)
if ($dupes.Count -ne 0) { Stop-Merge ('judge hash listed more than once: ' + ($dupes -join ',')) }
$unknown = @($judgeSha.Keys | Where-Object { $required -notcontains $_ })
if ($unknown.Count -ne 0) { Stop-Merge ('judge hash list has unexpected paths: ' + ($unknown -join ',')) }
foreach ($r in $required) { if (-not $judgeSha.ContainsKey($r)) { Stop-Merge ('judge hash list misses ' + $r) } }
function Test-ReviewedFiles {
    foreach ($p in $copyPaths) {
        if ((Get-Sha (Get-Full $wt $p)) -ne $judgeSha[$p]) { Stop-Merge ('Builder file differs from the Judge hash: ' + $p) }
    }
    foreach ($d in $designPaths) {
        if ((Get-Sha (Get-Full $repo $d)) -ne $judgeSha[$d]) { Stop-Merge ('main design file missing or differs from the Judge hash: ' + $d) }
    }
}
Test-ReviewedFiles

# --- 5. main checkout: settings base, CLAUDE.md and kiwoom test equal base, new paths absent, nothing staged ---
function Test-MainState {
    if ((Get-Sha (Get-Full $repo $settingsRel)) -ne $baseSettingsSha) { Stop-Merge 'main .claude/settings.json is not the reviewed base' }
    foreach ($e in $existingPaths) {
        & git --no-optional-locks -C $repo diff --quiet $baseCommit -- $e 2>$null
        if ($LASTEXITCODE -ne 0) { Stop-Merge ('main file differs from base: ' + $e) }
    }
    $dirty = @(Git-Read $repo (@('status', '--porcelain', '--untracked-files=all', '--') + $existingPaths + $settingsRel))
    if ($dirty.Count -ne 0) { Stop-Merge ('main existing files not clean: ' + ($dirty -join ' | ')) }
    foreach ($n in $newPaths) {
        if (Test-Path -LiteralPath (Get-Full $repo $n)) { Stop-Merge ('new path already exists on main: ' + $n) }
    }
    $staged = @(Git-Read $repo @('diff', '--cached', '--name-only'))
    if ($staged.Count -ne 0) { Stop-Merge 'main has staged changes' }
}
Test-MainState

# --- 6. Builder worktree change set = the copy list exactly (a BLOCKED file also stops here) ---
$st = @(Git-Read $wt @('status', '--porcelain', '--untracked-files=all') | ForEach-Object { $_.Substring(3).Trim('"') } | Sort-Object)
if (($st -join '|') -ne (($copyPaths | Sort-Object) -join '|')) { Stop-Merge ('Builder worktree change set: ' + ($st -join ',')) }

# --- second window check, then re-check main state and keep the original bytes ---
Test-Windows
Test-MainState
Test-ReviewedFiles
$settingsFull = Get-Full $repo $settingsRel
$kiwoomFull = Get-Full $repo $kiwoomRel
$claudeFull = Get-Full $repo $claudeRel
$kiwoomSha = Get-Sha $kiwoomFull
$claudeSha = Get-Sha $claudeFull
$devpipeFull = Get-Full $repo $devpipeRel
$devpipeSha = Get-Sha $devpipeFull
$origSettings = [IO.File]::ReadAllBytes($settingsFull)
$origKiwoom = [IO.File]::ReadAllBytes($kiwoomFull)
$origClaude = [IO.File]::ReadAllBytes($claudeFull)
$origDevpipe = [IO.File]::ReadAllBytes($devpipeFull)
if ((Get-BytesSha $origSettings) -ne $baseSettingsSha) { Stop-Merge 'kept settings bytes differ from the checked base' }
if ((Get-BytesSha $origKiwoom) -ne $kiwoomSha) { Stop-Merge 'kept kiwoom test bytes differ from the checked file' }
if ((Get-BytesSha $origClaude) -ne $claudeSha) { Stop-Merge 'kept CLAUDE.md bytes differ from the checked file' }
if ((Get-BytesSha $origDevpipe) -ne $devpipeSha) { Stop-Merge 'kept dev pipeline test bytes differ from the checked file' }
Write-Output 'CHECKS_OK'

# --- apply: copy, verify, test on main, one path-limited commit; restore main on any failure before the commit ---
$created = New-Object System.Collections.ArrayList
$touched = $false
$done = $false
function Restore-Main {
    & git -C $repo reset -q -- $commitPaths 2>&1 | Out-Null
    if ($script:touched) {
        try { [IO.File]::WriteAllBytes($settingsFull, $origSettings) } catch { }
        try { [IO.File]::WriteAllBytes($kiwoomFull, $origKiwoom) } catch { }
        try { [IO.File]::WriteAllBytes($claudeFull, $origClaude) } catch { }
        try { [IO.File]::WriteAllBytes($devpipeFull, $origDevpipe) } catch { }
    }
    foreach ($c in @($created)) { Remove-Item -LiteralPath (Get-Full $repo $c) -Force -ErrorAction SilentlyContinue }
    $left = @(Git-Read $repo (@('status', '--porcelain', '--untracked-files=all', '--') + $commitPaths))
    if ($left.Count -ne 0) { Write-Output ('ROLLBACK_INCOMPLETE ' + ($left -join ' | ')) }
}
function Undo-Copy([string]$why) { $script:done = $true; Restore-Main; Stop-Merge ($why + ' (rolled back)') }
try {
    foreach ($p in $copyPaths) {
        $dest = Get-Full $repo $p
        try {
            New-Item -ItemType Directory -Force (Split-Path -Parent $dest) | Out-Null
            if ($existingPaths -contains $p) { $script:touched = $true }
            Copy-Item -LiteralPath (Get-Full $wt $p) -Destination $dest -Force -ErrorAction Stop
            if ($existingPaths -notcontains $p) { [void]$created.Add($p) }
        } catch {
            Undo-Copy ('copy failed: ' + $p)
        }
    }
    try {
        $script:touched = $true
        [IO.File]::WriteAllBytes($settingsFull, [IO.File]::ReadAllBytes((Get-Full $wt $proposedRel)))
    } catch {
        Undo-Copy 'settings copy failed'
    }
    foreach ($p in $copyPaths) {
        if ((Get-Sha (Get-Full $repo $p)) -ne $judgeSha[$p]) { Undo-Copy ('main copy hash mismatch: ' + $p) }
    }
    if ((Get-Sha $settingsFull) -ne $judgeSha[$proposedRel]) { Undo-Copy 'main settings is not the proposed file' }
    # Tests on the main copy before the commit (premerge-tests-pin-settings): every test that reads the live settings.
    Push-Location $repo
    & $py.Source -B -m unittest discover -s manage-us-stock-strategy/tests -p 'test_room_pc_link_settings.py' 2>&1 | Select-Object -Last 3
    $c1 = $LASTEXITCODE
    & $py.Source -B -m unittest discover -s manage-us-stock-strategy/tests -p 'test_kiwoom_order_block_hook.py' 2>&1 | Select-Object -Last 3
    $c2 = $LASTEXITCODE
    & $py.Source -B -m unittest discover -s manage-us-stock-strategy/tests -p 'test_dev_pipeline.py' -k 'test_settings_json_p9' 2>&1 | Select-Object -Last 3
    $c3 = $LASTEXITCODE
    Pop-Location
    if ($c1 -ne 0) { Undo-Copy 'test_room_pc_link_settings failed on main' }
    if ($c2 -ne 0) { Undo-Copy 'test_kiwoom_order_block_hook failed on main' }
    if ($c3 -ne 0) { Undo-Copy 'test_dev_pipeline test_settings_json_p9 failed on main' }
    & git -C $repo add -- $commitPaths
    if ($LASTEXITCODE -ne 0) { Undo-Copy 'git add failed' }
    $stagedNow = @(Git-Read $repo @('diff', '--cached', '--name-only') | Sort-Object)
    if (($stagedNow -join '|') -ne (($commitPaths | Sort-Object) -join '|')) { Undo-Copy ('staged set: ' + ($stagedNow -join ',')) }
    & git -C $repo commit -q -m 'feat(settings): room-pc-link-1130 narrow allow list, two deny lines and room inbox item' `
        -m 'Adds permissions.allow (6 exact entries) and deny Read(**/.env*) and mcp__*__kiwoom_commands to .claude/settings.json (ask, existing deny, hooks, worktree and effortLevel unchanged), one Session hygiene item in CLAUDE.md, the _room-inbox/_room-outbox READMEs, test_room_pc_link_settings.py one pass state in test_kiwoom_order_block_hook.py and the room state in test_dev_pipeline.py test_settings_json_p9 (owner card 2026-11-30 14:20 KST). Start: owner 2026-11-30 13:51 KST (docs/claude/room-pc-link-1130-builder-prompt.md status). Judge: docs/claude/room-pc-link-1130-judge-report.md VERDICT: PASS.' `
        -m 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>' -- $commitPaths
    if ($LASTEXITCODE -ne 0) { Undo-Copy 'git commit failed' }
    $done = $true
} finally {
    if (-not $done) { Restore-Main; Write-Output 'ROOM_STOP interrupted (rolled back)' }
}

# --- after: branch unchanged, settings = proposed, paths clean (no automatic revert after the commit) ---
$sha = ((Git-Read $repo @('rev-parse', 'HEAD')) -join '')
$revertLine = "git -C '" + $repo + "' revert --no-edit " + $sha
function After-Fail([string]$why) { Write-Output ('ROOM_AFTER_FAIL ' + $why); Write-Output ('Revert line: ' + $revertLine); exit 3 }
if (((Git-Read $repo @('rev-parse', '--abbrev-ref', 'HEAD')) -join '') -ne $mainBranchName) { After-Fail 'main checkout branch changed' }
if ((Get-Sha $settingsFull) -ne (Get-Sha (Get-Full $wt $proposedRel))) { After-Fail 'main settings is not the proposed file' }
$left = @(Git-Read $repo (@('status', '--porcelain', '--') + $commitPaths))
if ($left.Count -ne 0) { After-Fail ('paths not clean after commit: ' + ($left -join ' | ')) }

Write-Output ('COMMITTED ' + $sha)
& git --no-optional-locks -C $repo show --stat --oneline HEAD
Write-Output ('Revert line: ' + $revertLine)
Write-Output 'ROOM_DONE'
