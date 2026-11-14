$ErrorActionPreference = 'Stop'
$workspace = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..')).TrimEnd('\')
$boundary = $workspace + '\'

function Move-ReviewedItem([string]$relativeSource, [string]$relativeDestination) {
    $source = (Resolve-Path -LiteralPath (Join-Path $workspace $relativeSource)).ProviderPath
    $destination = [IO.Path]::GetFullPath((Join-Path $workspace $relativeDestination))
    if (-not $source.StartsWith($boundary, [StringComparison]::OrdinalIgnoreCase) -or
        -not $destination.StartsWith($boundary, [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Move target leaves the project workspace'
    }
    if (Test-Path -LiteralPath $destination) { throw "Destination already exists: $destination" }
    if ((Get-Item -LiteralPath $source).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Refusing to follow a reparse point: $source"
    }
    New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null
    Move-Item -LiteralPath $source -Destination $destination
    [pscustomobject]@{From=$relativeSource; To=$relativeDestination}
}

$moves = @()
$moves += Move-ReviewedItem 'references/notes/2026-09-18_part1\presentation\code' 'src/demos\duckworth'
foreach ($name in @('robot.png', 'qdc.png', 'qtc.png', 'tpcc.png', 'graph.png', 'leeds.png')) {
    $moves += Move-ReviewedItem (Join-Path 'references/notes/2026-09-18_part1\presentation\assets' $name) (Join-Path 'archive/progress-reports\assets' $name)
}
$audit = Join-Path $workspace '_audit\staged_moves.json'
$moves | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $audit -Encoding UTF8
$moves | Format-Table -AutoSize
