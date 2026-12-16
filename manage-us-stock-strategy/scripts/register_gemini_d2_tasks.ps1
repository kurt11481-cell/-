# gemini-d2: install the Gemini dedicated-account runner and register its two Windows tasks. Run by the owner in an
# elevated PowerShell window, once after the merge (again later gives the same result):
#   .\manage-us-stock-strategy\scripts\register_gemini_d2_tasks.ps1 -MergeCommit <merge commit> [-PlanOnly]
#   .\manage-us-stock-strategy\scripts\register_gemini_d2_tasks.ps1 -Remove
# Order (2nd edition item 12): 1 elevated window, Python copy and the Gemini account checked -> 2 the two STOP files
# -> 3 the Gemini account signed in (else D2_NOT_SIGNED_IN, nothing else changed) -> 4 runner task registered
# disabled (else REGISTER_FAILED, nothing else changed) -> 5 batch logon right taken back from the Gemini account SID
# only -> 6 group, bin (add only), dedicated home, state, share folders, runner --setup-low -> 6-projects (the
# projects file home\.gemini\config\projects\default-cli-project.json made when missing, never overwritten,
# gemini-d2hold H4) -> 7 expect.json ->
# 8 both tasks enabled. The runner task runs as the Gemini account, Interactive (only while that account is signed in,
# in its own session), Limited; the scheduler stores no credential and this script asks for, types or keeps none.
# limits.json is not made here (the switch-on card writes it). No other task, right or account is changed.
# When the Gemini account is newly added to the group, its open logon does not have the group yet: the script prints
# RELOGON_NEEDED and the NEXT line says sign that account out, sign in again, run --login, then switch user back.
# -Remove deletes the two tasks only and writes C:\gemini-share\in\STOP (bin, home, state and ACLs stay).
param(
    [string]$MergeCommit = '',
    [switch]$PlanOnly,
    [switch]$Remove
)

$ErrorActionPreference = 'Stop'
$RunnerTask = 'InvestmentV2-GeminiD2Runner'
$FeederTask = 'InvestmentV2-GeminiD2Feeder'
$TaskNames = @($RunnerTask, $FeederTask)
$Account = 'Donghan2'
$Group = 'GeminiD2Users'
$BinRoot = 'C:\gemini-d2-bin'
$HomeRoot = 'C:\gemini-d2-home'
$StateRoot = 'C:\gemini-d2-state'
$ShareRoot = 'C:\gemini-share'
$ShareIn = 'C:\gemini-share\in'
$ShareOut = 'C:\gemini-share\out'
$PyDir = Join-Path $BinRoot 'py'
$PyExe = Join-Path $PyDir 'python.exe'
$PywExe = Join-Path $PyDir 'pythonw.exe'
$AppRoot = Join-Path $BinRoot 'app'
$RunnerPath = 'C:\gemini-d2-bin\app\manage-us-stock-strategy\scripts\gemini_d2_runner.py'
$SourceAgy = 'C:\gemini-work\bin\agy.exe'
$BinAgy = Join-Path $BinRoot 'agy.exe'
$Repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$QueueStop = Join-Path $Repo 'docs\claude\_gemini-d2-queue\STOP'
$FeederPath = Join-Path $Repo 'manage-us-stock-strategy\scripts\gemini_d2_feeder.py'
$ManifestDoc = 'docs/claude/gemini-share-manifest-draft-2026-12-14.md'
$ManifestRowCount = 29  # rows of its approved list table (owner card 2026-12-14 '29 approved')
# runner side files only (import lines: runner -> gemini_d2_common, gemini_worker; gemini_worker -> llm_pilot_common)
$AppFiles = @(
    'manage-us-stock-strategy/scripts/gemini_d2_runner.py',
    'manage-us-stock-strategy/scripts/gemini_d2_common.py',
    'manage-us-stock-strategy/scripts/gemini_worker.py',
    'manage-us-stock-strategy/scripts/llm_pilot_common.py',
    'manage-us-stock-strategy/assets/gemini-d2-kinds.json',
    'manage-us-stock-strategy/assets/gemini-d2-trials/v3-table.md',
    'manage-us-stock-strategy/assets/gemini-d2-trials/v3-ledger.md',
    'manage-us-stock-strategy/assets/gemini-d2-trials/v11-induce.md'
)
# the fixed self test script is copied again so no older copy stays in bin (2nd edition item 12)
$BoxUserRel = 'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1'
$TransientOk = @('InvestmentV2-GeminiD2BoxTest')
$SidAdmins = 'S-1-5-32-544'
$SidSystem = 'S-1-5-18'
$SidTrustedInstaller = 'S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464'
$TrustedSids = @($SidAdmins, $SidSystem, $SidTrustedInstaller)
$WriteMask = [int64](0x2 -bor 0x4 -bor 0x10 -bor 0x40 -bor 0x100 -bor 0x10000 -bor 0x40000 -bor 0x80000 `
    -bor 0x40000000 -bor 0x10000000)
$Utf8 = New-Object Text.UTF8Encoding($false)
$Step = '1-admin'

$LsaSource = @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Security.Principal;

public static class GeminiD2LsaRevoke
{
    [StructLayout(LayoutKind.Sequential)]
    private struct LSA_UNICODE_STRING { public ushort Length; public ushort MaximumLength; public IntPtr Buffer; }

    [StructLayout(LayoutKind.Sequential)]
    private struct LSA_OBJECT_ATTRIBUTES
    {
        public int Length; public IntPtr RootDirectory; public IntPtr ObjectName; public uint Attributes;
        public IntPtr SecurityDescriptor; public IntPtr SecurityQualityOfService;
    }

    [DllImport("advapi32.dll")]
    private static extern uint LsaOpenPolicy(IntPtr systemName, ref LSA_OBJECT_ATTRIBUTES attributes, uint access, out IntPtr handle);
    [DllImport("advapi32.dll")]
    private static extern uint LsaEnumerateAccountsWithUserRight(IntPtr handle, ref LSA_UNICODE_STRING right, out IntPtr buffer, out uint count);
    [DllImport("advapi32.dll")]
    private static extern uint LsaRemoveAccountRights(IntPtr handle, byte[] sid, bool allRights, LSA_UNICODE_STRING[] rights, uint count);
    [DllImport("advapi32.dll")]
    private static extern uint LsaFreeMemory(IntPtr buffer);
    [DllImport("advapi32.dll")]
    private static extern uint LsaClose(IntPtr handle);
    [DllImport("advapi32.dll")]
    private static extern uint LsaNtStatusToWinError(uint status);

    private const uint POLICY_VIEW_LOCAL_INFORMATION = 0x00000001;
    private const uint POLICY_LOOKUP_NAMES = 0x00000800;
    private const uint STATUS_NO_MORE_ENTRIES = 0x8000001A;

    private static Exception Fail(string what, uint status)
    {
        uint code = LsaNtStatusToWinError(status);
        return new COMException(what + " winerror " + code, unchecked((int)(0x80070000 | (code & 0xFFFF))));
    }

    private static LSA_UNICODE_STRING MakeString(string value)
    {
        LSA_UNICODE_STRING s = new LSA_UNICODE_STRING();
        s.Buffer = Marshal.StringToHGlobalUni(value);
        s.Length = (ushort)(value.Length * 2);
        s.MaximumLength = (ushort)(value.Length * 2 + 2);
        return s;
    }

    private static IntPtr Open()
    {
        LSA_OBJECT_ATTRIBUTES attributes = new LSA_OBJECT_ATTRIBUTES();
        attributes.Length = Marshal.SizeOf(typeof(LSA_OBJECT_ATTRIBUTES));
        IntPtr handle;
        uint status = LsaOpenPolicy(IntPtr.Zero, ref attributes, POLICY_LOOKUP_NAMES | POLICY_VIEW_LOCAL_INFORMATION, out handle);
        if (status != 0) { throw Fail("LsaOpenPolicy", status); }
        return handle;
    }

    // SID strings holding the right (read only); an empty list when nobody holds it
    public static string[] Holders(string right)
    {
        IntPtr handle = Open();
        LSA_UNICODE_STRING name = MakeString(right);
        try
        {
            IntPtr buffer;
            uint count;
            uint status = LsaEnumerateAccountsWithUserRight(handle, ref name, out buffer, out count);
            if (status == STATUS_NO_MORE_ENTRIES) { return new string[0]; }
            if (status != 0) { throw Fail("LsaEnumerateAccountsWithUserRight", status); }
            List<string> sids = new List<string>();
            try
            {
                for (int i = 0; i < count; i++)
                {
                    IntPtr sidPointer = Marshal.ReadIntPtr(buffer, i * IntPtr.Size);
                    sids.Add(new SecurityIdentifier(sidPointer).Value);
                }
            }
            finally { LsaFreeMemory(buffer); }
            return sids.ToArray();
        }
        finally
        {
            Marshal.FreeHGlobal(name.Buffer);
            LsaClose(handle);
        }
    }

    // Takes one right away from one SID; no other SID or right changes
    public static void Remove(string sidText, string right)
    {
        SecurityIdentifier sid = new SecurityIdentifier(sidText);
        byte[] sidBytes = new byte[sid.BinaryLength];
        sid.GetBinaryForm(sidBytes, 0);
        IntPtr handle = Open();
        LSA_UNICODE_STRING[] rights = new LSA_UNICODE_STRING[] { MakeString(right) };
        try
        {
            uint status = LsaRemoveAccountRights(handle, sidBytes, false, rights, 1);
            if (status != 0) { throw Fail("LsaRemoveAccountRights", status); }
        }
        finally
        {
            Marshal.FreeHGlobal(rights[0].Buffer);
            LsaClose(handle);
        }
    }
}
'@

function Stop-Install([string]$Code) {
    Write-Output $Code
    throw ('STOP ' + $Code)
}

function Assert-PlainDir([string]$Path) {
    # make a missing folder; an existing one must be a plain folder (no junction or link)
    if (Test-Path -LiteralPath $Path) {
        $item = Get-Item -LiteralPath $Path -Force
        if (-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            Stop-Install ('NOT_PLAIN_FOLDER ' + $Path)
        }
    } else {
        New-Item -ItemType Directory -Path $Path | Out-Null
    }
}

function Write-Stop([string]$Path) {
    Assert-PlainDir (Split-Path -Parent $Path)
    if (Test-Path -LiteralPath $Path) { Write-Output ('EXISTS ' + $Path) }
    else { [IO.File]::WriteAllText($Path, '', $Utf8); Write-Output ('STOP_WRITTEN ' + $Path) }
}

function Copy-FromMerge([string]$Rel, [string]$Dest) {
    # byte for byte from git (never the working tree file), then hash check
    Assert-PlainDir (Split-Path -Parent $Dest)
    $showLine = 'git -C "' + $Repo + '" show ' + $MergeCommit + ':' + $Rel + ' > "' + $Dest + '"'
    cmd /c $showLine
    if ($LASTEXITCODE -ne 0) { throw ('git show failed: ' + $Rel) }
    $want = (& git -C $Repo rev-parse ($MergeCommit + ':' + $Rel))
    if ($LASTEXITCODE -ne 0) { throw ('git rev-parse failed: ' + $Rel) }
    $have = (& git hash-object --no-filters $Dest)
    if ($LASTEXITCODE -ne 0) { throw ('git hash-object failed: ' + $Rel) }
    if ($want.Trim() -ne $have.Trim()) { throw ('copy does not match the merge: ' + $Rel) }
}

function Get-Sha([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Write-JsonFile([string]$Path, $Object) {
    [IO.File]::WriteAllText($Path, ($Object | ConvertTo-Json -Depth 6), $Utf8)
}

function Test-TaskExists([string]$Name) {
    return [bool](Get-ScheduledTask -TaskName $Name -ErrorAction SilentlyContinue)
}

function Get-AccountTasks {
    # names of the scheduled tasks whose principal is the Gemini account (the same filter the runner uses)
    return @(Get-ScheduledTask | Where-Object { $_.Principal.UserId -like ('*' + $Account) } |
        ForEach-Object { $_.TaskName } | Sort-Object)
}

function Get-ValueNames([string]$Key) {
    if (-not (Test-Path -LiteralPath $Key)) { return @() }
    return @((Get-Item -LiteralPath $Key).Property | Sort-Object)
}

if ($PlanOnly) {
    Write-Output 'PLAN 1 elevated window, Python copy in bin\py (no ordinary user may write it), Gemini account present'
    Write-Output ('PLAN 2 STOP files: ' + (Join-Path $ShareIn 'STOP') + ' and the queue STOP')
    Write-Output 'PLAN 3 the Gemini account must be signed in (else D2_NOT_SIGNED_IN, nothing else changes)'
    Write-Output ('PLAN 4 ' + $RunnerTask + ' user=' + $Account + ' logon=Interactive runlevel=Limited disabled first')
    Write-Output 'PLAN 5 SeBatchLogonRight: the Gemini account SID only is taken back (read the holders first)'
    Write-Output ('PLAN 6 group ' + $Group + ', bin add only, home, state, share, runner --setup-low')
    Write-Output 'PLAN 6-projects home\.gemini\config\projects\default-cli-project.json made when missing (84 bytes, never overwritten)'
    Write-Output 'PLAN 7 expect.json (tasks, Run, RunOnce, startup names of the Gemini account)'
    Write-Output ('PLAN 8 enable ' + $RunnerTask + ' and ' + $FeederTask + ' (user=owner logon=Interactive runlevel=Limited)')
    Write-Output 'PLAN nothing changed (PlanOnly)'
    exit 0
}

try {
    # 1. elevated window, Python copy, the Gemini account
    $Step = '1-admin'
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principalCheck = New-Object Security.Principal.WindowsPrincipal($identity)
    if (-not $principalCheck.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { Stop-Install 'NOT_ELEVATED' }
    if ($Remove) {
        foreach ($name in $TaskNames) {
            if (Test-TaskExists $name) {
                Stop-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
                Unregister-ScheduledTask -TaskName $name -Confirm:$false
                Write-Output ('REMOVED ' + $name)
            } else {
                Write-Output ('ABSENT ' + $name)
            }
        }
        Write-Stop (Join-Path $ShareIn 'STOP')
        exit 0
    }
    if ($MergeCommit -notmatch '^[0-9a-fA-F]{7,40}$') { Stop-Install 'MERGE_COMMIT_MISSING' }
    if (-not (Test-Path -LiteralPath $PyExe -PathType Leaf) -or -not (Test-Path -LiteralPath $PywExe -PathType Leaf)) {
        Stop-Install 'PY_MISSING'
    }
    $pyItems = @(Get-Item -LiteralPath $PyDir -Force) + @(Get-ChildItem -LiteralPath $PyDir -Recurse -Force)
    foreach ($item in $pyItems) {
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { Stop-Install 'PY_REPARSE_POINT' }
        $itemAcl = Get-Acl -LiteralPath $item.FullName
        if ($TrustedSids -notcontains $itemAcl.GetOwner([Security.Principal.SecurityIdentifier]).Value) {
            Stop-Install 'PY_OWNER'
        }
        foreach ($rule in $itemAcl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])) {
            if ($rule.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow) { continue }
            if ($TrustedSids -contains $rule.IdentityReference.Value) { continue }
            if (([int64]$rule.FileSystemRights -band $WriteMask) -ne 0) { Stop-Install 'PY_WRITABLE' }
        }
    }
    Write-Output ('python items=' + $pyItems.Count + ' check=OK')
    $localUser = Get-LocalUser -Name $Account -ErrorAction SilentlyContinue
    if (-not $localUser) { Stop-Install 'D2_ACCOUNT_MISSING' }
    $AccountSid = $localUser.SID.Value
    $OwnerSid = $identity.User.Value
    if (-not (Test-Path -LiteralPath $SourceAgy -PathType Leaf)) { Stop-Install 'AGY_NOT_FOUND' }

    # 2. both STOP files before anything is registered (nothing runs before the switch-on card)
    $Step = '2-stop'
    Write-Stop (Join-Path $ShareIn 'STOP')
    Write-Stop $QueueStop

    # 3. the Gemini account signed in (its explorer.exe runs); else stop before anything else changes
    $Step = '3-signed-in'
    $signedIn = $false
    foreach ($process in @(Get-CimInstance Win32_Process -Filter "Name='explorer.exe'")) {
        $ownerInfo = Invoke-CimMethod -InputObject $process -MethodName GetOwner
        if ($ownerInfo.User -eq $Account) { $signedIn = $true }
    }
    if (-not $signedIn) { Stop-Install 'D2_NOT_SIGNED_IN' }

    # 4. the runner task, registered disabled first (Interactive: no credential is stored or asked)
    $Step = '4-runner'
    if (Test-TaskExists $RunnerTask) { Write-Output ('EXISTS ' + $RunnerTask) }
    try {
        $runnerUser = $env:COMPUTERNAME + '\' + $Account
        $runnerAction = New-ScheduledTaskAction -Execute $PywExe -Argument ('-I -S "' + $RunnerPath + '"') -WorkingDirectory $StateRoot
        $every = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 5)
        $atLogon = New-ScheduledTaskTrigger -AtLogOn -User $runnerUser
        $runnerSettings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 40) `
            -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -Disable
        $runnerPrincipal = New-ScheduledTaskPrincipal -UserId $runnerUser -LogonType Interactive -RunLevel Limited
        Register-ScheduledTask -TaskName $RunnerTask -Action $runnerAction -Trigger @($every, $atLogon) `
            -Settings $runnerSettings -Principal $runnerPrincipal -Force | Out-Null
    } catch {
        $message = ($_.Exception.Message -replace '[\r\n]+', ' ').Trim()
        Write-Output ('REGISTER_FAILED step=' + $Step + ' hr=0x' + ('{0:X8}' -f $_.Exception.HResult) + ' ' + $message)
        exit 1
    }

    # 5. batch logon right: only the Gemini account SID is taken back (given by d2box3, no longer needed)
    $Step = '5-batchright'
    Add-Type -TypeDefinition $LsaSource
    if ([GeminiD2LsaRevoke]::Holders('SeBatchLogonRight') -contains $AccountSid) {
        [GeminiD2LsaRevoke]::Remove($AccountSid, 'SeBatchLogonRight')
        if ([GeminiD2LsaRevoke]::Holders('SeBatchLogonRight') -contains $AccountSid) { Stop-Install 'BATCH_RIGHT_STILL_PRESENT' }
        Write-Output 'BATCH_RIGHT=removed'
    } else {
        Write-Output 'BATCH_RIGHT=absent'
    }

    # 6. group, bin (add only), dedicated home, state, share folders, Low labels
    $Step = '6-group'
    if (Get-LocalGroup -Name $Group -ErrorAction SilentlyContinue) { Write-Output ('EXISTS ' + $Group) }
    else { New-LocalGroup -Name $Group -Description 'Gemini dedicated account (gemini-d2)' | Out-Null }
    $members = @(Get-LocalGroupMember -Group $Group | ForEach-Object { $_.SID.Value })
    # Judge R1: a logon that is already open does not get a group added now; the Gemini account was signed in at
    # step 3, so a new membership needs one sign-out and sign-in of that account before --login
    $relogonNeeded = $false
    if ($members -notcontains $AccountSid) {
        Add-LocalGroupMember -Group $Group -Member $AccountSid
        $relogonNeeded = $true
    }
    $GroupSid = (Get-LocalGroup -Name $Group).SID.Value

    $Step = '6-bin'
    Assert-PlainDir $BinRoot
    icacls $BinRoot /grant ('*' + $GroupSid + ':(OI)(CI)RX') ('*' + $OwnerSid + ':(OI)(CI)RX') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'bin ACL failed' }
    # gemini-d2fix R7: the bin root (inherited rules included) gives no write right outside the trusted SIDs; the
    # same Get-Acl rule as the python check above, read only (nothing removed). The runner task stays disabled.
    $binAcl = Get-Acl -LiteralPath $BinRoot
    foreach ($rule in $binAcl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])) {
        if ($rule.AccessControlType -ne [Security.AccessControl.AccessControlType]::Allow) { continue }
        if ($TrustedSids -contains $rule.IdentityReference.Value) { continue }
        if (([int64]$rule.FileSystemRights -band $WriteMask) -ne 0) { Stop-Install 'BIN_WRITABLE' }
    }
    Write-Output 'bin-acl check=OK'
    $installed = [ordered]@{}
    foreach ($rel in $AppFiles) {
        $dest = Join-Path $AppRoot ($rel -replace '/', '\')
        Copy-FromMerge $rel $dest
        $installed[('app/' + $rel)] = Get-Sha $dest
    }
    $boxUserDest = Join-Path $AppRoot ($BoxUserRel -replace '/', '\')
    Copy-FromMerge $BoxUserRel $boxUserDest
    Copy-Item -LiteralPath $SourceAgy -Destination $BinAgy -Force
    $agySha = Get-Sha $BinAgy
    # Judge R3: the manifest table is Korean UTF-8; read git's output as strict UTF-8, not the console code page
    $savedEncoding = [Console]::OutputEncoding
    try {
        [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false, $true)
        $manifestText = (& git -C $Repo show ($MergeCommit + ':' + $ManifestDoc)) -join "`n"
        $manifestExit = $LASTEXITCODE
    } finally {
        [Console]::OutputEncoding = $savedEncoding
    }
    if ($manifestExit -ne 0) { throw 'manifest read failed' }
    $manifestRows = [ordered]@{}
    $inList = $false
    foreach ($line in ($manifestText -split "`n")) {
        if ($line.StartsWith('## ')) { $inList = $line.StartsWith('## ' + [string][char]0xBA85 + [string][char]0xB2E8); continue }
        if ($inList -and $line.Trim() -match '^\| *[0-9]+ *\| *([A-Za-z0-9_.-]+\.py) *\| *([0-9a-f]{64}) *\| *[0-9]+ *\|$') {
            $manifestRows[$Matches[1]] = $Matches[2]
        }
    }
    if ($manifestRows.Count -ne $ManifestRowCount) { Stop-Install ('MANIFEST_ROWS found=' + $manifestRows.Count + ' expected=' + $ManifestRowCount) }
    Write-JsonFile (Join-Path $BinRoot 'manifest-sha.json') ([ordered]@{ schema = 'gemini-d2-manifest-sha-1'; files = $manifestRows })
    # real-name words of the window owner (file only: never printed or logged)
    $words = New-Object System.Collections.Generic.List[string]
    $words.Add($env:USERNAME)
    $ownerLocal = Get-LocalUser -SID $OwnerSid -ErrorAction SilentlyContinue
    if ($ownerLocal -and $ownerLocal.FullName) {
        $words.Add($ownerLocal.FullName)
        foreach ($part in ($ownerLocal.FullName -split '\s+')) { if ($part.Length -ge 2) { $words.Add($part) } }
    }
    Write-JsonFile (Join-Path $BinRoot 'realname.json') ([ordered]@{ schema = 'gemini-d2-realname-1'; words = @($words | Select-Object -Unique); private_root = $Repo })
    Write-JsonFile (Join-Path $BinRoot 'install.json') ([ordered]@{
        schema = 'gemini-d2-install-1'; merge_commit = $MergeCommit; installed_kst = ((Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + ' KST')
        account_sid = $AccountSid; agy_sha256 = $agySha; files = $installed; group_sid = $GroupSid })

    $Step = '6-home'
    Assert-PlainDir $HomeRoot
    foreach ($sub in @('home', 'jobs', 'tmp', 'bin', 'home\.gemini', 'home\.gemini\config')) { Assert-PlainDir (Join-Path $HomeRoot $sub) }
    icacls $HomeRoot /inheritance:r /grant:r ('*' + $SidAdmins + ':(OI)(CI)F') ('*' + $SidSystem + ':(OI)(CI)F') ('*' + $GroupSid + ':(OI)(CI)M') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'home ACL failed' }
    icacls $HomeRoot /setowner ('*' + $SidAdmins) | Out-Null
    [IO.File]::WriteAllText((Join-Path $HomeRoot 'secret-paths.txt'), ("# gemini-d2: kept from the Low child`r`n" + (Join-Path $BinRoot 'realname.json') + "`r`n"), $Utf8)

    $Step = '6-state'
    Assert-PlainDir $StateRoot
    icacls $StateRoot /inheritance:r /grant:r ('*' + $SidAdmins + ':(OI)(CI)F') ('*' + $SidSystem + ':(OI)(CI)F') ('*' + $AccountSid + ':(OI)(CI)M') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'state ACL failed' }

    $Step = '6-share'
    Assert-PlainDir $ShareRoot
    Assert-PlainDir $ShareIn
    Assert-PlainDir $ShareOut
    icacls $ShareIn /inheritance:r /grant:r ('*' + $SidAdmins + ':(OI)(CI)F') ('*' + $SidSystem + ':(OI)(CI)F') ('*' + $OwnerSid + ':(OI)(CI)M') ('*' + $GroupSid + ':(OI)(CI)RX') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'share in ACL failed' }
    icacls $ShareOut /inheritance:r /grant:r ('*' + $SidAdmins + ':(OI)(CI)F') ('*' + $SidSystem + ':(OI)(CI)F') ('*' + $GroupSid + ':(OI)(CI)M') ('*' + $OwnerSid + ':(OI)(CI)RX') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'share out ACL failed' }

    $Step = '6-setup-low'
    & $PyExe -I -S $RunnerPath --setup-low
    if ($LASTEXITCODE -ne 0) { throw ('runner --setup-low exit ' + $LASTEXITCODE) }

    # 6-projects (gemini-d2hold H4): without this file the Low child cannot make it and every job ends AGY_ERROR.
    # Made only when missing, opened with CreateNew (no path that writes through a link); inherited ACL, no label.
    $Step = '6-projects'
    $projectsDir = Join-Path $HomeRoot 'home\.gemini\config\projects'
    Assert-PlainDir $projectsDir
    $projectsFile = Join-Path $projectsDir 'default-cli-project.json'
    $projectsSha = '66C15B284796CA599D42B844C2870FA40ABD8D41BE2422B30B372B198C8D135D'
    # Get-Item, not Test-Path: Test-Path reports a broken link as missing
    $projectsItem = Get-Item -LiteralPath $projectsFile -Force -ErrorAction SilentlyContinue
    if ($projectsItem) {
        if ($projectsItem.PSIsContainer -or ($projectsItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            Stop-Install 'PROJECTS_FILE_BAD'
        }
        if ((Get-FileHash -LiteralPath $projectsFile -Algorithm SHA256).Hash -eq $projectsSha) {
            Write-Output 'PROJECTS_FILE OK'
        } else {
            Write-Output 'PROJECTS_FILE_KEPT'
        }
    } else {
        $projectsText = "{`n  `"id`": `"default-cli-project`",`n  `"name`": `"CLI Project`",`n  `"projectResources`": {}`n}"
        $projectsBytes = $Utf8.GetBytes($projectsText)
        $stream = [IO.File]::Open($projectsFile, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
        try { $stream.Write($projectsBytes, 0, $projectsBytes.Length) } finally { $stream.Dispose() }
        if ((Get-FileHash -LiteralPath $projectsFile -Algorithm SHA256).Hash -ne $projectsSha) {
            Stop-Install 'PROJECTS_FILE_BAD'
        }
        Write-Output 'PROJECTS_FILE OK'
    }

    # 7. expect.json: what the Gemini account has now (tasks, Run, RunOnce, startup names)
    $Step = '7-expect'
    $hive = 'Registry::HKEY_USERS\' + $AccountSid + '\Software\Microsoft\Windows\CurrentVersion'
    if (-not (Test-Path -LiteralPath ('Registry::HKEY_USERS\' + $AccountSid))) { Stop-Install 'D2_NOT_SIGNED_IN' }
    $profilePath = (Get-CimInstance Win32_UserProfile -Filter ("SID='" + $AccountSid + "'")).LocalPath
    $startupDir = Join-Path $profilePath 'AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup'
    $startup = @()
    # plain [string] names: the provider-decorated strings that a name-only listing returns carry PSPath and other
    # note properties into ConvertTo-Json (expect.json grew to 3.9 MB) - gemini-d2fix2 G1
    if (Test-Path -LiteralPath $startupDir) { $startup = @(Get-ChildItem -LiteralPath $startupDir -Force | ForEach-Object { [string]$_.Name } | Sort-Object) }
    $expectPath = Join-Path $BinRoot 'expect.json'
    Write-JsonFile $expectPath ([ordered]@{
        schema = 'gemini-d2-expect-1'; made_kst = ((Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + ' KST')
        tasks = @(Get-AccountTasks | Where-Object { $TransientOk -notcontains $_ }); run = @(Get-ValueNames ($hive + '\Run'))
        runonce = @(Get-ValueNames ($hive + '\RunOnce')); startup = $startup; transient_ok = $TransientOk })
    # self-check right after the write (gemini-d2fix2 G2); any failure stops before 8-enable (runner task stays disabled).
    # 65536 is the runner's JOB_FILE_MAX_BYTES (gemini_d2_common.py): a larger file is read as missing.
    # The size is checked before parsing: Windows PowerShell 5.1 ConvertFrom-Json throws on text over about 2 MB.
    $ExpectMaxBytes = 65536
    $expectBytes = (Get-Item -LiteralPath $expectPath).Length
    if ($expectBytes -gt $ExpectMaxBytes) { Stop-Install 'EXPECT_BAD' }
    $expectObj = $null
    try {
        $expectObj = [IO.File]::ReadAllText($expectPath, $Utf8) | ConvertFrom-Json
    } catch {
        $expectObj = $null
    }
    if ($null -eq $expectObj) { Stop-Install 'EXPECT_BAD' }
    if ($expectObj.schema -ne 'gemini-d2-expect-1') { Stop-Install 'EXPECT_BAD' }
    # ask each property directly: wrapping in @() or piping would make a single string or null look like an array
    if (-not ($expectObj.tasks -is [array])) { Stop-Install 'EXPECT_BAD' }
    if (-not ($expectObj.run -is [array])) { Stop-Install 'EXPECT_BAD' }
    if (-not ($expectObj.runonce -is [array])) { Stop-Install 'EXPECT_BAD' }
    if (-not ($expectObj.startup -is [array])) { Stop-Install 'EXPECT_BAD' }
    if (-not ($expectObj.transient_ok -is [array])) { Stop-Install 'EXPECT_BAD' }
    foreach ($field in @('tasks', 'run', 'runonce', 'startup', 'transient_ok')) {
        foreach ($element in $expectObj.$field) {
            if (-not ($element -is [string])) { Stop-Install 'EXPECT_BAD' }
        }
    }
    Write-Output ('expect.json bytes=' + $expectBytes + ' tasks=' + $expectObj.tasks.Count + ' run=' + $expectObj.run.Count +
        ' runonce=' + $expectObj.runonce.Count + ' startup=' + $expectObj.startup.Count)

    # 8. both tasks enabled (the STOP files keep them idle until the switch-on card)
    $Step = '8-enable'
    if (Test-TaskExists $FeederTask) { Write-Output ('EXISTS ' + $FeederTask) }
    $pyOwner = (Get-Command python.exe -ErrorAction Stop).Source
    $pywOwner = Join-Path (Split-Path -Parent $pyOwner) 'pythonw.exe'
    if (-not (Test-Path -LiteralPath $pywOwner -PathType Leaf)) { $pywOwner = $pyOwner }
    $feederAction = New-ScheduledTaskAction -Execute $pywOwner -Argument ('-I "' + $FeederPath + '"') -WorkingDirectory $Repo
    $feederTrigger = New-ScheduledTaskTrigger -Once -At (Get-Date).Date -RepetitionInterval (New-TimeSpan -Minutes 5)
    $feederSettings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -StartWhenAvailable
    $feederPrincipal = New-ScheduledTaskPrincipal -UserId $identity.Name -LogonType Interactive -RunLevel Limited
    Register-ScheduledTask -TaskName $FeederTask -Action $feederAction -Trigger $feederTrigger -Settings $feederSettings `
        -Principal $feederPrincipal -Force | Out-Null
    Enable-ScheduledTask -TaskName $RunnerTask | Out-Null

    foreach ($key in $installed.Keys) { Write-Output ('FILE ' + $key + ' sha256=' + $installed[$key]) }
    Write-Output ('FILE agy.exe sha256=' + $agySha)
    Write-Output ('TASK ' + $RunnerTask + ' user=' + $Account + ' logon=Interactive runlevel=Limited state=' + (Get-ScheduledTask -TaskName $RunnerTask).State)
    Write-Output ('TASK ' + $FeederTask + ' user=owner logon=Interactive runlevel=Limited state=' + (Get-ScheduledTask -TaskName $FeederTask).State)
    Write-Output ('ACL bin=added group RX and owner RX | home=Administrators,SYSTEM F + ' + $Group + ' M | state=Administrators,SYSTEM F + ' + $Account + ' M | in=owner M + group RX | out=group M + owner RX')
    Write-Output 'LIMITS not written (switch-on card)'
    if ($relogonNeeded) {
        Write-Output ('RELOGON_NEEDED ' + $Account)
        Write-Output ('NEXT: sign ' + $Account + ' out, sign in as ' + $Account + ' again, in a normal PowerShell window run: ' + $PyExe + ' -I -S ' + $RunnerPath + ' --login, then switch user back')
    } else {
        Write-Output ('NEXT: signed in as ' + $Account + ' (signed out and in again once since it joined ' + $Group + '), in a normal PowerShell window run: ' + $PyExe + ' -I -S ' + $RunnerPath + ' --login, then switch user back')
    }
} catch {
    $message = ($_.Exception.Message -replace '[\r\n]+', ' ').Trim()
    if (-not $message.StartsWith('STOP ')) {
        Write-Output ('REGISTER_FAILED step=' + $Step + ' hr=0x' + ('{0:X8}' -f $_.Exception.HResult) + ' ' + $message)
    }
    exit 1
}
exit 0
