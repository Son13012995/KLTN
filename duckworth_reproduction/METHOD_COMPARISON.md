# Method Comparison: Exactly The Three Supplied Documents

Updated 2026-10-07. This replaces the unauthorized DVSM selection. The unrelated
workbench and misleading old presentations were removed in the documented cleanup
(`../_audit/cleanup_report.md`). No fourth paper is a baseline.
The separate MG-PrefixSpan PDF is not one of the three specified by the user.

## Methods And Data Handling

| Supplied document | Actual method | Data handling and output |
|---|---|---|
| Duckworth 2017, `part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf` | QDC/QTC/TPCC -> interval activity graphs -> graphlets -> histograms -> alternative k-means, LSA or LDA learners | Robot tracks or 3D body poses plus object positions; coordinate transformation and filtering; discovers activity classes without activity labels in fitting |
| Rashidi 2007, `part2/p_rashidi_120707.pdf` | FPAM frequent/periodic mining, HAM hierarchical temporal/Markov model, AAM adaptation | Timestamped source/state sensor events; indexed symmetric contiguous window expansion, frequency/compression and periodicity criteria; triggers, timing distributions, feedback and changing patterns |
| Ye et al. 2009, `part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf` | LP-Mine: closed itemset/sequential mining and temporal annotation | GPS -> stay points -> OPTICS places -> day/week sequences -> Closet+/CloSpan patterns -> temporal rectangles; life regularity rather than directly observed indoor activity classes |

These are different tasks. EDA over minute-level activity labels is not Duckworth's
unsupervised pose/graphlet method. FPAM is not DVSM. LP-Mine's closed subsequences
are not the old contiguous pilot or the three variants of another paper.

## Effectiveness, Cost And Improvement

- Duckworth: source Experiment B1, Leeds autonomous objects, reports V-measure
  0.30 for k-means, 0.68 for LSA, 0.63 for LDA; the source reports 493 scored clips
  for LSA and 487 for LDA. These are source claims, not our results. LSA has the
  higher reported V-measure in this condition, not on all datasets or every
  metric. A new source-table entropy/rounding audit finds an internal inconsistency
  between reported LSA homogeneity/MI and the claimed fixed class distribution;
  the precise cause is unresolved. Qualitative
  abstraction compresses trajectories/poses; graphlet extraction and vocabulary
  growth require separate runtime/memory measurement. Occlusion, pose noise and
  global order lost by a histogram provide meaningful improvement opportunities.
- Rashidi: source experiments show recovery of frequent/periodic patterns on a
  one-month SAG simulation and approximately one hour of a repeated WSU laboratory
  script. AAM detects timing/structural changes. Indexed expansion reuses occurrence
  locations rather than rescanning every candidate; this is the author's algorithmic
  argument, not a measured runtime advantage over the other two methods here.
  Drift handling and temporal adaptation already belong to HAM/AAM; merely adding
  them cannot be presented as our new contribution.
- LP-Mine: source Figure 8 reports sequential predictability around 0.73 at support
  0.1 using arrival AND duration annotations. Closed mining reduces redundant
  patterns; temporal rectangle approximation needs its own complexity budget.
  Existing local experiments expose a temporal reproduction gap and unconfirmed
  gains, not a completed reproduction. Changing GPS observations to indoor sensing
  would be an application adaptation, not verification on the original data.

V-measure, sensor-script pattern recovery and GPS predictability are not comparable
accuracy numbers. Neither source claims nor our different-data pilots establish an
overall effectiveness ranking. Practical priorities are topic fit, original-data
access and a verifiable controlled extension; runtime/quality will be measured
within the chosen source's benchmark.

## Reproduction Feasibility

| Criterion | Duckworth | Rashidi 2007 | LP-Mine |
|---|---|---|---|
| Fit to intelligent robot topic | Direct mobile-robot pose/trajectory observations | Indoor smart-home sensor/automation context, transferable but not a robot benchmark | GPS life regularity; weakest direct robot fit |
| Original benchmark | Leeds Kitchen robot observations, and CAD120 in the thesis | SAG generated scenarios and WSU alpha-room log | Author GPS volunteer cohort used for Figure 8 |
| Resources verified in this workspace | Full supplied thesis; author `thesis_repo` Chapter 6.2 recovered; public DOI 10.5518/86 dataset reachable using byte ranges | Full supplied thesis and described scripts; original SAG realization and original sensor log not recovered | Working preprocessing/mining/tests on public GeoLife 1.3; exact 2009 cohort/configuration still unverified |
| Main reproduction risk | Reconcile public code/defaults with thesis and released pose segmentation; Python 2/ROS/QSRLib dependencies | Described scenarios do not identify exact generated data/seed or raw lab log | Public release is not proven original cohort; temporal coreset details unresolved |
| Useful existing work | Source extraction, dataset audits, plotting/tests; not old label EDA as baseline | Source extraction and event parser infrastructure; not later AL execution as FPAM | Reuse verified original-method components and audits, without claiming the symbolic-only score reproduces Figure 8 |

## Selection

### What Was Actually Tried

The selection is supported by investigation of all three supplied documents,
but **not by three completed original-method reproductions**. The execution
levels are different. In particular, a small recurrence example is not a run of
Rashidi's FPAM, HAM or AAM. Historical DVSM/AL results cannot fill that gap.

| Source | Actual local investigation/trial | Observed outcome | What this can establish |
|---|---|---|---|
| LP-Mine | Runnable GeoLife preprocessing and closed singleton subsequence mining; symbolic experiments; arrival/duration reference on 41 users at eight thresholds; coreset sensitivity and equal-budget pattern-selection controls | At support 0.1 the temporal-reference run has 39 users with patterns, 164 patterns, symbolic predictability 0.7419 and temporal predictability 0.2541. Exact original cohort and coreset settings remain unknown. CV selection does not outperform equal-budget top-support selection | A substantial feasibility trial with audited measurements; neither Figure 8 reproduction nor evidence of superiority over the other sources |
| Rashidi 2007 | Input schema, indexed window expansion, frequency/period consolidation, HAM and AAM studied from the supplied thesis; a saved synthetic example checks recurrence gaps 24.1/23.8/24.1 hours within one-hour tolerance | The example illustrates only tolerance, not pattern discovery or the full algorithm. The original SAG realization and WSU sensor log have not been recovered; no full FPAM/HAM/AAM execution is established | Source-based feasibility analysis and a concept illustration; **not an empirical evaluation of the complete method** |
| Duckworth 2017 | Original Leeds cohort and author Chapter 6.2 call sites recovered; QSR/graphlet pipeline implemented; LSA attempted, then an explicitly selected source LDA branch reproduced approximately | Original 493 clips/67,486 paired frames match the source cohort. LSA's accepted coverage fails its gate. Author-seed LDA gives V 0.62185 on 486 accepted clips versus source 0.63 on 487 | A qualified near-source reproduction of the selected public-code LDA condition, with LSA and exact-vocabulary limits retained |

Inspectable evidence: `../lp_mine_reproduction/RESULTS.md`,
`../lp_mine_reproduction/REPRODUCTION_AUDIT.md`,
`../lp_mine_reproduction/outputs_temporal_legacy_cohort/verification.json`,
`../demonstrations/README.md`, `../demonstrations/pattern_concepts.py`,
`../demonstrations/outputs/pattern_concepts.json`, `RESULTS.md` and
`outputs/lda_control/reproduction_review.json`.

These are accumulated research records, not a pre-registered three-way trial.
They do not establish that all three full algorithms were run before the first
Duckworth selection. LP-Mine was a previous provisional choice; its reproduction
audit exposed unresolved original-data/protocol dependencies. Later Duckworth
reproduction and v7 results verify the chosen direction retrospectively, not the
chronology of an initial selection experiment. The accurate wording is
"investigated all three, ran trials at different levels, and selected a source
with recoverable original-benchmark verification", not "reproduced all three
and found Duckworth the most accurate".

### Why The Findings Lead To Duckworth

1. **LP-Mine is runnable, but the original-result comparison is not yet
   identifiable.** Its strength is closed life-pattern mining with temporal
   annotations, not merely GPS clustering. The 41-user trial reveals why a
   symbolic score close to Figure 8 is insufficient: 0.7419 ignores the temporal
   condition, while the declared temporal reference gives 0.2541. This does not
   show that LP-Mine is bad or the paper is wrong; cohort, release, day/timezone,
   embedding and coreset conventions differ or remain unknown. The exact
   rectangle reference is not the author's coreset implementation. Returning
   fewer stable patterns also raises predictability without proving a better
   miner: CV's historical scores 0.8304/0.8743 are below equal-budget support
   controls 0.8440/0.8819, with loss of day coverage. Original-data recovery and a
   controlled extension remain blocked by source information. Converting GPS
   places to indoor robot observations would add a domain adaptation before
   original-method verification, rather than resolve that verification.

2. **Rashidi is relevant to indoor routines, but the current trial is too
   limited to verify its complete method.** FPAM integrates frequent and
   tolerant-periodic event mining; HAM models hierarchical temporal structure,
   and AAM adapts patterns. This is a genuine alternative, not rejected simply
   because it uses installed sensors. However, its event symbols are device/state
   interactions, rather than observed body-object relations. The supplied
   thesis's experiments use one-month generated SAG scenarios and a repeated WSU
   laboratory sensor script. Recovering the exact generated event realization
   and raw lab stream is necessary for the user's same-dataset requirement;
   generating a new scenario or using modern CASAS data would not establish
   that identity. No complete FPAM/HAM/AAM run has been made here, so no runtime
   or quality disadvantage is claimed. Adaptation, timing and user feedback are
   already source components; merely adding drift detection would not be a
   substantive new contribution.

3. **Duckworth provides a traceable observation-to-cluster chain on recoverable
   original robot data.** QSR graphlets encode body-object proximity, qualitative
   movement and pose configuration before unsupervised grouping. They therefore
   preserve a kind of interaction useful to indoor robot behavior understanding,
   beyond repeated room visits or device activations. The source cohort can be
   checked at clip/date/class-count level, and author code exposes coordinate
   transformations, smoothing, graphlet configuration and learner parameters.
   This makes discrepancies testable rather than requiring an invented
   benchmark. It is not the easiest engineering port: Python 2/ROS/QSRLib and
   source-parameter inconsistencies required substantial auditing. The failed
   LSA coverage was retained; near-source LDA was subsequently demonstrated.
   Histograms lose global temporal order and the final grouping stage can be
   changed while holding every input observation fixed. These are concrete
   extension surfaces with controlled baseline/ablation comparisons, not a
   claim that Duckworth has more possible extensions than every alternative.

The decision prioritizes four requirements together: direct robot-relevant
observations; verified original data; an inspectable source procedure and numeric
target; and an extension whose effect can be isolated on that same benchmark.
LP-Mine offers real execution evidence but fails the original-cohort/protocol
gate. Rashidi offers a relevant indoor mechanism but lacks original experimental
data and a complete local implementation. Duckworth currently has the strongest
evidence for meeting the complete reproduction-and-improvement workflow.
No weighted decision score, cross-task performance ranking or measured
three-way runtime advantage is asserted.

### Selected Source And Learning Branch

Select **the supplied Duckworth 2017 thesis, Chapter 6.2, Experiment B1 on Leeds
Kitchen, autonomous-object QSR/graphlet representation**. The initial LSA
reproduction is retained with failed gates. The explicit within-document refinement
now selects **Gibbs LDA** as the foundation for improvement, because its activity
mixtures expose ambiguity and support inspectable unsupervised topic consensus.
This is not an assertion of higher clustering quality. See
`../duckworth_reproduction/METHOD_SELECTION_UPDATE.md`. All learning variants remain in the same
allowed document. Manual-object results are a separate source condition and must
not be mixed with autonomous-object targets. CAD120 is a possible secondary
benchmark from the same thesis, not a replacement chosen from another paper.

This learning-branch decision is separate from choosing the document. LDA was
selected for activity mixtures and inspectable consensus, not because its source
score exceeds LSA's: source LSA is 0.68 versus source LDA 0.63. Gate details are in
`BENCHMARK_PROTOCOL.md`; subsequent results below are verification evidence, not
retroactive initial-selection criteria.

### Subsequent Extension Evidence

Implemented candidate extension: uncertainty-aware
multi-scale qualitative encoding, estimating joint reliability without activity
labels, propagating reliability into graphlet counts and requiring stable activity
structure across temporal/pose perturbations. Temporal filtering already exists in
the thesis; a new filter alone is not enough. Original-function/source-parameter
audits and near-target LDA scores now support approximate public-code reproduction,
with exact vocabulary limits stated separately. The primary reliability-plus-scale
candidate failed; a revised reliability-consensus hypothesis also failed its four
new-seed confirmations. Those versions claim no verified improvement or global novelty.
The third foreground/background extension also fails on all 493 clips at seeds
50..59: V 0.55675 vs source 0.61366 and same-engine control 0.62236. Its capacity
and prior-mass control rules out attributing a gain to an extra topic, and native
model audits verify the applied priors. See `BACKGROUND_EXTENSION.md` in the
selected reproduction folder. Changing dependency engines is not a fourth paper
or an algorithmic gain; failed experiments are retained.

The fourth temporal-graphlet representation retains global relative frame-clock
phase while preserving every source graphword count and controlling total LDA
prior mass. Its individual-fit gates fail. A disclosed exploratory consensus
signal motivates a separately frozen fifth confirmation: four new ten-seed batches
and four new time-shuffle realizations. It also fails: mean V 0.64749 vs source
consensus 0.64047 and shuffled consensus 0.64230; paired difference intervals
contain zero. All 120 fits and 12 consensuses are independently audited. This is
an implemented source-derived extension, not a fourth paper or a proven improvement.
See `TEMPORAL_EXTENSION.md` for retained failures, controls and offline-clip limits.

V6's word/topic graph fusion also fails, but its word-only ablation motivates
an explicit improved-learner refinement, not a replacement paper. V7 keeps the
original QSR graphlets and replaces the final LDA learner with a k-neighbor graph
and established normalized-Laplacian spectral partitioner, without changing
source observations, vocabulary or known K=11. Its fixed parameters are confirmed
against four new ten-seed source consensuses: V 0.69794 vs 0.62514, gain +0.07280,
paired 95% interval [+0.04371, +0.10190]. Independent source/graph/score audits and
actual relocated fitting pass. This supports a source-specific original-cohort
improvement, not unseen-data generalization or a globally novel spectral method.
Global-bandwidth ablation scores 0.70489, so local scaling is not claimed necessary.
See `MANIFOLD_EXTENSION.md` and the explicit refinement in `METHOD_SELECTION_UPDATE.md`.

Current source controls: Gibbs LDA from this same supplied thesis has approximately
matched its numeric target using the original author seed 1 (V 0.62185 / 486
accepted clips vs source 0.63 / 487). Source call-site parameters are independently
verified. Initial LSA gates and exact feature identity remain unresolved. The
explicit refinement above does not select a fourth document, replace LSA silently,
establish global superiority of LDA or count an existing source method as our
improvement. See the measured
report in `../duckworth_reproduction/RESULTS.md`.

## Source Anchors

- Supplied Duckworth PDF: printed pp. 120-131 (PDF pp. 144-155), Tables 6.4/6.13;
  data DOI on printed p. 5. Author code: https://github.com/PDuckworth/thesis_repo,
  commit `1269d134fdf398f0755265e06aedf67bbcd9148d` (2017-07-31), `ch6_2`.
  Dataset: https://archive.researchdata.leeds.ac.uk/235/ (DOI 10.5518/86).
- Supplied Rashidi PDF: printed pp. 27-39 (input/miner) and 122-133 (experiments),
  corresponding to PDF pp. 30-42 and 125-136.
- Supplied LP-Mine PDF: pp. 5-8, Algorithms/Figure 8 and the original split;
  local `lp_mine_reproduction/REPRODUCTION_AUDIT.md` documents remaining gaps.

Author code, dataset documentation and QSRLib are implementation resources for
the supplied thesis, not newly selected research papers. Historical DVSM/AL
results do not count toward selecting, reproducing or improving these sources.
