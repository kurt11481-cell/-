# gemini-d2-reopen-0102: switch the idea window of 2027-01-01 on again after the OneDrive update latch (EXPECT_CHANGED).
# Run by the owner in an administrator window, only on the day the switch-on card was pressed.
# Rules of this one exception: docs/claude/gemini-d2-reopen-2027-01-02.md
# It checks everything first and changes nothing when any check differs. What it changes, in this order:
#   1. a copy of limits.json and a text record of the RunOnce entries in workspace\outputs\gemini-d2
#   2. the finished job folders in\d2-20270101-01, -02, -03 are moved to in\_done (nothing is deleted)
#   3. the two RunOnce entries the OneDrive update left in the Gemini account are removed (only with the exact known text)
#   4. limits.json (last): approved_kst and approved_ref only (end, kinds, daily_max and agy_sha256 stay)
# It never sends anything, never starts a program of the Gemini account and never reads realname.json.
param([Parameter(Mandatory = $true)][string]$Ref, [Parameter(Mandatory = $true)][string]$Day)
$ErrorActionPreference = 'Stop'
$CardDays = @('2027-01-02', '2027-01-03', '2027-01-04')
$Account = 'Donghan2'
$BinRoot = 'C:\gemini-d2-bin'
$StateRoot = 'C:\gemini-d2-state'
$ShareIn = 'C:\gemini-share\in'
$ShareOut = 'C:\gemini-share\out'
$ExpectSha = '9a73e51f6a8de48a619ca88a9c30a3a0f0295bbf76ab7921969e5007eb57358b'
$LimitsOldSha = 'a6fd07dcddf0ab903ae0eab8fb705a2c0c54285d60a93edd0e755e774730ed83'
$OldApproved = '2027-01-01 01:43:31 KST'
$OldRef = 'cmsg_0137MRzn9nuDvvQmVxm6WeX9Tg5GyMiyo4i9GdFxSJqvvG'
# cards that do not switch this window on again: the earlier cards of this thread and the card that only added one question
$OldRefs = @($OldRef, 'cmsg_0137MRzn9nuDvvQmVxm6WeX98sPu5MuoryARxieTocaxFE', 'cmsg_0137MRzn9nuDvvQmVxm6WeX96Jy5AanKws2AcAkFtzqsQz',
    'cmsg_0137MRzn9nuDvvQmVxm6WeX9V44jdAS8LLi4TWrB3B3yF7', 'cmsg_0137MRzn9nuDvvQmVxm6WeX91wyz44EnEYAT64hzWscWq4')
# the two entries read in the owner's look output of 2027-01-02 09:16:15 KST: each deletes one cached OneDrive installer
$OneDriveOnce = @(
    @('Delete Cached Update Binary', 'C:\WINDOWS\system32\cmd.exe /q /c del /q "C:\Users\Donghan2\AppData\Local\Microsoft\OneDrive\Update\OneDriveSetup.exe"'),
    @('Delete Cached Standalone Update Binary', 'C:\WINDOWS\system32\cmd.exe /q /c del /q "C:\Users\Donghan2\AppData\Local\Microsoft\OneDrive\StandaloneUpdater\OneDriveSetup.exe"'))
$OneDrivePattern = '^"(C:\\(?:Users\\Donghan2\\AppData\\Local\\Microsoft\\OneDrive|Program Files(?: \(x86\))?\\Microsoft OneDrive)\\OneDrive\.exe)" /background$'
$DriveName = 'GoogleDriveFS'
$DrivePattern = '^"(C:\\Program Files\\Google\\Drive File Stream\\[0-9]{1,5}(?:\.[0-9]{1,5}){1,3}\\GoogleDriveFS\.exe)" --startup_mode$'
$AgySha = '8e631bf61272f62311feae6e02bb4981e086b1186a460d05c9e11959090a5fe3'
$DocShas = @(@('gemini-d2-prereg-ideas-2026-12-31.md', 'dfca900da4e244b023ec4d4f5a46816f6cd042487669b627bf1da7f1e59262bf'), @('gemini-d2-reopen-2027-01-02.md', '6fa0b687f14c7b52f923188e3916279866fd005676490b53d31643728be17fe2'))
$CodeShas = @(
    @('scripts\gemini_d2_feeder.py', 'fd103384e80eb4c937d90a5734d5706d34b092f18654247ff49f830f059aa8b6'),
    @('scripts\gemini_d2_common.py', 'dde241c56eb648ec4eac735d942a68033a4877d7e1f9a7a63b15736c0fd10e7f'),
    @('scripts\gemini_worker.py', 'b2aa10793fd6b775851131fe8a5e56a26762490e699e9d6fd168ec33a1227ce9'),
    @('scripts\llm_pilot_common.py', '784616fad53dc03cd12c7caae4cbc6df5759dbad4bb8799add9d73cb4115d164'),
    @('assets\gemini-d2-kinds.json', '28e51e624b9f9f41cb5928b89224d3c561ed60cbbbeca36b7135ad61b46142de'))
$DoneJobs = @('d2-20270101-01', 'd2-20270101-02', 'd2-20270101-03')
$Holds = @('HOLD-doc_drift', 'HOLD-pub_summary', 'HOLD-table_extract', 'HOLD-transcript_clean', 'HOLD-cross_check', 'HOLD-diff_review', 'HOLD-ledger_draft')
$CopyName = 'limits-before-reopen-2027-01-02.json'
$RecordName = 'runonce-before-reopen-2027-01-02.txt'
$ReportName = 'reopen-last-0102.txt'
$Utf8 = New-Object System.Text.UTF8Encoding($false)
$Inv = [Globalization.CultureInfo]::InvariantCulture
$guid = '\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}'
$noise = @(('^(ActionCenter|SoftLanding)(Deferral|RefreshForExpiration)Task-' + $guid + '$'),
    ('^(ActionCenter|SoftLanding)TriggerTask-[0-9]{1,30}-render-' + $guid + '$'))
$out = New-Object System.Collections.Generic.List[string]
$Changed = 'nothing in this run'
$Keep = ''
function Say([string]$Text) { $out.Add($Text); Write-Host $Text }
function Stop-Here([string]$Code) { throw $Code }
function Get-Sha([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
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
function Get-Leftover {
    # names of the known OneDrive entries still there; any other RunOnce entry, or another text under these names, stops here
    $key = $CurrentVersion + '\RunOnce'
    foreach ($name in @(Get-Names $key)) {
        $known = @($OneDriveOnce | Where-Object { $_[0] -ceq $name })
        if ($known.Count -ne 1) { Stop-Here ('RUNONCE_UNKNOWN ' + $name) }
        if ([string](Get-Item -LiteralPath $key).GetValue($name) -cne $known[0][1]) { Stop-Here ('RUNONCE_TEXT_DIFFERS ' + $name) }
        $name
    }
}
function Test-RunnerState {
    # latches, runner lock, STOP files and waiting packets; called before any change and again right before limits.json is written
    $task = @(Get-ScheduledTask -TaskName 'InvestmentV2-GeminiD2Runner' -ErrorAction Stop)
    if ($task.Count -ne 1) { Stop-Here 'TASK_UNKNOWN' }
    if ([string]$task[0].State -ceq 'Running' -or (Test-Path -LiteralPath (Join-Path $StateRoot 'runner.lock'))) { Stop-Here 'RUNNER_BUSY run the same line again in 2 minutes' }
    $latches = (Read-Text (Join-Path $StateRoot 'latches.json')) | ConvertFrom-Json
    if ($latches.schema -cne 'gemini-d2-latch-1') { Stop-Here 'LATCH_FILE_BAD' }
    # writing limits.json releases every older latch, so the known EXPECT_CHANGED must be the only one to release
    $active = @($latches.latches | Where-Object { $null -ne $_ -and [string]::CompareOrdinal([string]$_.latched_kst, $OldApproved) -ge 0 } | ForEach-Object { [string]$_.reason })
    if ($active.Count -ne 1 -or $active[0] -cne 'EXPECT_CHANGED') { Stop-Here ('OTHER_LATCH ' + ($active -join ',')) }
    foreach ($stop in @((Join-Path $Queue 'STOP'), (Join-Path $ShareIn 'STOP'))) { if (Test-Path -LiteralPath $stop) { Stop-Here 'STOP_FILE' } }
    $sent = @([IO.File]::ReadAllLines((Join-Path $Keep 'sent.jsonl'), $Utf8) | Where-Object { $_.Trim() } | ForEach-Object { ($_ | ConvertFrom-Json).id })
    foreach ($file in @(Get-ChildItem -LiteralPath $Queue -Filter '*.json' -File)) { if ($sent -cnotcontains $file.BaseName) { Stop-Here ('QUEUE_WAITING ' + $file.BaseName) } }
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
    if ($Ref -cnotmatch '^cmsg_[0-9A-Za-z]{30,80}$' -or $OldRefs -ccontains $Ref) { Stop-Here 'REF_BAD' }
    if ($CardDays -cnotcontains $Day -or (Get-NowKst).ToString('yyyy-MM-dd', $Inv) -cne $Day) { Stop-Here 'CARD_DAY_OVER' }
    $Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
    $Queue = Join-Path $PSScriptRoot '_gemini-d2-queue'
    $KeepDir = Join-Path $Repo 'workspace\outputs\gemini-d2'
    foreach ($dir in @($Queue, $KeepDir, $ShareIn, $ShareOut)) { if (-not (Test-Path -LiteralPath $dir -PathType Container)) { Stop-Here ('DIR_MISSING ' + $dir) } }
    $Keep = $KeepDir
    $LimitsPath = Join-Path $BinRoot 'limits.json'
    if ((Get-Sha (Join-Path $BinRoot 'expect.json')) -cne $ExpectSha) { Stop-Here 'EXPECT_FILE_DIFFERS' }
    if ((Get-Sha $LimitsPath) -cne $LimitsOldSha) { Stop-Here 'LIMITS_FILE_DIFFERS (already switched on, or changed by someone)' }
    if ((Get-Sha (Join-Path $BinRoot 'agy.exe')) -cne $AgySha) { Stop-Here 'AGY_DIFFERS' }
    $install = (Read-Text (Join-Path $BinRoot 'install.json')) | ConvertFrom-Json
    $files = @($install.files.PSObject.Properties)
    if ($files.Count -ne 8) { Stop-Here 'BIN_COUNT' }
    foreach ($item in $files) { if ((Get-Sha (Join-Path $BinRoot ($item.Name -replace '/', '\'))) -cne [string]$item.Value) { Stop-Here ('BIN_DIFFERS ' + $item.Name) } }
    foreach ($pair in $DocShas) {
        $path = Join-Path $PSScriptRoot $pair[0]
        if (-not (Test-Path -LiteralPath $path -PathType Leaf) -or (Get-Sha $path) -cne $pair[1]) { Stop-Here ('DOC_DIFFERS ' + $pair[0]) }
    }
    $CodeRoot = Join-Path $Repo 'manage-us-stock-strategy'
    foreach ($pair in $CodeShas) { if ((Get-Sha (Join-Path $CodeRoot $pair[0])) -cne $pair[1]) { Stop-Here ('CODE_DIFFERS ' + $pair[0]) } }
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
    $expectList = (Read-Text (Join-Path $BinRoot 'expect.json')) | ConvertFrom-Json
    $allowed = @($OneDriveOnce | ForEach-Object { 'NEW runonce ' + $_[0] })
    $left = @(Get-Differences $expectList | Where-Object { $allowed -cnotcontains $_ })
    if ($left.Count -ne 0) { foreach ($line in $left) { Say ('  ' + $line) }; Stop-Here 'LIST_DIFFERS' }
    $toClear = @(Get-Leftover)
    # the OneDrive that starts in this account must be the signed Microsoft program
    $value = [string](Get-Item -LiteralPath ($CurrentVersion + '\Run')).GetValue('OneDrive')
    $found = [regex]::Match($value, $OneDrivePattern)
    if (-not $found.Success) { Say ('  OneDrive runs ' + $value); Stop-Here 'ONEDRIVE_VALUE_DIFFERS' }
    $sign = Get-AuthenticodeSignature -LiteralPath $found.Groups[1].Value
    if ([string]$sign.Status -cne 'Valid' -or [string]$sign.SignerCertificate.Subject -cnotmatch '^CN=Microsoft Corporation, O=Microsoft Corporation,') { Stop-Here 'ONEDRIVE_SIGN_BAD' }
    # the one run entry added on 2026-12-25 must still be the signed Google program (asked by the judge document)
    $value = [string](Get-Item -LiteralPath ($CurrentVersion + '\Run')).GetValue($DriveName)
    $found = [regex]::Match($value, $DrivePattern)
    if (-not $found.Success) { Stop-Here 'DRIVE_VALUE_DIFFERS' }
    $sign = Get-AuthenticodeSignature -LiteralPath $found.Groups[1].Value
    if ([string]$sign.Status -cne 'Valid' -or [string]$sign.SignerCertificate.Subject -cnotmatch '^CN=Google LLC, O=Google LLC,') { Stop-Here 'DRIVE_SIGN_BAD' }
    Test-DriveIdle
    Say ('CHECK account OK (OneDrive entries to remove: ' + $toClear.Count + ')')

    Test-RunnerState
    foreach ($name in $Holds) { if (-not (Test-Path -LiteralPath (Join-Path $Queue $name) -PathType Leaf)) { Stop-Here ('HOLD_MISSING ' + $name) } }
    if (Test-Path -LiteralPath (Join-Path $Queue 'HOLD-counter')) { Stop-Here 'HOLD_COUNTER' }
    $reviewed = @([IO.File]::ReadAllLines((Join-Path $PSScriptRoot 'gemini-d2-review-log.jsonl'), $Utf8) | Where-Object { $_.Trim() } | ForEach-Object { ($_ | ConvertFrom-Json).id })
    foreach ($dir in @(Get-ChildItem -LiteralPath (Join-Path $Keep 'jobs') -Directory)) {
        $metaPath = Join-Path $dir.FullName 'meta.json'
        if (-not (Test-Path -LiteralPath $metaPath)) { Stop-Here ('RESULT_MISSING ' + $dir.Name) }
        if ([string]((Read-Text $metaPath) | ConvertFrom-Json).status -ceq 'SUCCESS' -and $reviewed -cnotcontains $dir.Name) { Stop-Here ('REVIEW_MISSING ' + $dir.Name) }
    }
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
    $Changed = 'copies only (maybe partly), still latched'
    $copy = Join-Path $Keep $CopyName
    if (-not (Test-Path -LiteralPath $copy) -or (Get-Sha $copy) -cne $LimitsOldSha) { Copy-Item -LiteralPath $LimitsPath -Destination $copy -Force }
    if ((Get-Sha $copy) -cne $LimitsOldSha) { Stop-Here 'COPY_DIFFERS' }
    if ($toClear.Count -gt 0) {
        $record = ((Get-NowKst).ToString('yyyy-MM-dd HH:mm:ss', $Inv) + ' KST, RunOnce entries of the Gemini account before removal') + "`r`n"
        foreach ($entry in $OneDriveOnce) { if ($toClear -ccontains $entry[0]) { $record += ($entry[0] + ' = ' + $entry[1] + "`r`n") } }
        $recordPath = Join-Path $Keep $RecordName
        [IO.File]::AppendAllText($recordPath, $record, $Utf8)
        if (-not (Read-Text $recordPath).EndsWith($record)) { Stop-Here 'RECORD_WRITE' }
    }
    if ($toMove.Count -gt 0) {
        $Changed = 'copies, moving jobs (maybe partly), still latched'
        if (-not (Test-Path -LiteralPath $DoneRoot)) { New-Item -ItemType Directory -Path $DoneRoot | Out-Null }
        foreach ($name in $toMove) { Move-Item -LiteralPath (Join-Path $ShareIn $name) -Destination (Join-Path $DoneRoot $name) }
    }
    Say ('MOVED ' + $toMove.Count)
    $Changed = 'copies, jobs set aside, OneDrive entries (maybe partly), still latched'
    # read once more: only what is there now with the exact known text is removed
    $clearNow = @(Get-Leftover)
    foreach ($name in $clearNow) { if ($toClear -cnotcontains $name) { Stop-Here 'RUNONCE_CAME_BACK' } }
    foreach ($name in $clearNow) { Remove-ItemProperty -LiteralPath ($CurrentVersion + '\RunOnce') -Name $name -ErrorAction Stop }
    if (@(Get-Differences $expectList).Count -ne 0) { Stop-Here 'LIST_DIFFERS_AFTER' }
    $Changed = 'copies, jobs set aside, OneDrive entries removed, still latched'
    Say ('REMOVED ' + $clearNow.Count)
    # the approval time is taken BEFORE the last checks: a latch set after it stays active. No Say until limits.json is written.
    $start = (Get-NowKst)
    $approved = $start.ToString('yyyy-MM-dd HH:mm:ss', $Inv) + ' KST'
    if ($approved.Substring(0, 10) -cne $Day) { Stop-Here 'CARD_DAY_OVER' }
    Test-DriveIdle
    if (@(Get-Differences $expectList).Count -ne 0) { Stop-Here 'LIST_DIFFERS_AFTER' }
    Test-RunnerState
    if ((Get-Sha $LimitsPath) -cne $LimitsOldSha) { Stop-Here 'LIMITS_FILE_DIFFERS' }
    if ([Math]::Abs(((Get-NowKst) - $start).TotalSeconds) -gt 60) { Stop-Here 'TOO_SLOW run the same line again' }
    $newLimits = $limitsText.Replace($OldApproved, $approved).Replace($OldRef, $Ref)
    $Changed = 'copies, jobs set aside, OneDrive entries removed, limits.json write started (tell Claude before anything else)'
    $back = ''
    try { [IO.File]::WriteAllText($LimitsPath, $newLimits, $Utf8); $back = Read-Text $LimitsPath } catch { $back = '' }
    if ($back -cne $newLimits -or $back.Replace($approved, $OldApproved).Replace($Ref, $OldRef) -cne $limitsText) {
        # put the old text back: the old approval time makes the latch active again
        [IO.File]::WriteAllText($LimitsPath, $limitsText, $Utf8)
        if ((Get-Sha $LimitsPath) -ceq $LimitsOldSha) { $Changed = 'copies, jobs set aside, OneDrive entries removed (limits.json put back, still latched)' }
        Stop-Here 'LIMITS_WRITE'
    }
    $Changed = 'all'
    Say ('LIMITS ' + $back)
    Say 'REOPEN_DONE'
} catch {
    Say ('REOPEN_STOPPED ' + $_.Exception.Message)
    Say ('CHANGED ' + $Changed)
}
# the lines above are also kept in a file, so nothing has to be pasted anywhere
try {
    if ($Keep -ceq '') { throw 'no folder' }
    [IO.File]::AppendAllText((Join-Path $Keep $ReportName), (($out -join "`r`n") + "`r`n"), $Utf8)
    Write-Host 'SAVED - nothing to paste. Just tell Claude that you ran it.'
} catch { Write-Host 'SAVE_FAILED - tell Claude the last two lines above.' }
