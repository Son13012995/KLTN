# Reproduction Audit: 2026-10-06

The requested reproduction remains unfinished. The completed audits establish
runnable code and measurements, but not the original cohort/settings. Further
progress through the original-data reproduction gate requires source information
listed in SOURCE_REQUEST.md; proxy parameter searches cannot satisfy that gate.

## Requirement-by-requirement evidence

| User requirement | Current evidence | Status |
|---|---|---|
| Compare all three approaches, algorithms and preprocessing | ../duckworth_reproduction/METHOD_COMPARISON.md; supplied PDFs | Documented comparison; no common-task empirical ranking |
| Choose an approach with extension and verification potential | LP-Mine was provisional; Duckworth is now selected after source-resource recovery | This audit records the LP-Mine candidate only |
| Standalone runnable project | requirements.txt, prepare_data.py, run_all.ps1, two experiment entry points | Implemented; smoke tests on actual trajectories run |
| Follow the original experiment and reproduce the published number | Legacy pipeline omitted temporal dimensions; new MILP objective reference added | Incomplete: original coreset/protocol and cohort unverified |
| Run on the same original dataset | Official GeoLife 1.3 archive SHA256 known, individual trajectory hashes in new caches | Same project established, same experimental cohort/snapshot not established |
| Achieve results close to the paper | Legacy 0.7837 is symbolic-only; not directly comparable to Figure 8's ~0.73 | Not achieved; proximity without matching protocol is insufficient |
| Meaningful, sufficiently complex improvement | CV representative filtering audited against equal-budget support ranking | Not achieved: added control does not support superiority |
| Verify improvement on original data | Historical paired comparisons and user bootstrap available | Not achieved: exact data missing, improvement not supported |

## Differences that prevent a replication claim

1. The PDF lists five authors, whereas the Microsoft landing page lists only
   Zheng and Xie. Use the PDF authors for this experiment.
2. GeoLife 1.3 was released in 2012. Its guide dates the first public release to
   September 2010, after the May 2009 paper. This does not prove the historical
   records are absent; it means release identity cannot establish cohort identity.
3. The 2007-04-01 to 2008-08-31 window and minimum 14 active days were chosen
   locally. The stated longest history of 16 months does not recover a snapshot.
4. Legacy input timestamps are GMT; local day semantics are unresolved. New
   UTC+8 processing is a declared sensitivity setting, not a recovered original.
5. Legacy caching drops unclustered/empty days and consecutive duplicate places.
   New temporal preprocessing preserves observed empty days and repeated visits.
6. Legacy maximum pattern length 4 produces closure only relative to the mined
   bounded family. Full mining fixes this when reusing the symbolic caches.
7. Figure 8 Section VI.B describes temporal annotations. Reading VI.D in context
   suggests that its unsuccessful temporal-annotated experiment concerns
   interpretability; this inference is not confirmed by the authors. There is no
   established contradiction that justifies omitting timing from Figure 8.
8. The paper does not supply a multiple-embedding policy, detailed OPTICS
   extraction settings, noise policy, or coreset epsilon in the inspected methods.
9. A minimum-width box solved exactly can overfit sparse data. It is not equivalent
   to the paper's expanded coreset rectangle. Solver certificates prove only the
   declared objective, not reproduction fidelity or predictive accuracy.

## What the new reference does prove

- Full frequent singleton subsequence mining matches an independent enumerator
  on 343 small databases, including repeats and empty sequences.
- Vectorized Figure 3 stay detection agrees with the scalar version on seeded
  inputs. Its endpoint/centroid convention is explicit.
- Arrival/duration vectors preserve all embeddings; one day never contributes
  multiple units of support.
- The MILP objective agrees with a brute-force rectangle oracle and handles
  repeated occurrences within one day correctly.
- Exact 2D scanning agrees with an exhaustive rectangle oracle; higher-dimensional
  MILP agrees with enumeration over distinct-day embedding subsets. The final
  41-user reference run has no failed/uncertified boxes at all eight thresholds.
- An isolated Python 3.12 venv with the seven locked packages runs 14 tests and a
  real-data temporal smoke experiment from outside this project directory.
- The independent verifier checks 414 temporal boxes, 188 per-user rows and every
  aggregate using greedy constrained matching rather than enumerated embeddings.
- Historical symbolic values recompute to within 1e-12 on length-4 mode.
- Equal-budget support selection explains why the previous CV gain cannot be
  presented as a contribution beyond a simple selection baseline.
- A predeclared expanded-candidate sensitivity search ran on 164 frozen patterns
  at support 0.1. It keeps a common 27-user/98-pattern complete cohort across six
  parameter interpretations. Bounds and distinct-day counts are independently
  checked. This establishes sensitivity, not the original epsilon or subset size.
- The local six-variant search has 909 feasible boxes and 75 explicit failures.
  With two-point subsets, failures must not be silently replaced by exact boxes.
- The inspected PDF prints expansion `1 + 1/epsilon`; the cited ball coreset
  papers use `1 + epsilon`. Their ball theorem cannot simply be asserted for
  minimum-width axis-aligned rectangles. CORESET_PROTOCOL.md records both readings.

## Next experiment gates

1. Obtain exact cohort/snapshot/code if available, or author-supported evidence
   that maps the public archive to the original experiment. Missing source data
   must stay visible as a dependency.
2. Recover the original coreset subset size/epsilon and embedding convention.
   A plausible objective-versus-subjective reading is recorded; coreset settings
   remain unknown. Do not reinterpret the sensitivity grid as recovered settings.
3. Run a declared sensitivity matrix for GMT/local time, calendar/observed-day
   parity, empty-day policy and observation gaps. Do not select a setting solely
   because it approaches 0.73.
4. Develop a temporal improvement with a stated objective and preselected metrics.
   Compare against minimum box, simple quantiles and other appropriate controls;
   distinguish representation gain from returning fewer easy patterns.
5. Freeze settings before using a genuinely untouched test cohort/time window.
   The already inspected 2008-09 to 2009-08 slice cannot be reset as unseen.

## Sources inspected

- Supplied LP-Mine PDF: D:/KLTN/part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf,
  PDF pages 1, 5-10; authoritative author PDF also at
  https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf
- GeoLife public archive and bundled User Guide-1.3.pdf, Sections 4.1 and 6:
  https://www.microsoft.com/en-us/download/details.aspx?id=52367
- Supplied Rashidi thesis experimental sections: SAG and WSU lab scenarios;
  no exact raw scenario/event archive is present in the inspected workspace.
- CloSpan definition/primary algorithm:
  https://www.philippe-fournier-viger.com/spmf/clospan.pdf

No exact-reproduction or algorithmic-novelty claim follows from these sources.
