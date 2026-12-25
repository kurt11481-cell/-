# gemini-status-1225: READ ONLY look at why the Gemini account latched EXPECT_CHANGED.
# Writes no file, changes no task, right, registry value or switch. The only side effect is the clipboard copy
# of the printed lines. Same lists and noise rule as gemini_d2_runner.py (default_observe, compare_expect).
$ErrorActionPreference = 'Stop'
$Account = 'Donghan2'
$BinRoot = 'C:\gemini-d2-bin'
$StateRoot = 'C:\gemini-d2-state'
$ExpectedAgy = '8e631bf61272f62311feae6e02bb4981e086b1186a460d05c9e11959090a5fe3'
$guid = '\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}'
$noise = @(('^(ActionCenter|SoftLanding)(Deferral|RefreshForExpiration)Task-' + $guid + '$'),
    ('^(ActionCenter|SoftLanding)TriggerTask-[0-9]{1,30}-render-' + $guid + '$'))
$out = New-Object System.Collections.Generic.List[string]
function Say([string]$Text) { $out.Add($Text); Write-Host $Text }
function Test-Noise([string]$Name) { foreach ($p in $noise) { if ($Name -cmatch $p) { return $true } }; return $false }
function Get-Names([string]$Key) {
    if (-not (Test-Path -LiteralPath $Key)) { return @() }
    return @((Get-Item -LiteralPath $Key).Property | Where-Object { $null -ne $_ })
}
function Read-Json([string]$Path) { return ([IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8) | ConvertFrom-Json) }

$me = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host 'NEED_ADMIN - open PowerShell with "Run as administrator" and run the same line again.'
    exit 2
}
try {
    Say ('GEMINI_D2_LOOK ' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + ' KST')
    $sid = (Get-LocalUser -Name $Account).SID.Value
    $hive = 'Registry::HKEY_USERS\' + $sid
    if (-not (Test-Path -LiteralPath $hive)) { Say 'NOT_SIGNED_IN the Gemini account is signed out'; throw 'NOT_SIGNED_IN' }
    $cv = $hive + '\Software\Microsoft\Windows\CurrentVersion'
    $profilePath = (Get-CimInstance Win32_UserProfile -Filter ("SID='" + $sid + "'")).LocalPath
    $startupDir = Join-Path $profilePath 'AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup'
    $expect = Read-Json (Join-Path $BinRoot 'expect.json')
    Say ('EXPECT made=' + $expect.made_kst)
    $taskObjects = @(Get-ScheduledTask | Where-Object { $_.Principal.UserId -like ('*' + $Account) })
    $startup = @()
    if (Test-Path -LiteralPath $startupDir) { $startup = @(Get-ChildItem -LiteralPath $startupDir -Force | ForEach-Object { [string]$_.Name }) }
    $seen = @{ tasks = @($taskObjects | ForEach-Object { [string]$_.TaskName }); run = @(Get-Names ($cv + '\Run'))
        runonce = @(Get-Names ($cv + '\RunOnce')); startup = $startup }
    $changes = 0
    foreach ($field in @('tasks', 'run', 'runonce', 'startup')) {
        $want = @($expect.$field)
        $have = @($seen[$field])
        if ($field -eq 'tasks') {
            $okNames = @($expect.transient_ok)
            $want = @($want | Where-Object { ($okNames -cnotcontains $_) -and -not (Test-Noise $_) })
            $have = @($have | Where-Object { ($okNames -cnotcontains $_) -and -not (Test-Noise $_) })
        }
        Say ('LIST ' + $field + ' expected=' + $want.Count + ' now=' + $have.Count)
        foreach ($name in $have) {
            if ($want -ccontains $name) { continue }
            $changes++
            $detail = ''
            if ($field -eq 'run') { $detail = [string](Get-Item -LiteralPath ($cv + '\Run')).GetValue($name) }
            if ($field -eq 'runonce') { $detail = [string](Get-Item -LiteralPath ($cv + '\RunOnce')).GetValue($name) }
            if ($field -eq 'tasks') {
                $task = @($taskObjects | Where-Object { $_.TaskName -ceq $name })[0]
                $detail = $task.TaskPath + ' author=' + $task.Author + ' does=' + (@($task.Actions | ForEach-Object { [string]$_.Execute + ' ' + [string]$_.Arguments + [string]$_.ClassId }) -join ' ; ')
            }
            Say ('  NEW  ' + $field + ' [' + $name + '] ' + $detail)
        }
        foreach ($name in $want) { if ($have -cnotcontains $name) { $changes++; Say ('  GONE ' + $field + ' [' + $name + ']') } }
    }
    Say ('CHANGES ' + $changes)
    $latchPath = Join-Path $StateRoot 'latches.json'
    if (Test-Path -LiteralPath $latchPath) {
        foreach ($row in @((Read-Json $latchPath).latches)) { Say ('LATCH ' + $row.reason + ' first=' + $row.first_kst + ' last=' + $row.latched_kst) }
    } else { Say 'LATCH file missing' }
    $limits = Read-Json (Join-Path $BinRoot 'limits.json')
    Say ('LIMITS approved=' + $limits.approved_kst + ' expires=' + $limits.expires_kst + ' kinds=' + (@($limits.kinds) -join ',') + ' daily=' + $limits.daily_max)
    $agy = (Get-FileHash -LiteralPath (Join-Path $BinRoot 'agy.exe') -Algorithm SHA256).Hash.ToLowerInvariant()
    Say ('AGY same=' + (($agy -ceq $ExpectedAgy) -and ($limits.agy_sha256 -ceq $ExpectedAgy)))
    $install = Read-Json (Join-Path $BinRoot 'install.json')
    $bad = 0; $total = 0
    foreach ($item in $install.files.PSObject.Properties) {
        $total++
        $path = Join-Path $BinRoot ($item.Name -replace '/', '\')
        if (-not (Test-Path -LiteralPath $path)) { $bad++; continue }
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -cne [string]$item.Value) { $bad++ }
    }
    Say ('BIN files=' + $total + ' different=' + $bad)
    Say 'LOOK_DONE'
} catch {
    Say ('LOOK_STOPPED ' + $_.Exception.Message)
}
try { ($out -join "`r`n") | Set-Clipboard; Write-Host 'COPIED - paste it into the project thread.' } catch { Write-Host 'COPY_FAILED - select the lines above and copy them.' }
