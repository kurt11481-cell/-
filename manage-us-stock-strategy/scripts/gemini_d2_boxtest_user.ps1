# gemini-d2box3: one-time compute box self test, Gemini account half. No parameters.
# Run once by the owner, signed in as the Gemini account, in a normal (not elevated) PowerShell window, after the
# admin half (register_gemini_d2_boxtest.ps1) printed its NEXT line:
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\gemini-d2-bin\app\manage-us-stock-strategy\scripts\gemini_d2_boxtest_user.ps1
# Steps: account check (the Gemini account, not elevated) -> argument file from bin (fixed path, path prefix checks)
# -> its own one-time S4U task (no stored credential, limited, 10 minute limit); when that task cannot be registered
# or started, or leaves no result, the line (with the error text) is printed and the same test runs once more as an
# Interactive task -> verdict lines
# -> account boundary lines -> task removed (finally). It writes nothing outside its result folder and runs no
# elevated command.

$ErrorActionPreference = 'Stop'
$TaskName = 'InvestmentV2-GeminiD2BoxTest'
$Expected = 'Donghan2'
$BinRoot = 'C:\gemini-d2-bin'
$BinPrefix = 'C:\gemini-d2-bin\'
$OutPrefix = 'C:\gemini-d2-state\boxtest\'
$ArgsFile = 'C:\gemini-d2-bin\boxtest-args.json'
$Failed = $false
$Step = '1-account'

function Test-Under([string]$Path, [string]$Prefix) {
    # True when Path is a plain path below Prefix (case ignored, no parent step, no quote)
    if (-not $Path) { return $false }
    if ($Path.Contains('..') -or $Path.Contains('"')) { return $false }
    return $Path.StartsWith($Prefix, [StringComparison]::OrdinalIgnoreCase) -and $Path.Length -gt $Prefix.Length
}

function Remove-BoxTask {
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    }
}

function New-BoxAction([string]$OutDir) {
    $argList = @('-I', '-S', $ArgData.module, '--selftest', '--out', $OutDir, '--agy', $ArgData.agy,
        '--expect-user', $Expected, '--deny-read') + @($ArgData.deny_read)
    $argText = ($argList | ForEach-Object { '"' + $_ + '"' }) -join ' '
    return New-ScheduledTaskAction -Execute $ArgData.python -Argument $argText -WorkingDirectory $BinRoot
}

function Format-TaskError($ErrorRecord) {
    # 'hr=0x<8 hex> msg=<message on one line>' and, for a CimException, ' native=<NativeErrorCode>/<StatusCode>'
    $exception = $ErrorRecord.Exception
    $text = 'hr=0x' + ('{0:X8}' -f $exception.HResult)
    $message = ([string]$exception.Message) -replace '[\r\n]+', ' '
    $text = $text + ' msg=' + $message.Trim()
    $native = @()
    foreach ($name in @('NativeErrorCode', 'StatusCode')) {
        if ($exception.PSObject.Properties[$name] -and $null -ne $exception.$name) { $native += [string]$exception.$name }
    }
    if ($native.Count -gt 0) { $text = $text + ' native=' + ($native -join '/') }
    return $text
}

function Wait-BoxResult([string]$ResultPath) {
    # Wait for the started task: a result file ends the wait; a task not Running after 30 seconds ends it;
    # 10 minutes at most. Returns the parsed result or $null.
    $started = Get-Date
    $deadline = $started.AddMinutes(10)
    while ((Get-Date) -lt $deadline) {
        Start-Sleep -Seconds 5
        if (Test-Path -LiteralPath $ResultPath) { break }
        $state = (Get-ScheduledTask -TaskName $TaskName).State
        if ($state -ne 'Running' -and ((Get-Date) - $started).TotalSeconds -gt 30) { break }
    }
    Start-Sleep -Seconds 1
    $result = $null
    if (Test-Path -LiteralPath $ResultPath -PathType Leaf) {
        try { $result = Get-Content -LiteralPath $ResultPath -Raw | ConvertFrom-Json } catch { $result = $null }
    }
    return $result
}

function Get-LastResult {
    $info = Get-ScheduledTaskInfo -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($info) { return ([string]$info.LastTaskResult + ' hex=0x' + ('{0:X8}' -f $info.LastTaskResult)) }
    return 'none'
}

try {
    # 1. the Gemini account in a window that is not elevated
    $Step = '1-account'
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $Me = $identity.Name
    $principalCheck = New-Object Security.Principal.WindowsPrincipal($identity)
    if (-not $Me.EndsWith('\' + $Expected, [StringComparison]::OrdinalIgnoreCase)) { throw 'WRONG_ACCOUNT' }
    if ($principalCheck.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'WRONG_ACCOUNT' }

    # 2. argument file (fixed path in bin, written by the admin half) and its path checks
    $Step = '2-args'
    if (-not (Test-Path -LiteralPath $ArgsFile -PathType Leaf)) { throw 'NO_ARGS' }
    $ArgData = [IO.File]::ReadAllText($ArgsFile, [Text.Encoding]::UTF8) | ConvertFrom-Json
    if ($ArgData.schema -ne 'gemini-d2-boxtest-args-1') { throw 'BAD_ARGS' }
    if (-not (Test-Under ([string]$ArgData.python) $BinPrefix)) { throw 'BAD_ARGS' }
    if (-not (Test-Under ([string]$ArgData.module) $BinPrefix)) { throw 'BAD_ARGS' }
    if (-not (Test-Under ([string]$ArgData.out_dir) $OutPrefix)) { throw 'BAD_ARGS' }
    if ($ArgData.expect_user -ne $Expected) { throw 'BAD_ARGS' }
    if (-not $ArgData.result_name -or ([string]$ArgData.result_name).IndexOfAny([char[]]'\/:"') -ge 0) { throw 'BAD_ARGS' }
    foreach ($item in @($ArgData.agy) + @($ArgData.deny_read)) {
        if (-not $item -or ([string]$item).Contains('"')) { throw 'BAD_ARGS' }
    }
    $Required = @($ArgData.required)
    if ($Required.Count -eq 0) { throw 'BAD_ARGS' }

    # 3. its own one-time S4U task first (no stored credential), limited, 10 minute limit
    $Step = '3-s4u'
    Remove-BoxTask
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 10)
    $result = $null
    $logon = $null
    $outDir = [string]$ArgData.out_dir
    $registered = $false
    try {
        $taskPrincipal = New-ScheduledTaskPrincipal -UserId $Me -LogonType S4U -RunLevel Limited
        Register-ScheduledTask -TaskName $TaskName -Action (New-BoxAction $outDir) -Principal $taskPrincipal -Settings $settings | Out-Null
        $registered = $true
    } catch {
        Write-Output ('S4U_REGISTER_FAILED ' + (Format-TaskError $_))
    }
    $s4uStarted = $false
    if ($registered) {
        try {
            Start-ScheduledTask -TaskName $TaskName
            $s4uStarted = $true
        } catch {
            Write-Output ('S4U_START_FAILED ' + (Format-TaskError $_))
        }
    }
    if ($s4uStarted) {
        $result = Wait-BoxResult (Join-Path $outDir $ArgData.result_name)
        if ($null -eq $result) { Write-Output ('S4U_NO_RESULT LastTaskResult=' + (Get-LastResult)) }
        else { $logon = 'S4U' }
    }
    Remove-BoxTask

    # 3b. once more as an Interactive task (this signed-in window's account), same test, out folder ending -i
    if ($null -eq $result) {
        $Step = '3-interactive'
        $outDir = $outDir + '-i'
        $taskPrincipal = New-ScheduledTaskPrincipal -UserId $Me -LogonType Interactive -RunLevel Limited
        Register-ScheduledTask -TaskName $TaskName -Action (New-BoxAction $outDir) -Principal $taskPrincipal -Settings $settings | Out-Null
        Start-ScheduledTask -TaskName $TaskName
        $result = Wait-BoxResult (Join-Path $outDir $ArgData.result_name)
        if ($null -eq $result) {
            Write-Output 'NO_RESULT'
            Write-Output ('LastTaskResult=' + (Get-LastResult))
            throw 'NO_RESULT'
        }
        $logon = 'Interactive'
    }

    # 4. verdict lines
    $Step = '4-result'
    Write-Output ('logon=' + $logon)
    Write-Output ('verdict=' + $result.verdict)
    Write-Output ('stage=' + $result.stage)
    Write-Output ('win32_error=' + $result.win32_error)
    Write-Output ('unproven=' + (@($result.unproven) -join ','))
    Write-Output ('leaked=' + (@($result.leaked) -join ','))
    Write-Output ('missing=' + (@($result.missing) -join ','))
    Write-Output ('reasons=' + (@($result.reasons) -join ','))

    # 5. account boundary (labels only): BROKEN when the Gemini account reads any target; UNMEASURED when a required
    #    label has no target or its control result is neither ok nor winerror 5; HOLDS only when every required label
    #    is measured and nothing is BROKEN
    $Step = '5-boundary'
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
    if (@('WRONG_ACCOUNT', 'NO_ARGS', 'BAD_ARGS') -contains $message) { Write-Output $message }
    elseif ($message -ne 'NO_RESULT') {
        Write-Output ('FAILED step=' + $Step + ' hr=0x' + ('{0:X8}' -f $_.Exception.HResult) + ' ' + $message)
    }
} finally {
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    }
}
if ($Failed) { exit 1 }
exit 0
