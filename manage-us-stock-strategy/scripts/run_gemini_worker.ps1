[CmdletBinding()]
param(
    [switch]$Probe,
    [switch]$Login,
    [switch]$SetupLow,
    [switch]$UndoLow,
    [switch]$R1Trial,
    [switch]$R1Hook,
    [string]$RepositoryRoot = "",
    [string]$PythonPath = ""
)

# Gemini sub-worker: Windows task entry of InvestmentV2-GeminiWorker (every 10 minutes, registered only after
# the user's approval) and the user's one-time -Login / -Probe lines.
# Runs gemini_worker.py once. The worker writes its own ASCII log under workspace\outputs\gemini\logs and sends
# nothing unless the committed switch file, the probe result and every stop check allow it.
# This wrapper reads and sets no process setting value; the worker builds the child settings itself.
# Exit code = the Python exit code; 3 when the worker cannot start; 2 when more than one switch is given.
# -SetupLow / -UndoLow (gemini-hk2a): the user's administrator PowerShell, once (labels only, agy is not started).

$ErrorActionPreference = "Stop"
if ([string]::IsNullOrWhiteSpace($RepositoryRoot)) {
    # Windows PowerShell 5.1 leaves $PSScriptRoot empty inside param defaults of advanced scripts.
    $RepositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
}
$resolvedRepository = (Resolve-Path -LiteralPath $RepositoryRoot).Path
$scriptPath = Join-Path $resolvedRepository "manage-us-stock-strategy\scripts\gemini_worker.py"
$logDirectory = Join-Path $resolvedRepository "workspace\outputs\gemini\logs"
New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$started = Get-Date
$logPath = Join-Path $logDirectory ($started.ToString("yyyyMMdd") + ".log")

function Write-WrapperLine {
    param([string]$Text)
    Add-Content -LiteralPath $logPath -Value ($started.ToString("yyyy-MM-ddTHH:mm:ss") + " - " + $Text) -Encoding ASCII
}

if (@($Probe, $Login, $SetupLow, $UndoLow, $R1Trial, $R1Hook | Where-Object { $_.IsPresent }).Count -gt 1) {
    Write-WrapperLine "WRAPPER_FAIL BOTH_SWITCHES exit=2"
    exit 2
}
if (-not (Test-Path -LiteralPath $scriptPath -PathType Leaf)) {
    Write-WrapperLine "WRAPPER_FAIL WORKER_SCRIPT_NOT_FOUND exit=3"
    exit 3
}
if ([string]::IsNullOrWhiteSpace($PythonPath)) {
    $candidates = @(
        (Join-Path $resolvedRepository ".venv\Scripts\python.exe"),
        (Join-Path $resolvedRepository "venv\Scripts\python.exe")
    )
    $PythonPath = $candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
    if ([string]::IsNullOrWhiteSpace($PythonPath)) {
        $pythonCommand = Get-Command python.exe -ErrorAction SilentlyContinue
        if ($null -eq $pythonCommand) { $pythonCommand = Get-Command python -ErrorAction SilentlyContinue }
        if ($null -ne $pythonCommand) { $PythonPath = $pythonCommand.Source }
    }
}
if ([string]::IsNullOrWhiteSpace($PythonPath) -or -not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) {
    Write-WrapperLine "WRAPPER_FAIL PYTHON_RUNTIME_NOT_FOUND exit=3"
    exit 3
}

$arguments = @($scriptPath)
if ($Probe) { $arguments += "--probe" }
if ($Login) { $arguments += "--login" }
if ($SetupLow) { $arguments += "--setup-low" }
if ($UndoLow) { $arguments += "--undo-low" }
if ($R1Trial) { $arguments += "--r1-trial" }
if ($R1Hook) { $arguments += "--r1-hook" }

Set-Location -LiteralPath $resolvedRepository
$previousErrorActionPreference = $ErrorActionPreference
$ErrorActionPreference = "Continue"
try {
    # Console stays attached so the user's -Login session is interactive.
    & $PythonPath @arguments
    $exitCode = $LASTEXITCODE
} finally {
    $ErrorActionPreference = $previousErrorActionPreference
}
exit $exitCode
