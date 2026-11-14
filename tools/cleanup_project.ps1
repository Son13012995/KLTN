param([switch]$Apply)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot)).TrimEnd('\')
if ($root -ne 'D:\KLTN') { throw 'This reviewed cleanup only applies to D:\KLTN.' }
$prefix = $root + '\'
$audit = Join-Path $root '_audit'
$reasons = @{
    out_of_scope = 'Withdrawn LCAS, MG-PrefixSpan or later DVSM/AL direction; not one of the three eligible methods.'
    superseded = 'Replaced by consolidated reading notes, presentation and speaking script in archive/progress-reports.'
    duplicate = 'Duplicate extraction, temporary build or relocated copy; authoritative source and evidence retained.'
}
$plan = @(
    @('indoor_activity_reproduction', 'out_of_scope'),
    @('portability_checks', 'duplicate'),
    @('RESEARCH_STATUS.md', 'superseded'),
    @('references/notes/2026-09-18_part1/.cache', 'duplicate'),
    @('references/notes/2026-09-18_part1/.deps', 'duplicate'),
    @('references/notes/2026-09-18_part1/tmp', 'duplicate'),
    @('references/notes/2026-09-18_part1/data', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/outputs', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/figures', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/scripts', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/requirements.txt', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/activity.zip', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/analysis/dataset_notes.md', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/analysis/research_proposal.md', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/analysis/source_pages', 'duplicate'),
    @('references/notes/2026-09-18_part1/presentation', 'superseded'),
    @('references/notes/2026-09-18_part1/Bao_cao_KLTN_Duckworth_LCAS_Chi_tiet_DA_CHINH_SUA.pdf', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/Bao_cao_KLTN_Duckworth_LCAS_Chi_tiet_DA_CHINH_SUA.pptx', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/Báo_Cáo.pdf', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/iải.docx', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/SCRIPT_THUYET_TRINH_VA_QA_KLTN_Duckworth_LCAS_GIAI_THICH_THUAT_NGU.docx', 'out_of_scope'),
    @('references/notes/2026-09-18_part1/Duckworth_2017_Thuyet_trinh_Hoan_chinh.pptx', 'superseded'),
    @('references/notes/2026-09-18_part1/KICH_BAN_THUYET_TRINH_HOAN_CHINH_MO_RONG.md', 'superseded'),
    @('references/notes/2026-09-18_part1/REPORT_TO_SUPERVISOR.md', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/code', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/data', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/figures', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/outputs', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/presentation', 'superseded'),
    @('references/notes/2026-09-18_part2/paper_review_2', 'superseded'),
    @('references/notes/2026-09-18_part2/BAO_CAO_DINH_HUONG_KLTN.md', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/DE_CUONG_TRAO_DOI_VOI_CO.md', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/c8cc827f1f63d8317314bb1c8eb561fedb15.pdf', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/analysis/c8cc827f1f63d8317314bb1c8eb561fedb15.txt', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/analysis/c8cc827f1f63d8317314bb1c8eb561fedb15', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/analysis/related', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/analysis/casas_catalog.html', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/analysis/zenodo_record.json', 'out_of_scope'),
    @('references/notes/2026-09-18_part2/analysis/rendered', 'duplicate'),
    @('references/notes/2026-09-18_part2/analysis/p_rashidi_120707', 'duplicate'),
    @('references/notes/2026-09-18_part2/analysis/Mining20Individual20Life20Pattern20Based20on20Location20History', 'duplicate'),
    @('research/2026-09-18_lp-mine-reproduction/RESULTS_2026_10_05_HISTORICAL.md', 'superseded'),
    @('research/2026-09-18_lp-mine-reproduction/COMPARISON_AND_DECISION.md', 'out_of_scope'),
    @('_audit/before_cleanup/document_text', 'duplicate'),
    @('_audit/presentation_build/candidate.pptx', 'duplicate'),
    @('_audit/presentation_build/candidate.pptx.inspect.ndjson', 'duplicate'),
    @('.chart-data-IU4SpK', 'duplicate'),
    @('.chart-data-Qyjf8p', 'duplicate'),
    @('.chart-data-VkDVMr', 'duplicate')
)
$protected = @(
    'research/2026-09-07_duckworth-reproduction', 'research/2026-09-18_lp-mine-reproduction/src', 'research/2026-09-18_lp-mine-reproduction/raw',
    'archive/progress-reports', 'src/demos', 'references/notes/2026-09-18_part1/reference',
    'references/notes/2026-09-18_part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf',
    'references/notes/2026-09-18_part2/p_rashidi_120707.pdf',
    'references/notes/2026-09-18_part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf'
) | ForEach-Object { [IO.Path]::GetFullPath((Join-Path $root $_)) }
$required = @('README.md', 'archive/progress-reports/01_DOC_HIEU_DUCKWORTH.md',
    'archive/progress-reports/02_DOC_HIEU_LP_MINE_VA_RASHIDI.md',
    'archive/progress-reports/03_HUONG_DAN_CODE_VA_BANG_CHUNG.md',
    'archive/progress-reports/04_KICH_BAN_TRINH_BAY_VA_QA.md',
    'archive/progress-reports/BAO_CAO_NGHIEN_CUU.pptx', '_audit/fresh_replay/results.json')
foreach ($relative in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $root $relative) -PathType Leaf)) {
        throw "Required replacement is missing: $relative"
    }
}
$manifestPath = Join-Path $audit 'cleanup_manifest.json'
if ($Apply -and (Test-Path -LiteralPath $manifestPath)) { throw 'Cleanup already recorded; refusing to overwrite the ledger.' }
$records = [Collections.Generic.List[object]]::new()
foreach ($entry in $plan) {
    $target = [IO.Path]::GetFullPath((Join-Path $root $entry[0]))
    if (-not $target.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { throw "Outside workspace: $target" }
    foreach ($keep in $protected) {
        if ($target -eq $keep -or $keep.StartsWith($target + '\', [StringComparison]::OrdinalIgnoreCase)) {
            throw "Protected target: $target"
        }
    }
    if (-not (Test-Path -LiteralPath $target)) { continue }
    $item = Get-Item -LiteralPath $target -Force
    $children = if ($item.PSIsContainer) { @(Get-ChildItem -LiteralPath $target -Force -Recurse) } else { @() }
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw "Refusing linked cleanup root: $target" }
    foreach ($node in @($item) + $children) {
        if (-not $node.FullName.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unsafe descendant.' }
    }
    $links = @($children | Where-Object { ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 })
    $files = if ($item.PSIsContainer) { @($children | Where-Object { -not $_.PSIsContainer }) } else { @($item) }
    $size = ($files | Measure-Object -Property Length -Sum).Sum
    $records.Add([pscustomobject]@{
        path = $entry[0]; absolute_path = $target; reason = $reasons[$entry[1]]
        file_count = $files.Count; bytes = [long]$size
        sha256 = if (-not $item.PSIsContainer) { (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() } else { $null }
        links_to_unlink_without_recursion = @($links | ForEach-Object { $_.FullName })
        deleted = $false
    })
}
$records | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $audit 'cleanup_plan.json') -Encoding utf8
if (-not $Apply) {
    $records | Select-Object path,file_count,bytes | Format-Table -AutoSize
    Write-Output 'Dry run only. The reviewed absolute targets are in _audit/cleanup_plan.json.'
    exit 0
}
foreach ($record in $records) {
    # Revalidate the exact resolved root immediately before each native deletion.
    $resolved = (Resolve-Path -LiteralPath $record.absolute_path).Path
    if ($resolved -ne $record.absolute_path -or -not $resolved.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Target changed: $($record.path)"
    }
    foreach ($linkPath in $record.links_to_unlink_without_recursion) {
        $link = Get-Item -LiteralPath $linkPath -Force
        if (-not $link.FullName.StartsWith($resolved + '\', [StringComparison]::OrdinalIgnoreCase) -or
            ($link.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) { throw 'Link changed before unlink.' }
        # Remove only the local junction itself, never its external target.
        Remove-Item -LiteralPath $link.FullName -Force
    }
    Remove-Item -LiteralPath $resolved -Recurse -Force
    $record.deleted = -not (Test-Path -LiteralPath $resolved)
    $records | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $manifestPath -Encoding utf8
    if (-not $record.deleted) { throw "Not deleted: $resolved" }
}
$count = ($records | Measure-Object -Property file_count -Sum).Sum
$bytes = ($records | Measure-Object -Property bytes -Sum).Sum
$report = @(
    '# Project cleanup record', '', 'Reviewed cleanup executed on 2026-10-07.', '',
    "Removed $($records.Count) reviewed file/directory targets, $count files, $bytes bytes.", '',
    'Retained: the three supplied PDFs; full source text; author references; Duckworth code, original data, frozen models and V1-V7 results; LP-Mine experiments including negative controls; teaching demos; one consolidated report deck and script.', '',
    'Reading notes and reusable teaching assets were moved before deletion; see staged_moves.json. Temporary relocation logs remain under research/2026-09-07_duckworth-reproduction/outputs. Historical paths in these logs are provenance, not live dependencies.', '',
    'The full pre-cleanup inventory and document hashes remain under before_cleanup. Incorrect old document contents were not kept as another competing report. No successful-reproduction claim was manufactured for Rashidi or LP-Mine.', '',
    'This is not a claim of formal verification of every dependency. Owned-code syntax, runnable checks, artifact hashes, replay and presentation checks are recorded separately.', '',
    '| Removed path | Files | Reason |', '| --- | ---: | --- |'
)
foreach ($record in $records) { $report += "| ``$($record.path)`` | $($record.file_count) | $($record.reason) |" }
$report | Set-Content -LiteralPath (Join-Path $audit 'cleanup_report.md') -Encoding utf8
Write-Output "Cleanup complete: $count files; $bytes bytes."
