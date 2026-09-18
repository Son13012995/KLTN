param(
    [ValidateSet('Temporal', 'Symbolic')]
    [string]$Mode = 'Temporal',
    [switch]$Smoke,
    [switch]$SkipInstall
)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$RuntimePython = 'C:\Users\sorry\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
$Python = Join-Path $Root '.venv\Scripts\python.exe'

if (-not (Test-Path $Python)) {
    if (Test-Path $RuntimePython) {
        & $RuntimePython -m venv .venv
    } else {
        python -m venv .venv
    }
    if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
}

function Invoke-CheckedPython {
    param([string[]]$PythonArguments)
    & $Python @PythonArguments
    if ($LASTEXITCODE -ne 0) { throw "Python command failed with exit code ${LASTEXITCODE}: $PythonArguments" }
}

if (-not $SkipInstall) { Invoke-CheckedPython @('-m', 'pip', 'install', '-r', 'requirements.lock') }
Invoke-CheckedPython @('prepare_data.py')
Invoke-CheckedPython @('-m', 'unittest', 'discover', '-s', 'tests', '-v')

if ($Mode -eq 'Temporal') {
    if ($Smoke) {
        Invoke-CheckedPython @('run_temporal_reference.py', '--users', '010,051,052', '--thresholds', '0.1,0.2', '--output-dir', 'outputs_temporal_smoke')
    } else {
        Invoke-CheckedPython @('run_temporal_reference.py')
    }
} else {
    $SymbolicArguments = @('run_experiment.py', '--output-dir', 'outputs_symbolic_development')
    if ($Smoke) { $SymbolicArguments += @('--max-users', '3') }
    Invoke-CheckedPython $SymbolicArguments
    $SymbolicArguments = @('run_experiment.py', '--start', '2008-09-01', '--cutoff', '2009-09-01', '--output-dir', 'outputs_symbolic_later')
    if ($Smoke) { $SymbolicArguments += @('--max-users', '3') }
    Invoke-CheckedPython $SymbolicArguments
}

