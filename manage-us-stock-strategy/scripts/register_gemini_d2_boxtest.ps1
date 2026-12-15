# gemini-d2box3: one-time compute box self test, admin half (prepare only). The Gemini account runs the test itself.
# Run once in an elevated PowerShell window by the owner, after the merge:
#   .\manage-us-stock-strategy\scripts\register_gemini_d2_boxtest.ps1 -MergeCommit <merge commit> -PythonHome <folder>
# Steps: admin check -> safe roots -> byte copy of the merged module and the user script (git show via cmd, hash
# check) -> bin ACL and Python copy (ALL APPLICATION PACKAGES read only on bin\py) -> boxtest folder ACL -> labelled
# denied read targets (one file per label that this elevated window can read one byte of) -> batch logon right for
# the Gemini account SID only (stop when a deny entry covers it) -> argument file in bin (the Gemini account reads it
# only) -> NEXT line with the one command the owner runs in a normal PowerShell window signed in as the Gemini account.
# It registers no task (the Gemini account registers its own task without a stored credential) and changes no other
# right or account. Any failed step stops and prints the step and what failed.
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
$UserCopy = Join-Path $AppDir 'gemini_d2_boxtest_user.ps1'
$PyDir = Join-Path $BinRoot 'py'
$PyExe = Join-Path $PyDir 'python.exe'
$RelPath = 'manage-us-stock-strategy/scripts/gemini_d2_box.py'
$UserRelPath = 'manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1'
$ArgsFile = Join-Path $BinRoot 'boxtest-args.json'
$ResultName = 'gemini-d2-boxtest-result.json'
$Repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$Failed = $false
$Step = '1-admin'

$LsaSource = @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Security.Principal;

public static class GeminiD2Lsa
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
    private static extern uint LsaAddAccountRights(IntPtr handle, byte[] sid, LSA_UNICODE_STRING[] rights, uint count);
    [DllImport("advapi32.dll")]
    private static extern uint LsaFreeMemory(IntPtr buffer);
    [DllImport("advapi32.dll")]
    private static extern uint LsaClose(IntPtr handle);
    [DllImport("advapi32.dll")]
    private static extern uint LsaNtStatusToWinError(uint status);

    private const uint POLICY_VIEW_LOCAL_INFORMATION = 0x00000001;
    private const uint POLICY_CREATE_ACCOUNT = 0x00000010;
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
        uint status = LsaOpenPolicy(IntPtr.Zero, ref attributes,
            POLICY_LOOKUP_NAMES | POLICY_CREATE_ACCOUNT | POLICY_VIEW_LOCAL_INFORMATION, out handle);
        if (status != 0) { throw Fail("LsaOpenPolicy", status); }
        return handle;
    }

    // SID strings holding the right; an empty list when nobody holds it (STATUS_NO_MORE_ENTRIES)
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

    // Adds one right to one SID; nothing else changes
    public static void Grant(string sidText, string right)
    {
        SecurityIdentifier sid = new SecurityIdentifier(sidText);
        byte[] sidBytes = new byte[sid.BinaryLength];
        sid.GetBinaryForm(sidBytes, 0);
        IntPtr handle = Open();
        LSA_UNICODE_STRING[] rights = new LSA_UNICODE_STRING[] { MakeString(right) };
        try
        {
            uint status = LsaAddAccountRights(handle, sidBytes, rights, 1);
            if (status != 0) { throw Fail("LsaAddAccountRights", status); }
        }
        finally
        {
            Marshal.FreeHGlobal(rights[0].Buffer);
            LsaClose(handle);
        }
    }
}
'@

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

function Copy-FromMerge([string]$Rel, [string]$Dest) {
    # byte for byte from git (never the working tree file), then hash check
    $showLine = 'git -C "' + $Repo + '" show ' + $MergeCommit + ':' + $Rel + ' > "' + $Dest + '"'
    cmd /c $showLine
    if ($LASTEXITCODE -ne 0) { throw ('git show failed: ' + $Rel) }
    $want = (& git -C $Repo rev-parse ($MergeCommit + ':' + $Rel))
    if ($LASTEXITCODE -ne 0) { throw ('git rev-parse failed: ' + $Rel) }
    $have = (& git hash-object --no-filters $Dest)
    if ($LASTEXITCODE -ne 0) { throw ('git hash-object failed: ' + $Rel) }
    if ($want.Trim() -ne $have.Trim()) { throw ('copy does not match the merge: ' + $Rel) }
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
    $Step = '1-admin'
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
    # an argument file left by a run that stopped part way is removed (written again in step 7)
    if (Test-Path -LiteralPath $ArgsFile) { Remove-Item -LiteralPath $ArgsFile -Force }

    # 2. roots: plain folders owned by Administrators or SYSTEM, else stop
    $Step = '2-roots'
    Assert-SafeRoot $BinRoot
    Assert-SafeRoot $StateRoot

    # 3. the merged module and the user script, byte for byte from git, then hash check
    $Step = '3-copy'
    New-Item -ItemType Directory -Force -Path $AppDir | Out-Null
    Copy-FromMerge $RelPath $BinCopy
    Copy-FromMerge $UserRelPath $UserCopy

    # 4. bin: inheritance cut, Administrators and SYSTEM full, Users read and execute; Python copy
    $Step = '4-bin'
    icacls $BinRoot /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-545:(OI)(CI)RX' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'bin ACL failed' }
    robocopy $PythonHome $PyDir /MIR /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw 'python copy failed' }
    icacls $PyDir /grant '*S-1-15-2-1:(OI)(CI)RX' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'py read grant failed' }

    # 5. boxtest: inheritance cut, Administrators and SYSTEM full, the Gemini account modify
    $Step = '5-boxtest'
    if (-not (Test-Path -LiteralPath $TestRoot)) { New-Item -ItemType Directory -Path $TestRoot | Out-Null }
    $testItem = Get-Item -LiteralPath $TestRoot -Force
    if ($testItem.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'boxtest is a junction or link' }
    icacls $TestRoot /inheritance:r /grant:r '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' ($Account + ':(OI)(CI)M') | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'boxtest ACL failed' }

    # 6. labelled denied read targets: one file per label that this window reads one byte of (none of them may be
    #    readable by the Gemini account). Required labels: token brain z6work z6room z6backup repo owner; if present:
    #    npki kiwoom. A label without a file prints ABSENT and is not passed on. The token target is the one exact
    #    file (only its path is passed on; this window reads one byte of it and nothing more).
    $Step = '6-targets'
    $deny = New-Object System.Collections.Generic.List[string]
    $absent = New-Object System.Collections.Generic.List[string]
    $Required = @('token', 'brain', 'z6work', 'z6room', 'z6backup', 'repo', 'owner')
    $home2 = 'C:\gemini-work\home'
    $tokenFile = 'C:\gemini-work\home\.gemini\antigravity-cli\antigravity-oauth-token'
    $tokenPick = $null
    if (Test-ReadOne $tokenFile) { $tokenPick = $tokenFile }
    Add-Target $deny $absent 'token' $tokenPick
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
    # kiwoom candidates: Program Files folders named *Kiwoom* or *OpenAPI*, C:\OpenAPI, and C:\Kiwoom* folders
    $kiwoomDirs = New-Object System.Collections.Generic.List[string]
    foreach ($programs in @('C:\Program Files', 'C:\Program Files (x86)')) {
        if (-not (Test-Path -LiteralPath $programs -PathType Container)) { continue }
        Get-ChildItem -LiteralPath $programs -Directory -Force -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -like '*Kiwoom*' -or $_.Name -like '*OpenAPI*' } |
            ForEach-Object { $kiwoomDirs.Add($_.FullName) }
    }
    $kiwoomDirs.Add('C:\OpenAPI')
    Get-ChildItem -LiteralPath 'C:\' -Directory -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like 'Kiwoom*' } |
        ForEach-Object { $kiwoomDirs.Add($_.FullName) }
    $kiwoomFile = $null
    foreach ($kiwoomDir in $kiwoomDirs) {
        if (-not $kiwoomFile) { $kiwoomFile = Find-ReadableFile $kiwoomDir $true '' '' }
    }
    Add-Target $deny $absent 'kiwoom' $kiwoomFile

    # 6b. batch logon right: the Gemini account SID, its local groups and the fixed everyone / authenticated users /
    #     users / local account SIDs. A deny entry for any of them stops here (BATCH_DENIED, nothing granted, no
    #     argument file). An allow entry for any of them is kept as it is. Else the right goes to the Gemini account
    #     SID only (never a group or another account) and is read back.
    $Step = '6b-batchright'
    Add-Type -TypeDefinition $LsaSource -Language CSharp
    $AccountSid = (New-Object Security.Principal.NTAccount($Account)).Translate([Security.Principal.SecurityIdentifier]).Value
    $sidSet = New-Object System.Collections.Generic.List[string]
    $sidSet.Add($AccountSid)
    foreach ($group in @(Get-LocalGroup)) {
        try {
            $members = @(Get-LocalGroupMember -Group $group -ErrorAction Stop)
            if ($members | Where-Object { $_.SID -and $_.SID.Value -eq $AccountSid }) { $sidSet.Add($group.SID.Value) }
        } catch {
            continue
        }
    }
    foreach ($fixedSid in @('S-1-1-0', 'S-1-5-11', 'S-1-5-32-545', 'S-1-5-113')) { $sidSet.Add($fixedSid) }
    $denyHolders = @([GeminiD2Lsa]::Holders('SeDenyBatchLogonRight'))
    if (@($sidSet | Where-Object { $denyHolders -contains $_ }).Count -gt 0) { throw 'BATCH_DENIED' }
    $allowHolders = @([GeminiD2Lsa]::Holders('SeBatchLogonRight'))
    if (@($sidSet | Where-Object { $allowHolders -contains $_ }).Count -gt 0) {
        Write-Output 'BATCH_RIGHT=present'
    } else {
        [GeminiD2Lsa]::Grant($AccountSid, 'SeBatchLogonRight')
        $allowHolders = @([GeminiD2Lsa]::Holders('SeBatchLogonRight'))
        if ($allowHolders -notcontains $AccountSid) { throw 'batch logon right not found after the grant' }
        Write-Output 'BATCH_RIGHT=granted'
    }

    # 7. argument file in bin (UTF-8 without BOM; the bin ACL lets the Gemini account read it only)
    $Step = '7-args'
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $argData = [ordered]@{
        schema       = 'gemini-d2-boxtest-args-1'
        merge_commit = $MergeCommit
        python       = $PyExe
        module       = $BinCopy
        out_dir      = (Join-Path $TestRoot $stamp)
        agy          = $AgyPath
        expect_user  = $Account
        deny_read    = $deny.ToArray()
        required     = $Required
        result_name  = $ResultName
    }
    if (Test-Path -LiteralPath $ArgsFile) { Remove-Item -LiteralPath $ArgsFile -Force }
    $json = ConvertTo-Json -InputObject $argData -Depth 3
    [IO.File]::WriteAllText($ArgsFile, $json, (New-Object Text.UTF8Encoding($false)))
    Write-Output 'NEXT: sign in as Donghan2, open PowerShell (not elevated), run:'
    Write-Output ('powershell -NoProfile -ExecutionPolicy Bypass -File ' + $UserCopy)
} catch {
    $Failed = $true
    $message = $_.Exception.Message
    if ($message -eq 'AGY_NOT_FOUND') { Write-Output 'AGY_NOT_FOUND' }
    elseif ($message -eq 'BATCH_DENIED') { Write-Output 'BATCH_DENIED' }
    else { Write-Output ('FAILED step=' + $Step + ' hr=0x' + ('{0:X8}' -f $_.Exception.HResult) + ' ' + $message) }
} finally {
    if (Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    }
}
if ($Failed) { exit 1 }
exit 0
