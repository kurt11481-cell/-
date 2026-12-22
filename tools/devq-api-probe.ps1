# devq-api-probe.ps1 - one probe before the Builder API route is switched on (devq-bapi).
#
# Usage (Windows PowerShell, main checkout, run by the user once):  .\tools\devq-api-probe.ps1
#
# It starts tools\dev_pipeline\sdk_agent.py --role probe once, which calls the SDK twice with the Builder's own options
# (acceptEdits, project settings and hooks, strict MCP, no permission prompts), Sonnet and low effort, 1 USD in all:
#   call A (0.60 USD, 8 turns): its own worktree devq-probe-<time>, the Bash, PowerShell and Write tools. Each shell
#     runs one test command, and Write creates one file inside the worktree:
#     python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"
#   call B (0.40 USD, 5 turns): in that worktree without --worktree, the Write tool only. It creates one file inside
#     the worktree and tries one outside it (workspace\outputs\dev-runs), which must be denied.
# The verdict comes from the SDK tool results, the files on disk and the search for the key value, never from the
# model's text. Output: the result file path and one line PROBE PASS | PROBE INCONCLUSIVE | PROBE FAIL
# tool=<Bash|PowerShell|Write|WriteOutside|KeyValue> (or PROBE NOT_RUN reason=<why>).
# The probe ignores the switch files but keeps the shared limits: devpipe probe-gate checks the off file, today's
# closure, the key, the SDK and the 31-day window, and the ledger gets reserve and actual lines (role probe, id
# devq-api-probe, attempt 0). The worktree and the files it makes are left for the user to remove.
# The dev-queue key is read from the user scope here only and goes into the sdk_agent child's ProcessStartInfo
# only (never $env: or a cmd set line). This script never commits, merges, publishes or touches orders.
# ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less scripts as the ANSI code page.

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'

# No API key stays in this process, so nothing it starts except the sdk_agent child inherits one.
foreach ($keyName in @('INVESTV2_DEVQ_API_KEY', 'INVESTV2_ANTHROPIC_API_KEY', 'ANTHROPIC_API_KEY')) {
    [Environment]::SetEnvironmentVariable($keyName, $null, 'Process')
}

$ProbeTimeoutMinutes = 20
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$devpipe = Join-Path $PSScriptRoot 'dev_pipeline\devpipe.py'
$sdkAgent = Join-Path $PSScriptRoot 'dev_pipeline\sdk_agent.py'
$runsRoot = Join-Path $repo 'workspace\outputs\dev-runs'
$cmdExe = $env:ComSpec
if ([string]::IsNullOrWhiteSpace($cmdExe)) { $cmdExe = Join-Path $env:SystemRoot 'System32\cmd.exe' }
$stamp = [DateTimeOffset]::UtcNow.ToOffset([TimeSpan]::FromHours(9)).ToString('yyyyMMdd-HHmmss', [System.Globalization.CultureInfo]::InvariantCulture)
$outPath = Join-Path $runsRoot ('_api-probe-' + $stamp + '.json')
$logBase = Join-Path $runsRoot ('_api-probe-' + $stamp)

function Find-Python {
    # Same lookup as tools\dev-run.ps1 (and manage-us-stock-strategy\scripts\run_auto_core.ps1).
    $candidates = @((Join-Path $repo '.venv\Scripts\python.exe'), (Join-Path $repo 'venv\Scripts\python.exe'))
    $found = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if ([string]::IsNullOrWhiteSpace($found)) {
        $command = Get-Command python.exe -ErrorAction SilentlyContinue
        if ($null -eq $command) { $command = Get-Command python -ErrorAction SilentlyContinue }
        if ($null -ne $command) { $found = $command.Source }
    }
    return $found
}

function Find-Claude {
    # The same claude the dev pipeline uses: devpipe init-run records shutil.which("claude") from PATH.
    $command = Get-Command claude.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($null -eq $command) { $command = Get-Command claude -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1 }
    if ($null -eq $command) { return '' }
    return $command.Source
}

function Stop-ProcessTree([int]$ProcessId) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $cmdExe
    $psi.Arguments = '/d /s /c "taskkill /PID ' + $ProcessId + ' /T /F > NUL 2>&1"'
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $killer = [System.Diagnostics.Process]::Start($psi)
    [void]$killer.WaitForExit(60000)
}

# Starts one cmd.exe command line (redirections inside it keep the bytes). ExtraEnv: variables for this one child
# only, never this process.
function Start-Captured([string]$CommandLine, [hashtable]$ExtraEnv = $null) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $cmdExe
    $psi.Arguments = '/d /s /c "' + $CommandLine + '"'
    $psi.WorkingDirectory = $repo
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    if ($null -ne $ExtraEnv) {
        foreach ($name in @($ExtraEnv.Keys)) {
            if (-not [string]::IsNullOrEmpty([string]$ExtraEnv[$name])) { $psi.EnvironmentVariables[[string]$name] = [string]$ExtraEnv[$name] }
        }
    }
    return [System.Diagnostics.Process]::Start($psi)
}

function Wait-Captured([System.Diagnostics.Process]$Process, [int]$TimeoutSeconds) {
    if (-not $Process.WaitForExit($TimeoutSeconds * 1000)) {
        Stop-ProcessTree -ProcessId $Process.Id
        [void]$Process.WaitForExit(60000)
        return $null
    }
    $Process.WaitForExit()
    return $Process.ExitCode
}

function Read-FirstLine([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return '' }
    $lines = @([System.IO.File]::ReadAllLines($Path))
    if ($lines.Count -gt 0) { return [string]$lines[0] }
    return ''
}

# One devpipe subcommand; returns its first output line.
function Invoke-Devpipe([string]$Tag, [string[]]$Arguments) {
    $base = $logBase + '.' + $Tag
    $quoted = ($Arguments | ForEach-Object { '"' + $_ + '"' }) -join ' '
    $command = '"' + $python + '" "' + $devpipe + '" ' + $quoted + ' < NUL > "' + $base + '.out" 2> "' + $base + '.err"'
    $proc = Start-Captured -CommandLine $command
    $code = Wait-Captured -Process $proc -TimeoutSeconds 300
    return [pscustomobject]@{ Code = $code; Line = (Read-FirstLine ($base + '.out')) }
}

$python = Find-Python
if ([string]::IsNullOrWhiteSpace($python) -or -not (Test-Path -LiteralPath $python -PathType Leaf)) {
    Write-Output 'PROBE NOT_RUN reason=python_not_found'
    exit 2
}
$claude = Find-Claude
if ([string]::IsNullOrWhiteSpace($claude) -or -not (Test-Path -LiteralPath $claude -PathType Leaf)) {
    Write-Output 'PROBE NOT_RUN reason=claude_not_found'
    exit 2
}
New-Item -ItemType Directory -Force -Path $runsRoot | Out-Null

$keyPresent = 'no'
if (-not [string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable('INVESTV2_DEVQ_API_KEY', 'User'))) { $keyPresent = 'yes' }
$gate = Invoke-Devpipe -Tag 'gate' -Arguments @('probe-gate', '--repo', $repo, '--key-present', $keyPresent)
if (-not ($gate.Code -eq 0 -and $gate.Line -cmatch '^PROBE_GATE ok budget=([0-9]{1,3}\.[0-9]{2})$')) {
    $reason = 'probe_gate_failed'
    if ($gate.Line -match 'reason=(\S+)') { $reason = $Matches[1] }
    Write-Output ('PROBE NOT_RUN reason=' + $reason)
    exit 1
}
$budget = $Matches[1]
$reserve = Invoke-Devpipe -Tag 'reserve' -Arguments @('api-spend-record', '--repo', $repo, '--id', 'devq-api-probe', '--attempt', '0', '--kind', 'reserve', '--usd', $budget, '--role', 'probe')
if ($reserve.Code -ne 0) {
    Write-Output 'PROBE NOT_RUN reason=spend_record_failed'
    exit 1
}

$command = '"' + $python + '" "' + $sdkAgent + '" --role probe --cli "' + $claude + '" --cwd "' + $repo + '" --out "' + $outPath +
    '" < NUL > "' + $logBase + '.agent.out" 2> "' + $logBase + '.agent.err"'
$keyEnv = @{ 'INVESTV2_DEVQ_API_KEY' = [Environment]::GetEnvironmentVariable('INVESTV2_DEVQ_API_KEY', 'User') }
try {
    $proc = Start-Captured -CommandLine $command -ExtraEnv $keyEnv
} finally {
    $keyEnv.Clear()
    $keyEnv = $null
}
$agentCode = Wait-Captured -Process $proc -TimeoutSeconds ($ProbeTimeoutMinutes * 60)
# No result file or no cost -> nothing is written and the reserve keeps counting.
[void](Invoke-Devpipe -Tag 'actual' -Arguments @('api-spend-record', '--repo', $repo, '--id', 'devq-api-probe', '--attempt', '0', '--kind', 'actual', '--role', 'probe', '--envelope', $outPath))

Write-Output $outPath
if ($null -eq $agentCode) {
    Write-Output 'PROBE INCONCLUSIVE reason=timeout'
    exit 1
}
$verdict = 'INCONCLUSIVE'
$failTool = ''
if (Test-Path -LiteralPath $outPath -PathType Leaf) {
    try {
        $doc = [System.IO.File]::ReadAllText($outPath, [System.Text.Encoding]::UTF8) | ConvertFrom-Json
        if (@('PASS', 'FAIL', 'INCONCLUSIVE') -ccontains [string]$doc.probe) { $verdict = [string]$doc.probe }
        if (@('Bash', 'PowerShell', 'Write', 'WriteOutside', 'KeyValue') -ccontains [string]$doc.fail_tool) { $failTool = [string]$doc.fail_tool }
    } catch {
        $verdict = 'INCONCLUSIVE'
    }
}
if ($verdict -eq 'FAIL') {
    Write-Output ('PROBE FAIL tool=' + $failTool)
    exit 1
}
Write-Output ('PROBE ' + $verdict)
if ($verdict -eq 'PASS') { exit 0 }
exit 1
