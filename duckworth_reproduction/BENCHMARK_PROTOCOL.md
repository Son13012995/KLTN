# Benchmark Protocol: Corrected Scope

Only the three supplied sources in `RESEARCH_SCOPE.md` are eligible. The previous
DVSM protocol is withdrawn and retained in `HISTORICAL_DVSM_BENCHMARK_PROTOCOL.md`.
Neither CASAS interwoven nor DVSM q1/q2 targets are fixed as the current benchmark.

## Selected Source And Primary Benchmark

Selected 2026-10-06: the supplied Duckworth 2017 thesis, Chapter 6.2 / Experiment
B1, Leeds Kitchen mobile-robot body poses, autonomously learned object positions,
QDC/QTC/TPCC activity graphlets. Initial LSA remains an unresolved source condition.
The explicit within-document decision now selects Gibbs LDA for improvement,
because its probabilistic activity mixtures support ambiguity and topic consensus,
not because it has the highest metric. See the selection-update note in
`../duckworth_reproduction`. All variants are inside this same supplied source.
Initial LSA target: 493 segmented
activity clips, 11 classes, 14 autonomous objects, 2,876 filtered graphlet words,
11 LSA components, V-measure approximately 0.68 (homogeneity 0.66, completeness
0.70, MI 1.46). Source: Figure 6.13a, supplied PDF page 155 / printed page 131.

Data DOI 10.5518/86: https://archive.researchdata.leeds.ac.uk/235/.
The public segmented ZIP must be audited against source Table 6.4 class counts
and original clip identifiers; the record's reformatted/update release alone does
not establish exact original feature identity. A dataset title or folder count
alone does not pass this gate.

The primary source comparison is transductive activity clustering, not a held-out
activity recognition accuracy. Ground-truth labels are used only for scoring, not
features, fitting, seed selection, reliability calibration or topic naming during
training. Known source K=11 is retained explicitly, not called automatically
discovered. B1 uses manually segmented activity clips; reproducing it does not
demonstrate automatic segmentation of a continuous stream. Manual-object and
CAD120 conditions are separately named.

## Faithful Reproduction

Build an independent folder implementing the selected source's actual procedure.
Use its original benchmark and scoring, with recorded source identities,
preprocessing, parameters and seeds. Resolve result-changing missing details
rather than borrowing another paper's defaults. Verify results close to the
source, with justified metric-specific tolerances. Tests, EDA, substitute data
and a different algorithm's execution do not pass this gate.

Before accepting reproduction, reconcile these confirmed public-code differences:
pose median window 11 vs source text 10; QSR median parameter n=5 (an interior
neighbourhood of 2*n+1=11 samples) vs text window 10;
map hands only vs text hands + torso; TPCC includes knees vs text hands + shoulders;
binary document-frequency filter `>5` vs text removing words in fewer than 5 clips;
graphlet row/path parameter conventions. Do not silently choose the setting that
maximizes label-based scores. Record each source-derived interpretation separately,
then use cohort/feature-count evidence to diagnose mismatches. Porting Python 2,
ROS paths or graph hashing must preserve semantics and be independently tested.

LSA uses the author's `log(1+count)*log(N/document_frequency)` weighting and
argmax over the document left-singular vectors, not an unreported LSA+k-means
replacement. Repeat source-compatible random runs and report all seeds and mean/
spread. Pre-register seeds 0 through 9 and a mean V-measure acceptance interval
of 0.65..0.71; require mean homogeneity 0.63..0.69 and completeness 0.67..0.73,
with all 493 LSA assignments. These +/-0.03 tolerances are our declared engineering
acceptance rule, not uncertainty intervals provided by the author. No outcome
scores were observed when declaring them. Cohort and semantic representation
gates still apply; close scores alone do not establish faithful reproduction.
Check NMI normalization explicitly: the source table's k-means NMI 0.54
does not agree with its V-measure 0.30; do not repair a source inconsistency by
inventing agreement. V-measure/homogeneity/completeness and the number of scored
clips are primary targets. Report MI/NMI and explain any discrepancy rather than
optimizing the reproduced experiment for a favorable metric.

The original Gibbs LDA variant is an explicitly named source control. Before
fitting it, `duckworth_reproduction/configs/lda_control.json` declared the author
call-site parameters (K=11, 1,000 iterations, alpha=0.5, eta=0.03, seed=1, strict
posterior threshold >0.3, document frequency >=6). Its own targets are V 0.63,
homogeneity 0.62, completeness 0.63 and 487 scored clips. Diagnostic tolerances
were declared as +/-0.03 for those metrics and +/-5 clips, before control scores.
They are our tolerances, not source confidence intervals. Seeds 0..9 assess
sensitivity; the original seed, not the best seed, is the source comparison.
Passing these numeric checks did not automatically change selection. Subsequent
whole-cohort preprocessing and effective-QSR-parameter audits, saved-model/input
checks and an explicit variant review support approximate public-code LDA
reproduction. Exact vocabulary and original-runtime identity remain unclaimed.
Initial LSA gates are unchanged. LDA is already in the allowed thesis,
not our proposed improvement.

The source-table consistency check is separate from fitting: on Table 6.4's fixed
493 class distribution, entropy is 2.246127 nats. Standard homogeneity implies
MI >=1.471213 when homogeneity rounds to 0.66, whereas MI rounding to 1.46 is at
most 1.465. These conservative rounding envelopes are disjoint. At least an entry,
cohort or metric protocol differs; no particular cause is proven. This finding
does not certify the port or alter predeclared gates. Do not apply this fixed-cohort
calculation to LDA's unknown original 487-clip subset.

## Improvement

After the original baseline is verified, implement a substantive improvement.
Evaluate original and improved methods on the same data and scoring protocol,
with controlled comparisons, ablations and an explicit no-label learning boundary.
Confirm gains and failures; preparation/parser repairs are not algorithmic novelty.

## Topic and Completion

Maintain the intelligent-mobile-robot context. State whether the original
benchmark contains robot observations, indoor sensors or GPS. Do not relabel a
proxy as real-robot validation. Completion requires original-method reproduction
and a verified improvement from an allowed source.

The in-scope selection, original text-data recovery and standalone source-code
condition are implemented. All 493 clips / 67,486 paired frames were parsed.
Ten-seed public-code LSA gives mean V-measure 0.6895 on 432..434 accepted clips;
the all-493 assignment diagnostic gives 0.6429. The former passes numeric metric
intervals but fails coverage; the latter is only diagnostic and does not establish
the source condition. Raw/filtered words differ by +10/-1. The existing source
LDA control gives V 0.62185 on 486 accepted clips vs source 0.63 on 487; its numeric
and source-parameter checks pass, but primary LSA and exact-feature verification
remain incomplete. The explicitly selected LDA public-code condition has a
qualified approximate-reproduction review. Substantive reliability/scale/consensus
extensions are implemented and ablated on all 493 clips, but both the primary v1
candidate and the independent new-seed v2 confirmation fail gain checks. No
verified improvement or goal completion is claimed. Missing details of withdrawn
DVSM do not block this chosen source. See `../duckworth_reproduction/RESULTS.md`.

The registered foreground/background v3 also fails, with V 0.55675 vs original
engine 0.61366, matched engine 0.62236 and uniform-background capacity/prior-mass
control 0.58724, at seeds 50..59 on the same 493 clips. All forty fits are audited
against saved native models, actual priors and recomputed full-cohort metrics.
Neither new seeds nor a new dependency environment are unseen-data validation.
A relocated folder executes source extraction and full-cohort source LDA fitting;
the copy reuses original cached features and declared installed dependencies.
Code portability and failed extensions do not satisfy the verified-gain gate.

The global temporal v4 also fails individual-fit gain checks on new seeds 60..69.
Its primary preserves all source graphword/token margins, uses four relative
frame-clock phases plus static context and controls total vocabulary prior mass.
Its positive development consensus is exploratory and does not replace V4's
registered primary. A separately registered v5 confirmation keeps the representation
unchanged, evaluates four disjoint new ten-seed batches (70..109), and uses four
new shuffled realizations. Require >=0.01 mean V gain and positive paired-batch
95% t and conditional-bootstrap lower bounds against both equal-budget source
and shuffled consensuses. All profiles score the same 493 clips; labels enter
after all 120 fits and 12 consensuses. All six gain checks fail, with source
difference +0.00702 and paired interval [-0.00657, +0.02060]. Independent feature,
posterior, consensus and original-label audits recompute the negative result.

Whole-clip phase normalization needs the manually segmented clip's final length,
not causal online observations. Shuffling breaks position/duration association;
integer rounding can also affect phase proportions. New seeds/shuffles are not
unseen-data validation. Actual relocated temporal extraction and fitting pass,
as do all 83 source/earlier-extension/temporal tests, but neither test coverage nor
portability changes the failed scientific confirmation. See `TEMPORAL_EXTENSION.md`.

V6's source word/topic fusion fails and is retained. V7 explicitly selects its
word-only ablation after disclosed development feedback, replacing the final
learner in the improved method, not the reproduced LDA baseline or supplied paper.
All original QSR inputs, df>=6 features and source K=11 remain unchanged. Graph
parameters are fixed from V6. Four new source ten-seed batches 120..159 and four
eigensolver/shuffle seeds confirm candidate V 0.69794 vs source consensus 0.62514
on the same full 493 clips, without rejection masks. All gain checks pass;
paired-batch interval is [+0.04371, +0.10190], conditional bootstrap
[+0.03872, +0.09571]. Current original bytes, every posterior/graph/partition and
all scores are independently checked. A global-bandwidth ablation is better
(0.70489) but never retroactively replaces the registered primary; no claim of
local-scaling necessity, global novelty or unseen-data performance is supported.
These limits do not change the requested same-original-benchmark gain criterion.
