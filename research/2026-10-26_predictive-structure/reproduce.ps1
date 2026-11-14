param([string]$Destination = (Join-Path (Split-Path $PSScriptRoot -Parent) ('v8_reproduction_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))))
$ErrorActionPreference = 'Stop'
$parentPath = [System.IO.Path]::GetFullPath((Split-Path $PSScriptRoot -Parent))
$destinationPath = [System.IO.Path]::GetFullPath($Destination)
if ((Split-Path $destinationPath -Parent) -ne $parentPath) { throw 'Use a new sibling of research/2026-10-26_predictive-structure so original data paths resolve.' }
if (Test-Path -LiteralPath $destinationPath) { throw 'Destination already exists; refusing to overwrite.' }
New-Item -ItemType Directory -Path $destinationPath | Out-Null
Get-ChildItem -LiteralPath $PSScriptRoot -File | Where-Object { $_.Extension -in '.py','.json','.md','.ps1' } | Copy-Item -Destination $destinationPath
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'cache') -Destination $destinationPath -Recurse
$v8Python = Join-Path $parentPath 'research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe'
foreach ($stage in @('test_integrity.py','development','final','evaluate.py','instrument.py','diagnostics.py','clip_clustering.py')) {
  if ($stage -in 'development','final') { & $v8Python (Join-Path $destinationPath 'runner.py') $stage --workers 3 }
  else { & $v8Python (Join-Path $destinationPath $stage) }
  if ($LASTEXITCODE -ne 0) { throw "Stage failed: $stage" }
}
Write-Output "Fresh benchmark saved to $destinationPath"
