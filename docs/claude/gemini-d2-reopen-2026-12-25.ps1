# gemini-d2-reopen-1225: reopen the Gemini account in the SAME trial window after the Google Drive auto-update latch.
# Run by the owner in an administrator window, only on the day of the switch-on card (2026-12-25 KST).
# Design and limits of this one exception: docs/claude/gemini-d2-reopen-2026-12-25.md
# It checks everything first and changes nothing when any check differs. What it changes, in this order:
#   1. copies of expect.json and limits.json to workspace\outputs\gemini-d2 (no overwrite)
#   2. finished job folders in\d2-* are moved to in\_done (nothing is deleted)
#   3. expect.json: the one name "GoogleDriveFS" is added to the run list (every other byte stays)
#   4. limits.json: approved_kst and approved_ref only (expires, kinds, daily_max and agy_sha256 stay)
param([Parameter(Mandatory = $true)][string]$Ref)
$ErrorActionPreference = 'Stop'
$CardDay = '2026-12-25'
$Account = 'Donghan2'
$BinRoot = 'C:\gemini-d2-bin'
$StateRoot = 'C:\gemini-d2-state'
$ShareIn = 'C:\gemini-share\in'
$ShareOut = 'C:\gemini-share\out'
$NewName = 'GoogleDriveFS'
$DrivePattern = '^"(C:\\Program Files\\Google\\Drive File Stream\\[0-9]{1,5}(?:\.[0-9]{1,5}){1,3}\\GoogleDriveFS\.exe)" --startup_mode$'
$ExpectOldSha = '237a242dd50397996e9c732b1ad4f803b8021064cdea2924a94b50c225ecc377'
$ExpectNewSha = '9a73e51f6a8de48a619ca88a9c30a3a0f0295bbf76ab7921969e5007eb57358b'
$LimitsOldSha = 'a057e94a83aad52472ebd4d5881f0f077b0781bfb27b3102221dbc57615cf11b'
$OldApproved = '2026-12-22 00:22:02 KST'
$OldRef = 'cmsg_0137MRzn9nuDvvQmVxm6WeX9DL5b4sBiQB3gaaCUBGB7S3'
$AgySha = '8e631bf61272f62311feae6e02bb4981e086b1186a460d05c9e11959090a5fe3'
$DoneJobs = @('d2-20261216-02', 'd2-20261216-03', 'd2-20261216-04', 'd2-20261216-05', 'd2-20261216-06', 'd2-20261216-07',
    'd2-20261221-01', 'd2-20261221-04', 'd2-20261221-05', 'd2-20261223-01')
$Utf8 = New-Object System.Text.UTF8Encoding($false)
$Inv = [Globalization.CultureInfo]::InvariantCulture
$guid = '\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}'
$noise = @(('^(ActionCenter|SoftLanding)(Deferral|RefreshForExpiration)Task-' + $guid + '$'),
    ('^(ActionCenter|SoftLanding)TriggerTask-[0-9]{1,30}-render-' + $guid + '$'))
$out = New-Object System.Collections.Generic.List[string]
$Changed = 'nothing in this run'
function Say([string]$Text) { $out.Add($Text); Write-Host $Text }
function Stop-Here([string]$Code) { throw $Code }
function Get-Sha([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Get-TextSha([string]$Text) {
    $h = [Security.Cryptography.SHA256]::Create()
    return (($h.ComputeHash($Utf8.GetBytes($Text)) | ForEach-Object { $_.ToString('x2') }) -join '')
}
function Get-NowKst { return [DateTime]::UtcNow.AddHours(9) }
function Read-Text([string]$Path) { return [IO.File]::ReadAllText($Path, $Utf8) }
function Test-Noise([string]$Name) { foreach ($p in $noise) { if ($Name -cmatch $p) { return $true } }; return $false }
function Get-Names([string]$Key) {
    if (-not (Test-Path -LiteralPath $Key)) { return @() }
    return @((Get-Item -LiteralPath $Key).Property | Where-Object { $null -ne $_ })
}
function Get-Differences($Expect) {
    # the same four lists and the same noise rule as gemini_d2_runner.py (default_observe, compare_expect)
    $startup = @()
    if (Test-Path -LiteralPath $StartupDir) { $startup = @(Get-ChildItem -LiteralPath $StartupDir -Force | ForEach-Object { [string]$_.Name }) }
    $tasks = @(Get-ScheduledTask -ErrorAction Stop | Where-Object { $_.Principal.UserId -like ('*' + $Account) } | ForEach-Object { [string]$_.TaskName })
    $seen = @{ tasks = $tasks; run = @(Get-Names ($CurrentVersion + '\Run')); runonce = @(Get-Names ($CurrentVersion + '\RunOnce')); startup = $startup }
    $okNames = @($Expect.transient_ok)
    foreach ($field in @('tasks', 'run', 'runonce', 'startup')) {
        $want = @($Expect.$field)
        $have = @($seen[$field])
        if ($field -eq 'tasks') {
            $want = @($want | Where-Object { ($okNames -cnotcontains $_) -and -not (Test-Noise $_) })
            $have = @($have | Where-Object { ($okNames -cnotcontains $_) -and -not (Test-Noise $_) })
        }
        foreach ($name in $have) { if ($want -cnotcontains $name) { 'NEW ' + $field + ' ' + $name } }
        foreach ($name in $want) { if ($have -cnotcontains $name) { 'GONE ' + $field + ' ' + $name } }
    }
}

function Test-RunnerState {
    # latches, runner lock and STOP files; called before any change and again right before limits.json is written
    $task = @(Get-ScheduledTask -TaskName 'InvestmentV2-GeminiD2Runner' -ErrorAction Stop)
    if ($task.Count -ne 1) { Stop-Here 'TASK_UNKNOWN' }
    if ([string]$task[0].State -ceq 'Running' -or (Test-Path -LiteralPath (Join-Path $StateRoot 'runner.lock'))) { Stop-Here 'RUNNER_BUSY run the same line again in 2 minutes' }
    $latches = (Read-Text (Join-Path $StateRoot 'latches.json')) | ConvertFrom-Json
    if ($latches.schema -cne 'gemini-d2-latch-1') { Stop-Here 'LATCH_FILE_BAD' }
    $active = @($latches.latches | Where-Object { [string]::CompareOrdinal([string]$_.latched_kst, $OldApproved) -ge 0 } | ForEach-Object { [string]$_.reason })
    if ($active.Count -ne 1 -or $active[0] -cne 'EXPECT_CHANGED') { Stop-Here ('OTHER_LATCH ' + ($active -join ',')) }
    foreach ($stop in @((Join-Path $Queue 'STOP'), (Join-Path $ShareIn 'STOP'))) { if (Test-Path -LiteralPath $stop) { Stop-Here 'STOP_FILE' } }
}
function Test-DriveIdle {
    # Google Drive must not run or be signed in inside the Gemini account (a signed-in account has an all-digit folder)
    foreach ($process in @(Get-CimInstance Win32_Process -Filter "Name='GoogleDriveFS.exe'")) {
        $owner = Invoke-CimMethod -InputObject $process -MethodName GetOwner
        if ($owner.ReturnValue -ne 0) { Stop-Here 'DRIVE_OWNER_UNKNOWN' }
        if ([string]$owner.User -ieq $Account) { Stop-Here 'DRIVE_RUNS_IN_GEMINI_ACCOUNT' }
    }
    if (Test-Path -LiteralPath $DriveData) {
        foreach ($dir in @(Get-ChildItem -LiteralPath $DriveData -Directory -Force)) { if ($dir.Name -cmatch '^[0-9]+$') { Stop-Here 'DRIVE_SIGNED_IN_GEMINI_ACCOUNT' } }
    }
}

$me = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host 'NEED_ADMIN - open PowerShell with "Run as administrator" and run the same line again. Nothing was changed.'
    exit 2
}
try {
    Say ('GEMINI_D2_REOPEN ' + (Get-NowKst).ToString('yyyy-MM-dd HH:mm:ss', $Inv) + ' KST')
    # ---- checks only (nothing is written in this part)
    if ($Ref -cnotmatch '^cmsg_[0-9A-Za-z]{30,80}$' -or $Ref -ceq $OldRef) { Stop-Here 'REF_BAD' }
    if ((Get-NowKst).ToString('yyyy-MM-dd', $Inv) -cne $CardDay) { Stop-Here 'CARD_DAY_OVER' }
    $Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
    $Queue = Join-Path $PSScriptRoot '_gemini-d2-queue'
    $Keep = Join-Path $Repo 'workspace\outputs\gemini-d2'
    foreach ($dir in @($Queue, $Keep, $ShareIn, $ShareOut)) { if (-not (Test-Path -LiteralPath $dir -PathType Container)) { Stop-Here ('DIR_MISSING ' + $dir) } }
    $ExpectPath = Join-Path $BinRoot 'expect.json'
    $LimitsPath = Join-Path $BinRoot 'limits.json'
    $expectSha = Get-Sha $ExpectPath
    if (@($ExpectOldSha, $ExpectNewSha) -cnotcontains $expectSha) { Stop-Here 'EXPECT_FILE_DIFFERS' }
    if ((Get-Sha $LimitsPath) -cne $LimitsOldSha) { Stop-Here 'LIMITS_FILE_DIFFERS' }
    if ((Get-Sha (Join-Path $BinRoot 'agy.exe')) -cne $AgySha) { Stop-Here 'AGY_DIFFERS' }
    $install = (Read-Text (Join-Path $BinRoot 'install.json')) | ConvertFrom-Json
    $files = @($install.files.PSObject.Properties)
    if ($files.Count -ne 8) { Stop-Here 'BIN_COUNT' }
    foreach ($item in $files) { if ((Get-Sha (Join-Path $BinRoot ($item.Name -replace '/', '\'))) -cne [string]$item.Value) { Stop-Here ('BIN_DIFFERS ' + $item.Name) } }
    Say 'CHECK files OK'

    $sid = (Get-LocalUser -Name $Account).SID.Value
    if ([string]$install.account_sid -cne $sid) { Stop-Here 'ACCOUNT_DIFFERS' }
    $hive = 'Registry::HKEY_USERS\' + $sid
    if (-not (Test-Path -LiteralPath $hive)) { Stop-Here 'NOT_SIGNED_IN' }
    $CurrentVersion = $hive + '\Software\Microsoft\Windows\CurrentVersion'
    $profilePath = [string](Get-CimInstance Win32_UserProfile -Filter ("SID='" + $sid + "'")).LocalPath
    if (-not (Test-Path -LiteralPath (Join-Path $profilePath 'AppData\Local') -PathType Container)) { Stop-Here 'PROFILE_MISSING' }
    $StartupDir = Join-Path $profilePath 'AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup'
    $DriveData = Join-Path $profilePath 'AppData\Local\Google\DriveFS'
    $oldText = Read-Text $ExpectPath
    $anchor = '"Adobe Acrobat Synchronizer",' + "`r`n" + (' ' * 16)
    $newText = $oldText
    if ($expectSha -ceq $ExpectOldSha) { $newText = $oldText.Replace($anchor, $anchor + '"' + $NewName + '",' + "`r`n" + (' ' * 16)) }
    if ((Get-TextSha $newText) -cne $ExpectNewSha) { Stop-Here 'EXPECT_EDIT_DIFFERS' }
    $left = @(Get-Differences ($newText | ConvertFrom-Json))
    if ($left.Count -ne 0) { foreach ($line in $left) { Say ('  ' + $line) }; Stop-Here 'LIST_DIFFERS' }
    $value = [string](Get-Item -LiteralPath ($CurrentVersion + '\Run')).GetValue($NewName)
    $found = [regex]::Match($value, $DrivePattern)
    if (-not $found.Success) { Stop-Here 'DRIVE_VALUE_DIFFERS' }
    $sign = Get-AuthenticodeSignature -LiteralPath $found.Groups[1].Value
    if ([string]$sign.Status -cne 'Valid' -or [string]$sign.SignerCertificate.Subject -cnotmatch '^CN=Google LLC, O=Google LLC,') { Stop-Here 'DRIVE_SIGN_BAD' }
    Say 'CHECK list OK (only GoogleDriveFS is new, Google LLC signature valid)'

    Test-DriveIdle
    Say 'CHECK drive OK (not running and not signed in inside the Gemini account)'
    Test-RunnerState
    $sent = @([IO.File]::ReadAllLines((Join-Path $Keep 'sent.jsonl'), $Utf8) | Where-Object { $_.Trim() } | ForEach-Object { ($_ | ConvertFrom-Json).id })
    foreach ($file in @(Get-ChildItem -LiteralPath $Queue -Filter '*.json' -File)) { if ($sent -cnotcontains $file.BaseName) { Stop-Here ('QUEUE_WAITING ' + $file.BaseName) } }
    foreach ($dir in @(Get-ChildItem -LiteralPath $ShareOut -Directory | Where-Object { -not $_.Name.StartsWith('_') })) { if (-not (Test-Path -LiteralPath (Join-Path $dir.FullName 'DONE'))) { Stop-Here ('JOB_NOT_DONE ' + $dir.Name) } }
    $DoneRoot = Join-Path $ShareIn '_done'
    $toMove = @()
    foreach ($dir in @(Get-ChildItem -LiteralPath $ShareIn -Directory | Where-Object { $_.Name -cne '_done' })) {
        if ($DoneJobs -cnotcontains $dir.Name) { Stop-Here ('IN_UNKNOWN ' + $dir.Name) }
        if (-not (Test-Path -LiteralPath (Join-Path $Keep ('jobs\' + $dir.Name + '\meta.json')))) { Stop-Here ('RESULT_MISSING ' + $dir.Name) }
        if (Test-Path -LiteralPath (Join-Path $DoneRoot $dir.Name)) { Stop-Here ('DONE_EXISTS ' + $dir.Name) }
        $toMove += $dir.Name
    }
    $limitsText = Read-Text $LimitsPath
    if ($limitsText.IndexOf($OldApproved) -lt 0 -or $limitsText.IndexOf($OldRef) -lt 0) { Stop-Here 'LIMITS_TEXT' }
    Say ('CHECK state OK (finished jobs to set aside: ' + $toMove.Count + ')')

    # ---- changes
    $Changed = 'copies only (maybe partly)'
    foreach ($pair in @(@($ExpectPath, 'expect-before-reopen-2026-12-25.json', $ExpectOldSha), @($LimitsPath, 'limits-before-reopen-2026-12-25.json', $LimitsOldSha))) {
        $copy = Join-Path $Keep $pair[1]
        if (-not (Test-Path -LiteralPath $copy) -and (Get-Sha $pair[0]) -ceq $pair[2]) { Copy-Item -LiteralPath $pair[0] -Destination $copy }
        if (-not (Test-Path -LiteralPath $copy) -or (Get-Sha $copy) -cne $pair[2]) { Stop-Here ('COPY_DIFFERS ' + $pair[1]) }
    }
    $Changed = 'copies only'
    if ($toMove.Count -gt 0) {
        $Changed = 'copies, moving jobs (maybe partly, still latched)'
        if (-not (Test-Path -LiteralPath $DoneRoot)) { New-Item -ItemType Directory -Path $DoneRoot | Out-Null }
        foreach ($name in $toMove) { Move-Item -LiteralPath (Join-Path $ShareIn $name) -Destination (Join-Path $DoneRoot $name) }
    }
    $Changed = 'copies, jobs set aside (still latched)'
    Say ('MOVED ' + $toMove.Count)
    $Changed = 'copies, jobs set aside, expect.json write started (still latched)'
    if ($expectSha -ceq $ExpectOldSha) { [IO.File]::WriteAllText($ExpectPath, $newText, $Utf8) }
    $Changed = 'copies, jobs set aside and expect.json (still latched)'
    if ((Get-Sha $ExpectPath) -cne $ExpectNewSha) { Stop-Here 'EXPECT_WRITE' }
    if (@(Get-Differences ((Read-Text $ExpectPath) | ConvertFrom-Json)).Count -ne 0) { Stop-Here 'LIST_DIFFERS_AFTER' }
    Say 'EXPECT written'
    # the approval time is taken BEFORE the last checks: a latch set after it stays active. No Say until limits.json is written.
    $approved = (Get-NowKst).ToString('yyyy-MM-dd HH:mm:ss', $Inv) + ' KST'
    if ($approved.Substring(0, 10) -cne $CardDay) { Stop-Here 'CARD_DAY_OVER' }
    Test-DriveIdle
    Test-RunnerState
    if ((Get-Sha $LimitsPath) -cne $LimitsOldSha) { Stop-Here 'LIMITS_FILE_DIFFERS' }
    if ([Math]::Abs(((Get-NowKst) - [DateTime]::ParseExact($approved.Substring(0, 19), 'yyyy-MM-dd HH:mm:ss', $Inv)).TotalSeconds) -gt 60) { Stop-Here 'TOO_SLOW run the same line again' }
    $newLimits = $limitsText.Replace($OldApproved, $approved).Replace($OldRef, $Ref)
    $Changed = 'copies, jobs set aside, expect.json, limits.json write started (tell the thread before anything else)'
    $back = ''
    try { [IO.File]::WriteAllText($LimitsPath, $newLimits, $Utf8); $back = Read-Text $LimitsPath } catch { $back = '' }
    if ($back -cne $newLimits -or $back.Replace($approved, $OldApproved).Replace($Ref, $OldRef) -cne $limitsText) {
        # put the old text back: the old approval time makes the latch active again
        [IO.File]::WriteAllText($LimitsPath, $limitsText, $Utf8)
        if ((Get-Sha $LimitsPath) -ceq $LimitsOldSha) { $Changed = 'copies, jobs set aside and expect.json (limits.json put back, still latched)' }
        Stop-Here 'LIMITS_WRITE'
    }
    $Changed = 'all'
    Say ('LIMITS ' + $back)
    Say 'REOPEN_DONE'
} catch {
    Say ('REOPEN_STOPPED ' + $_.Exception.Message)
    Say ('CHANGED ' + $Changed)
}
try { ($out -join "`r`n") | Set-Clipboard; Write-Host 'COPIED - paste it into the project thread.' } catch { Write-Host 'COPY_FAILED - select the lines above and copy them.' }
