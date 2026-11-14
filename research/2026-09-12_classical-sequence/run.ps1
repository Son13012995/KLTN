$ErrorActionPreference = 'Stop'
$sequencePython = Join-Path (Split-Path $PSScriptRoot -Parent) 'research/2026-09-07_duckworth-reproduction/.venv/Scripts/python.exe'
Push-Location $PSScriptRoot
try {
    & $sequencePython -m unittest -v test_study
    if ($LASTEXITCODE -ne 0) { throw 'Correctness tests failed' }
    & $sequencePython study.py all --workers 3
    if ($LASTEXITCODE -ne 0) { throw 'Experiment failed; scoring was not started' }
    foreach ($sequenceStage in @('evaluate.py','verify.py','report.py')) {
        & $sequencePython $sequenceStage
        if ($LASTEXITCODE -ne 0) { throw "Stage failed: $sequenceStage" }
    }
} finally { Pop-Location }
