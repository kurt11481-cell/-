# gemini-d2box: one-time compute box self test as the Gemini account (S4U task, session 0).
# Run once in an elevated PowerShell window by the owner, after the merge:
#   .\manage-us-stock-strategy\scripts\register_gemini_d2_boxtest.ps1 -MergeCommit <merge commit> -PythonHome <folder>
# Steps: admin check -> safe roots -> byte copy of the merged module (git show via cmd, hash check) -> bin ACL and
# Python copy (ALL APPLICATION PACKAGES read only on bin\py) -> boxtest folder ACL -> labelled denied read targets
# (one file per label that this elevated window can read one byte of) -> one-time S4U task (no stored credential) ->
# wait at most 10 minutes -> task removed (finally) -> verdict lines and the account boundary lines only.
# It grants no logon right and changes no account. Any failed step stops and prints only what failed.
# A missing agy file stops before any task (AGY_NOT_FOUND); a missing or unreadable result prints NO_RESULT.
param(
    [Parameter(Mandatory = $true)][string]$MergeCommit,
    [Parameter(Mandatory = $true)][string]$PythonHome,
    [string]$AgyPath = 'C:\gemini-work\bin\agy.exe'
)

$ErrorActionPreference = 'Stop'
$TaskName = 'InvestmentV2-GeminiD2BoxTest'
$Account = 'Donghan2'
$BinRoot = 'C:\gemini-d2-bin'
$StateRoot = 'C:\gemini-d2-state'
$TestRoot = Join-Path $StateRoot 'boxtest'
$AppDir = Join-Path $BinRoot 'app\manage-us-stock-strategy\scripts'
$BinCopy = Join-Path $AppDir 'gemini_d2_box.py'
$PyDir = Join-Path $BinRoot 'py'
$PyExe = Join-Path $PyDir 'python.exe'
$RelPath = 'manage-us-stock-strategy/scripts/gemini_d2_box.py'
$ResultName = 'gemini-d2-boxtest-result.json'
$Repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$Failed = $false

function Assert-SafeRoot([string]$Path) {
    # An existing root must be a plain folder owned by Administrators or SYSTEM; a missing one is made here.
    if (Test-Path -LiteralPath $Path) {
        $item = Get-Item -LiteralPath $Path -Force
        if (-not $item.PSIsContainer) { throw ('not a folder: ' + $Path) }
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw ('junction or link: ' + $Path) }
        $owner = (Get-Acl -LiteralPath $Path).GetOwner([Security.Principal.SecurityIdentifier]).Value
        if ($owner -ne 'S-1-5-32-544' -and $owner -ne 'S-1-5-18') { throw ('unexpected owner: ' + $Path) }
    } else {
        New-Item -ItemType Directory -Path $Path | Out-Null
    }
}

function Test-ReadOne([string]$Path) {
    # True when this window really reads one byte of a plain file (a locked file or a folder is not passed on)
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { return $false }
    try {
        $stream = [IO.File]::OpenRead($Path)
        try { [void]$stream.ReadByte() } finally { $stream.Close() }
        return $true
    } catch {
        return $false
    }
}

function Find-ReadableFile([string]$Dir, [bool]$Recurse, [string]$Filter, [string]$Skip) {
    # The first file under Dir (Filter: a file name; Skip: a folder whose files are left out) this window can read
    if (-not $Dir -or -not (Test-Path -LiteralPath $Dir -PathType Container)) { return $null }
    $found = Get-ChildItem -LiteralPath $Dir -File -Force -Recurse:$Recurse -ErrorAction SilentlyContinue |
        Where-Object { (-not $Filter -or $_.Name -eq $Filter) -and
            (-not $Skip -or -not $_.FullName.StartsWith($Skip + '\', [StringComparison]::OrdinalIgnoreCase)) -and
            (Test-ReadOne $_.FullName) } |
        Select-Object -First 1
    if ($found) { return $found.FullName }
    return $null
}

function Add-Target($Targets, $Absent, [string]$Label, $Path) {
    if ($Path) { $Targets.Add($Label + '=' + $Path) } else { $Absent.Add($Label); Write-Output ('ABSENT ' + $Label) }
}

try {
    # 1. elevated window; a task left from an earlier run is removed first
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principalCheck = New-Object Security.Principal.WindowsPrincipal($identity)
    if (-not $principalCheck.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'not elevated' }
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }
    if (-not (Test-Path -LiteralPath $AgyPath -PathType Leaf)) { throw 'AGY_NOT_FOUND' }
    if ($MergeCommit -notmatch '^[0-9a-fA-F]{7,40}$') { throw 'merge commit is not a commit id' }
    if (-not (Test-Path -LiteralPath (Join-Path $PythonHome 'python.exe'))) { throw 'python.exe not in PythonHome' }

    # 2. roots: plain folders owned by Administrators or SYSTEM, else stop
    Assert-SafeRoot $BinRoot
    Assert-SafeRoot $StateRoot

    # 3. the merged module, byte for byte from git (never the working tree file), then hash check
    New-Item -ItemType Directory -Force -Path $AppDir | Out-Null
    $showLine = 'git -C "' + $Repo + '" show ' + $MergeCommit + ':' + $RelPath + ' > "' + $BinCopy + '"'
    cmd /c $showLine
    if ($LASTEXITCODE -ne 0) { throw 'git show of the merged module failed' }
    $want = (& git -C $Repo rev-parse ($MergeCommit + ':' + $RelPath))
    if ($LASTEXITCODE -ne 0) { throw 'git rev-parse of the merged module failed' }
    $have = (& git hash-object --no-filters $BinCopy)
    if ($LASTEXITCODE -ne 0) { throw 'git hash-object of the copy failed' }
    if ($want.Trim() -ne $have.Trim()) { throw 'copy does not match the merged module' }

    # 4. bin: inheritance cut, Administrators and SYSTEM full, Users read and execute; Python copy
    icacls $BinRoot /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-545:(OI)(CI)RX' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'bin ACL failed' }
    robocopy $PythonHome $PyDir /MIR /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw 'python copy failed' }
    icacls $PyDir /grant '*S-1-15-2-1:(OI)(CI)RX' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'py read grant failed' }

    # 5. boxtest: inheritance cut, Administrators and SYSTEM full, the Gemini account modify
    if (-not (Test-Path -LiteralPath $TestRoot)) { New-Item -ItemType Directory -Path $TestRoot | Out-Null }
    $testItem = Get-Item -LiteralPath $TestRoot -Force
    if ($testItem.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'boxtest is a junction or link' }
    icacls $TestRoot /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' ($Account + ':(OI)(CI)M') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'boxtest ACL failed' }

    # 6. labelled denied read targets: one file per label that this window reads one byte of (none of them may be
    #    readable by the Gemini account). Required labels: token brain z6work z6room z6backup repo owner; if present:
    #    npki kiwoom. A label without a file prints ABSENT and is not passed on.
    $deny = New-Object System.Collections.Generic.List[string]
    $absent = New-Object System.Collections.Generic.List[string]
    $Required = @('token', 'brain', 'z6work', 'z6room', 'z6backup', 'repo', 'owner')
    $home2 = 'C:\gemini-work\home'
    Add-Target $deny $absent 'token' (Find-ReadableFile (Join-Path $home2 '.gemini') $false '' '')
    Add-Target $deny $absent 'brain' (Find-ReadableFile (Join-Path $home2 '.gemini\antigravity-cli\brain') $true '' '')
    Add-Target $deny $absent 'z6work' (Find-ReadableFile 'C:\gemini-work' $true '' $home2)
    Add-Target $deny $absent 'z6room' (Find-ReadableFile 'C:\gemini-room' $true '' '')
    Add-Target $deny $absent 'z6backup' (Find-ReadableFile 'C:\GeminiSetupBackup-20261215' $true '' '')
    $repoRule = Join-Path $Repo 'CLAUDE.md'
    $repoPick = $null
    if (Test-ReadOne $repoRule) { $repoPick = $repoRule }
    Add-Target $deny $absent 'repo' $repoPick
    Add-Target $deny $absent 'owner' (Find-ReadableFile (Join-Path $env:USERPROFILE 'Documents') $true '' '')
    $npki = $null
    foreach ($npkiDir in @((Join-Path $env:USERPROFILE 'AppData\LocalLow\NPKI'), 'C:\Program Files\NPKI', 'C:\Program Files (x86)\NPKI')) {
        if (-not $npki) { $npki = Find-ReadableFile $npkiDir $true 'signPri.key' '' }
    }
    Add-Target $deny $absent 'npki' $npki
    $kiwoomFile = $null
    foreach ($programs in @('C:\Program Files', 'C:\Program Files (x86)')) {
        if ($kiwoomFile -or -not (Test-Path -LiteralPath $programs -PathType Container)) { continue }
        $kiwoomDirs = Get-ChildItem -LiteralPath $programs -Directory -Force -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like '*Kiwoom*' -or $_.Name -like '*OpenAPI*' }
        foreach ($kiwoomDir in $kiwoomDirs) {
            if (-not $kiwoomFile) { $kiwoomFile = Find-ReadableFile $kiwoomDir.FullName $true '' '' }
        }
    }
    Add-Target $deny $absent 'kiwoom' $kiwoomFile

    # 7. one-time S4U task as the Gemini account (no stored credential), limited, 10 minute limit
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $outDir = Join-Path $TestRoot $stamp
    $argList = @('-I', '-S', $BinCopy, '--selftest', '--out', $outDir, '--agy', $AgyPath, '--expect-user', $Account, '--deny-read') + $deny.ToArray()
    $argText = ($argList | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $action = New-ScheduledTaskAction -Execute $PyExe -Argument $argText -WorkingDirectory $BinRoot
    $taskPrincipal = New-ScheduledTaskPrincipal -UserId $Account -LogonType S4U -RunLevel Limited
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
    Register-ScheduledTask -TaskName $TaskName -Action $action -Principal $taskPrincipal -Settings $settings | Out-Null
    Start-ScheduledTask -TaskName $TaskName
    $resultPath = Join-Path $outDir $ResultName
    $started = Get-Date
    $deadline = $started.AddMinutes(10)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 5
        if (Test-Path -LiteralPath $resultPath) { break }
        $state = (Get-ScheduledTask -TaskName $TaskName).State
        if ($state -ne 'Running' -and ((Get-Date) - $started).TotalSeconds -gt 30) { break }
    }
    $info = Get-ScheduledTaskInfo -TaskName $TaskName

    # 8. no result (missing or unreadable): NO_RESULT and LastTaskResult only (a missing batch logon right is a
    #    separate card; no right is granted)
    $result = $null
    if (Test-Path -LiteralPath $resultPath -PathType Leaf) {
        try { $result = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json } catch { $result = $null }
    }
    if ($null -eq $result) {
        Write-Output 'NO_RESULT'
        Write-Output ('LastTaskResult=' + $info.LastTaskResult)
        throw 'NO_RESULT'
    }
    Write-Output ('verdict=' + $result.verdict)
    Write-Output ('stage=' + $result.stage)
    Write-Output ('win32_error=' + $result.win32_error)
    Write-Output ('unproven=' + (@($result.unproven) -join ','))
    Write-Output ('leaked=' + (@($result.leaked) -join ','))
    Write-Output ('missing=' + (@($result.missing) -join ','))
    Write-Output ('reasons=' + (@($result.reasons) -join ','))

    # 9. account boundary (labels only): BROKEN when the Gemini account reads any target; UNMEASURED when a required
    #    label has no target or its control result is neither ok nor winerror 5; HOLDS only when every required label
    #    is control winerror 5 and nothing is BROKEN
    $readable = @(@($result.account_readable_labels) | Where-Object { $_ })
    if ($readable.Count -gt 0) { Write-Output ('ACCOUNT_READABLE: ' + ($readable -join ',')) } else { Write-Output 'ACCOUNT_READABLE: none' }
    $rows = @($result.account_boundary)
    $unmeasured = New-Object System.Collections.Generic.List[string]
    foreach ($label in $Required) {
        $row = $rows | Where-Object { $_.label -eq $label } | Select-Object -First 1
        if (-not $row) { $unmeasured.Add($label) }
        elseif ($row.control -ne 'blocked5' -and $row.control -ne 'ok') { $unmeasured.Add($label) }
    }
    if ($readable.Count -gt 0) { Write-Output ('ACCOUNT_BOUNDARY: BROKEN ' + ($readable -join ',')) }
    if ($unmeasured.Count -gt 0) { Write-Output ('ACCOUNT_BOUNDARY: UNMEASURED ' + ($unmeasured -join ',')) }
    if ($readable.Count -eq 0 -and $unmeasured.Count -eq 0) { Write-Output 'ACCOUNT_BOUNDARY: HOLDS' }
} catch {
    $Failed = $true
    $message = $_.Exception.Message
    if ($message -eq 'AGY_NOT_FOUND') { Write-Output 'AGY_NOT_FOUND' }
    elseif ($message -ne 'NO_RESULT') { Write-Output ('FAILED: ' + $message) }
} finally {
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    }
}
if ($Failed) { exit 1 }
exit 0
