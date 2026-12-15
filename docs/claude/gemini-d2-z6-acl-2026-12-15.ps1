# One-time (Z6): deny the Gemini account (Donghan2) read on the old text-window worker's agy home and on the room and
# backup folders, which its self-test showed it can read. Run once in an elevated PowerShell window by the owner.
# Approval: decision card 2026-12-15 20:22:51 KST (cmsg_0137MRzn9nuDvvQmVxm6WeX9Pqsqw2eXCwrQQPn87aq3Nn, proposal
# gemini-d2box4-1215, option 0); record docs/claude/gemini-d2box4-proposal-2026-12-15.md.
# Adds one deny-read entry for the Donghan2 SID on each target (inherited below a folder); nothing else changes.
# C:\gemini-work\bin is left readable (the self-test starts agy from there as the account). Each target ACL is saved
# first under C:\gemini-d2-state\z6-acl-backup-<time>. Undo per target: icacls <target> /remove:d *<SID>.
# ASCII only (Windows PowerShell 5.1). Reads no file content.
$ErrorActionPreference = 'Stop'
try {
    $p = New-Object Security.Principal.WindowsPrincipal([Security.Principal.WindowsIdentity]::GetCurrent())
    if (-not $p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'not elevated' }
    $sid = (New-Object Security.Principal.NTAccount('Donghan2')).Translate([Security.Principal.SecurityIdentifier]).Value
    $targets = New-Object System.Collections.Generic.List[string]
    $targets.Add('C:\gemini-work\home')
    if (Test-Path -LiteralPath 'C:\gemini-work' -PathType Container) {
        Get-ChildItem -LiteralPath 'C:\gemini-work' -Force | Where-Object { $_.Name -ne 'bin' -and $_.Name -ne 'home' } |
            ForEach-Object { $targets.Add($_.FullName) }
    }
    $targets.Add('C:\gemini-room')
    $targets.Add('C:\GeminiSetupBackup-20261215')
    $backup = 'C:\gemini-d2-state\z6-acl-backup-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
    New-Item -ItemType Directory -Path $backup | Out-Null
    $n = 0
    foreach ($t in $targets) {
        if (-not (Test-Path -LiteralPath $t)) { Write-Output ('SKIP missing ' + $t); continue }
        $item = Get-Item -LiteralPath $t -Force
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw ('junction or link: ' + $t) }
        $n++
        icacls $t /save (Join-Path $backup ('acl-' + $n + '.txt')) /C | Out-Null
        if ($LASTEXITCODE -ne 0) { throw ('ACL save failed: ' + $t) }
        if ($item.PSIsContainer) { $spec = '*' + $sid + ':(OI)(CI)(R)' } else { $spec = '*' + $sid + ':(R)' }
        icacls $t /deny $spec | Out-Null
        if ($LASTEXITCODE -ne 0) { throw ('deny failed: ' + $t) }
        Write-Output ('DENY_READ ' + $t)
    }
    Write-Output ('BACKUP ' + $backup)
    Write-Output ('UNDO icacls <target> /remove:d *' + $sid)
    Write-Output 'Z6_ACL_DONE'
} catch {
    Write-Output ('Z6_ACL_FAILED ' + $_.Exception.Message)
    exit 1
}
