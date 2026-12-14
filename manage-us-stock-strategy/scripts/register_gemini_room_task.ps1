param(
    [string]$RepoRoot = '',
    [string]$PythonExe = '',
    [string]$AdminDir = 'C:\Program Files\InvestmentV2-GeminiRoom',
    [string]$ExpectedSha256 = '',
    [switch]$Unregister
)

# Gemini room launcher: install the admin copy and register the elevated task (groom-up, 2026-12-14).
# The owner runs this from an elevated Windows PowerShell window through the install line only. That line
# reads this file as bytes once, checks its sha256 and runs those same bytes, so this script never asks for
# its own location. Run once after every code change to the four copied files.
# Order: elevated check -> python folder check (whole tree, owners and write rights by SID, no venv files)
#   -> admin folder check (owner by SID, protected ACL) -> copy four files -> sha256 of each copy against
#   -ExpectedSha256 and against the repository file -> create the two admin disks only when missing
#   -> hashes.json -> register the task as the local system account, highest run level -> read it back.
# It never starts the room or the task and never deletes the admin folder (records and disks stay).
# -Unregister removes only the scheduled task.

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 2.0

$TaskName = 'InvestmentV2-GeminiRoomUp'
$SidAdmins = 'S-1-5-32-544'
$SidSystem = 'S-1-5-18'
$SidTrustedInstaller = 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464'
$SidUsers = 'S-1-5-32-545'
$TrustedSids = @($SidAdmins, $SidSystem, $SidTrustedInstaller)
# Write, AppendData, CreateFiles, CreateDirectories, Delete, DeleteSubdirectoriesAndFiles, ChangePermissions,
# TakeOwnership (Modify and FullControl include these), WriteAttributes, WriteExtendedAttributes, GENERIC_WRITE,
# GENERIC_ALL.
$WriteMask = [int64](0x2 -bor 0x4 -bor 0x10 -bor 0x40 -bor 0x100 -bor 0x10000 -bor 0x40000 -bor 0x80000 `
    -bor 0x40000000 -bor 0x10000000)
$CopyFiles = [ordered]@{
    'gemini_room_up.py' = 'manage-us-stock-strategy\scripts\gemini_room_up.py'
    'gemini_room_common.py' = 'manage-us-stock-strategy\scripts\gemini_room_common.py'
    'gemini-room-config.json' = 'manage-us-stock-strategy\assets\gemini-room-config.json'
    'gemini-room-up-config.json' = 'manage-us-stock-strategy\assets\gemini-room-up-config.json'
}

function Stop-Register([string]$Reason) {
    Write-Output ('gemini-room-register outcome=STOP reason=' + $Reason)
    throw ('REGISTER_STOP ' + $Reason)
}

function Get-Sha256Hex([byte[]]$Bytes) {
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try { return (-join ($hasher.ComputeHash($Bytes) | ForEach-Object { $_.ToString('x2') })) }
    finally { $hasher.Dispose() }
}

function Get-OwnerSid([string]$Path) {
    $acl = Get-Acl -LiteralPath $Path
    return $acl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value
}

# ---------------------------------------------------------------- 1. elevated window only
$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
$windowsPrincipal = New-Object System.Security.Principal.WindowsPrincipal($identity)
if (-not $windowsPrincipal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Stop-Register 'NOT_ADMIN'
}

if ($Unregister) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Output ('gemini-room-register task=' + $TaskName + ' outcome=UNREGISTERED')
    return
}

if ([string]::IsNullOrWhiteSpace($RepoRoot)) { Stop-Register 'REPO_ROOT_MISSING' }
if ([string]::IsNullOrWhiteSpace($PythonExe)) { Stop-Register 'PYTHON_EXE_MISSING' }
foreach ($value in @($RepoRoot, $PythonExe, $AdminDir)) {
    if ($value.Contains('%') -or $value.Contains('"') -or $value.StartsWith('\\')) { Stop-Register 'PATH_CHARS' }
}
$repoFull = [System.IO.Path]::GetFullPath($RepoRoot).TrimEnd('\')
if (-not (Test-Path -LiteralPath $repoFull -PathType Container)) { Stop-Register 'REPO_ROOT_NOT_FOUND' }

# ---------------------------------------------------------------- 2. python folder
$pyFull = [System.IO.Path]::GetFullPath($PythonExe)
if ($pyFull -like 'C:\Users\*' -or $pyFull -like '*\WindowsApps\*' -or $pyFull -like 'E:\*') {
    Stop-Register 'PYTHON_PLACE'
}
if (@('python.exe', 'pythonw.exe') -notcontains (Split-Path -Leaf $pyFull).ToLowerInvariant()) {
    Stop-Register 'PYTHON_NAME'
}
if (-not (Test-Path -LiteralPath $pyFull -PathType Leaf)) { Stop-Register 'PYTHON_NOT_FOUND' }
$pyDir = Split-Path -Parent $pyFull

# pyvenv.cfg or *._pth in the python folder or any parent folder
$walk = $pyDir
while (-not [string]::IsNullOrEmpty($walk)) {
    if (Test-Path -LiteralPath (Join-Path $walk 'pyvenv.cfg')) { Stop-Register 'PYTHON_VENV_FILE' }
    if (@(Get-ChildItem -LiteralPath $walk -Filter '*._pth' -Force).Count -gt 0) { Stop-Register 'PYTHON_PTH_FILE' }
    $parent = Split-Path -Parent $walk
    if ($parent -eq $walk) { break }
    $walk = $parent
}

# whole python tree (folder, all sub folders and files): owner and write rights by SID, no reparse points
$pyItems = @(Get-Item -LiteralPath $pyDir -Force) + @(Get-ChildItem -LiteralPath $pyDir -Recurse -Force)
foreach ($item in $pyItems) {
    if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
        Stop-Register ('PYTHON_REPARSE_POINT ' + $item.FullName)
    }
    $itemAcl = Get-Acl -LiteralPath $item.FullName
    $itemOwner = $itemAcl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value
    if ($TrustedSids -notcontains $itemOwner) { Stop-Register ('PYTHON_OWNER ' + $item.FullName) }
    foreach ($rule in $itemAcl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier])) {
        if ($rule.AccessControlType -ne [System.Security.AccessControl.AccessControlType]::Allow) { continue }
        if ($TrustedSids -contains $rule.IdentityReference.Value) { continue }
        if (([int64]$rule.FileSystemRights -band $WriteMask) -ne 0) {
            Stop-Register ('PYTHON_WRITABLE ' + $item.FullName + ' ' + $rule.IdentityReference.Value)
        }
    }
}
Write-Output ('python_folder=' + $pyDir + ' items=' + $pyItems.Count + ' check=OK')

# ---------------------------------------------------------------- 3. admin folder
$adminFull = [System.IO.Path]::GetFullPath($AdminDir).TrimEnd('\')
if (-not ($adminFull -like 'C:\Program Files\?*' -or $adminFull -like 'C:\ProgramData\?*')) {
    Stop-Register 'ADMIN_DIR_PLACE'
}
if ($adminFull -notmatch '^[A-Za-z]:\\[A-Za-z0-9 ._()~\\-]{1,180}$') { Stop-Register 'ADMIN_DIR_CHARS' }
if (Test-Path -LiteralPath $adminFull) {
    $adminItem = Get-Item -LiteralPath $adminFull -Force
    if ($adminItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint) { Stop-Register 'ADMIN_DIR_REPARSE' }
    $adminOwner = Get-OwnerSid $adminFull
    if (@($SidAdmins, $SidSystem) -notcontains $adminOwner) { Stop-Register 'ADMIN_DIR_OWNER' }
} else {
    New-Item -ItemType Directory -Path $adminFull | Out-Null
    $newAcl = New-Object System.Security.AccessControl.DirectorySecurity
    $newAcl.SetOwner((New-Object System.Security.Principal.SecurityIdentifier($SidAdmins)))
    $newAcl.SetAccessRuleProtection($true, $false)
    $inherit = [System.Security.AccessControl.InheritanceFlags]'ContainerInherit, ObjectInherit'
    $propagate = [System.Security.AccessControl.PropagationFlags]::None
    foreach ($pair in @(@($SidSystem, 'FullControl'), @($SidAdmins, 'FullControl'), @($SidUsers, 'ReadAndExecute'))) {
        $sid = New-Object System.Security.Principal.SecurityIdentifier($pair[0])
        $rights = [System.Security.AccessControl.FileSystemRights]$pair[1]
        $newRule = New-Object System.Security.AccessControl.FileSystemAccessRule($sid, $rights, $inherit, $propagate,
            [System.Security.AccessControl.AccessControlType]::Allow)
        $newAcl.AddAccessRule($newRule)
    }
    Set-Acl -LiteralPath $adminFull -AclObject $newAcl
}
# read the folder ACL back: owner Administrators or SYSTEM, inheritance cut, only SYSTEM, Administrators, Users
$checkAcl = Get-Acl -LiteralPath $adminFull
if (@($SidAdmins, $SidSystem) -notcontains $checkAcl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value) {
    Stop-Register 'ADMIN_DIR_OWNER_AFTER'
}
if (-not $checkAcl.AreAccessRulesProtected) { Stop-Register 'ADMIN_DIR_INHERITED' }
foreach ($rule in $checkAcl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier])) {
    if ($rule.AccessControlType -ne [System.Security.AccessControl.AccessControlType]::Allow) { continue }
    $ruleSid = $rule.IdentityReference.Value
    if (@($SidAdmins, $SidSystem) -contains $ruleSid) { continue }
    if ($ruleSid -eq $SidUsers -and (([int64]$rule.FileSystemRights -band $WriteMask) -eq 0)) { continue }
    Stop-Register ('ADMIN_DIR_RULE ' + $ruleSid)
}
foreach ($sub in @('manage-us-stock-strategy\scripts', 'manage-us-stock-strategy\assets', 'disks', 'records', 'tmp')) {
    New-Item -ItemType Directory -Path (Join-Path $adminFull $sub) -Force | Out-Null
}
Write-Output ('admin_folder=' + $adminFull + ' check=OK')

# ---------------------------------------------------------------- 4. copy the four files
$expected = @{}
foreach ($part in ($ExpectedSha256 -split ';')) {
    if ([string]::IsNullOrWhiteSpace($part)) { continue }
    $pieces = $part.Split('=')
    if ($pieces.Count -ne 2) { Stop-Register 'EXPECTED_SHA256_FORMAT' }
    $expected[$pieces[0].Trim()] = $pieces[1].Trim().ToLowerInvariant()
}
if ($expected.Count -ne $CopyFiles.Count) { Stop-Register 'EXPECTED_SHA256_COUNT' }
foreach ($name in $CopyFiles.Keys) {
    if (-not $expected.ContainsKey($name)) { Stop-Register ('EXPECTED_SHA256_MISSING ' + $name) }
    if ($expected[$name] -notmatch '^[0-9a-f]{64}$') { Stop-Register ('EXPECTED_SHA256_VALUE ' + $name) }
}
foreach ($name in $CopyFiles.Keys) {
    $source = Join-Path $repoFull $CopyFiles[$name]
    $target = Join-Path $adminFull $CopyFiles[$name]
    [System.IO.File]::WriteAllBytes($target, [System.IO.File]::ReadAllBytes($source))
}
# sha256 of every copy against -ExpectedSha256 and against the repository file (both)
$copied = [ordered]@{}
foreach ($name in $CopyFiles.Keys) {
    $copyHash = Get-Sha256Hex ([System.IO.File]::ReadAllBytes((Join-Path $adminFull $CopyFiles[$name])))
    $repoHash = Get-Sha256Hex ([System.IO.File]::ReadAllBytes((Join-Path $repoFull $CopyFiles[$name])))
    if ($copyHash -ne $expected[$name]) { Stop-Register ('COPY_HASH_EXPECTED ' + $name) }
    if ($copyHash -ne $repoHash) { Stop-Register ('COPY_HASH_REPO ' + $name) }
    $copied[$name] = $copyHash
    Write-Output ('copied ' + $name + ' sha256=' + $copyHash)
}

# ---------------------------------------------------------------- 5. admin disks (only when missing)
$roomCfg = [System.IO.File]::ReadAllText((Join-Path $adminFull $CopyFiles['gemini-room-config.json'])) | ConvertFrom-Json
$upCfg = [System.IO.File]::ReadAllText((Join-Path $adminFull $CopyFiles['gemini-room-up-config.json'])) | ConvertFrom-Json
foreach ($diskName in @($roomCfg.in_disk, $roomCfg.out_disk)) {
    if ([string]$diskName -notmatch '^[A-Za-z0-9._-]{1,64}\.vhdx$') { Stop-Register 'DISK_NAME' }
}
foreach ($disk in @(@($roomCfg.in_disk, $roomCfg.in_bytes), @($roomCfg.out_disk, $roomCfg.out_bytes))) {
    $diskPath = Join-Path (Join-Path $adminFull 'disks') ([string]$disk[0])
    if (Test-Path -LiteralPath $diskPath) {
        Write-Output ('disk ' + $diskPath + ' kept')
        continue
    }
    New-VHD -Path $diskPath -SizeBytes ([uint64]$disk[1]) -Fixed | Out-Null
    Write-Output ('disk ' + $diskPath + ' created bytes=' + $disk[1])
}

# ---------------------------------------------------------------- 6. hashes.json
$hashesPath = Join-Path $adminFull 'hashes.json'
$hashes = [ordered]@{
    schema = 'gemini-room-hashes-1'
    python_dir = $pyDir.ToLowerInvariant()
    files = $copied
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($hashesPath, ($hashes | ConvertTo-Json -Depth 4), $utf8)

# ---------------------------------------------------------------- 7. register the task
$upCopy = Join-Path $adminFull $CopyFiles['gemini_room_up.py']
$cfgCopy = Join-Path $adminFull $CopyFiles['gemini-room-config.json']
$upCfgCopy = Join-Path $adminFull $CopyFiles['gemini-room-up-config.json']
$arguments = ('-I -S "{0}" --job auto --repo "{1}" --admin-dir "{2}" --hashes "{3}" --config "{4}" --up-config "{5}"' -f `
    $upCopy, $repoFull, $adminFull, $hashesPath, $cfgCopy, $upCfgCopy)
$action = New-ScheduledTaskAction -Execute ('"' + $pyFull + '"') -Argument $arguments -WorkingDirectory $adminFull
$triggers = @()
foreach ($window in $upCfg.windows_kst) {
    $triggers += New-ScheduledTaskTrigger -Daily -At ([string]$window[0])
}
$limitMinutes = [int]$roomCfg.max_minutes + [int]$upCfg.stale_extra_minutes
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes $limitMinutes) `
    -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $triggers -Settings $settings `
    -Principal $principal -Description 'Investment_V2 Gemini room launcher (admin folder copy only, groom-up)' `
    -Force | Out-Null

# ---------------------------------------------------------------- 8. read the task back
$task = Get-ScheduledTask -TaskName $TaskName
$taskUser = [string]$task.Principal.UserId
$taskSid = (New-Object System.Security.Principal.NTAccount($taskUser)).Translate(
    [System.Security.Principal.SecurityIdentifier]).Value
$sameRunLevel = ([string]$task.Principal.RunLevel -eq [string]$principal.RunLevel)
$sameLogon = ([string]$task.Principal.LogonType -eq [string]$principal.LogonType)
$taskActions = @($task.Actions)
$sameAction = ($taskActions.Count -eq 1 -and $taskActions[0].Execute -eq $action.Execute -and
    $taskActions[0].Arguments -eq $action.Arguments)
Write-Output ('task=' + $TaskName + ' principal_sid=' + $taskSid + ' run_level=' + [string]$task.Principal.RunLevel +
    ' logon=' + [string]$task.Principal.LogonType + ' triggers=' + @($task.Triggers).Count +
    ' limit_minutes=' + $limitMinutes)
Write-Output ('action=' + $taskActions[0].Execute + ' ' + $taskActions[0].Arguments)
if ($taskSid -ne $SidSystem -or -not $sameRunLevel -or -not $sameLogon -or -not $sameAction) {
    Stop-Register 'TASK_READBACK'
}
Write-Output ('gemini-room-register task=' + $TaskName + ' outcome=REGISTERED')
