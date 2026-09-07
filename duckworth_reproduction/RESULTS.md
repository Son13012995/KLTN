# Reproduction Status: Supplied Duckworth Thesis

Only the three supervisor-supplied documents are eligible. The selected baseline
is the actual supplied 213-page Duckworth thesis, Chapter 6.2 / Experiment B1:
QDC/QTC/TPCC activity graphlets on Leeds indoor mobile-robot observations. The
initial LSA reproduction is retained below. The explicit within-document variant
decision in `METHOD_SELECTION_UPDATE.md` uses Gibbs LDA for the improvement branch,
with approximate public-code reproduction independently reviewed.
No later same-title article, DVSM or AL paper replaces this source.

## Completed

- All 493 original activity clips, their 67,486 skeleton frames, 67,486 paired robot
  records and separate labels were recovered with ZIP CRC checks. All 11 class
  counts, clip IDs and recording dates match the source cohort.
- The exact 14 author-selected autonomous object centroids are recovered. The
  source record says 44 clusters; the released ZIP has 45 cluster text files.
  This discrepancy does not change the explicitly selected 14.
- The folder independently parses observations, filters poses, transforms camera
  coordinates into the robot map, runs the MIT author QSRLib compatibility port,
  extracts graphlet counts, applies the source document-frequency filter and
  log-TF/log-IDF, then fits source-style randomized LSA and signed `argmax(U)`.
- Focused tests pass, including original QDC/QTC/TPCC expected-relation
  fixtures, geometry, source weighting/assignment and stable graphword encoding.
  Tests alone are not evidence of agreement with the full experiment.
- The full feature run and all predeclared seeds 0 through 9 completed. Labels are
  read after feature construction and used only for scoring, not model fitting.

## Measured Results

The target is the results table in supplied thesis Figure 6.13a, printed page 131.
The current condition follows the pinned public author code rather than silently
mixing its settings with prose defaults. All results below use the original cohort.

| Quantity | Thesis | Current public-code condition |
| --- | ---: | ---: |
| Input clips | 493 | 493 |
| Raw vocabulary words | 20,637 | 20,647 |
| Filtered vocabulary words | 2,876 | 2,875 |
| Scored clips | 493 | 432..434, mean 433.3 |
| V-measure | 0.68 | 0.6895 +/- 0.0028 |
| Homogeneity | 0.66 | 0.6674 +/- 0.0027 |
| Completeness | 0.70 | 0.7132 +/- 0.0032 |
| Mutual information | 1.46 | 1.4835 +/- 0.0052 |

Current mean/spread are the mean and population standard deviation over all ten
fixed seeds, not selected runs or confidence intervals. The V-measure is a
clustering metric, not percent activity-recognition accuracy. Although the numeric
metrics fall in the predeclared intervals, coverage fails: a score on fewer clips
does not verify the reported 493-clip result and does not establish an improvement.

A separate LSA diagnostic keeps the same fitted assignments but removes the rejection
mask solely for scoring all 493 clips. Its mean V-measure is 0.6429, homogeneity
0.6070, completeness 0.6834 and MI 1.3635. This is explicitly not a replacement
baseline or an improved model. It shows that rejected observations matter.

## Unresolved

The public `svd_clusters` default threshold is 0.01; the author caller retains
that default. This run excludes roughly 60 observations, whereas the thesis
table reports all 493 for LSA. The exact scoring condition remains unresolved.
Do not lower the threshold and claim success just because coverage rises.

Two source-derived checks now rule out specific explanations on this matrix:
the three historical author LSA implementations all retain the strict 0.01 gate;
and a BSD function port of sklearn 0.17.1 randomized SVD gives exactly the same
assignments and acceptance masks as the installed implementation for every seed
0..9. This is a dependency compatibility audit, not another research paper or an
improvement. The author's actual dependency version has not been confirmed.

Public code and thesis prose also differ on pose/QSR median windows, body joints,
effective graphlet parameters and the document-frequency cutoff. The present
vocabulary is extremely close but not identical. Its +10/-1 discrepancy still
needs attribution to source condition, library port, numeric precision or release
version. These are hypotheses, not established causes. Python 3 compatibility
repairs and deterministic graph IDs are not research improvements.

## LDA Control From This Same Supplied Thesis

LDA is already a method in Figure 6.13a, not a newly selected fourth paper and not
our improvement. The public author call site specifies Gibbs LDA with 11 topics,
1,000 iterations, alpha 0.5, eta 0.03, seed 1, probability threshold strictly above
0.3 and minimum document frequency 6. An independent source-code AST audit checks
these parameters at the actual call site, before later online-model assignments.
All 493 original documents are fitted. Ground truth enters only after fitting.

| Quantity | Thesis LDA, autonomous objects | Reproduction, author's seed 1 |
| --- | ---: | ---: |
| Input clips | 493 | 493 |
| Scored clips above 0.3 | 487 | 486 |
| V-measure | 0.63 | 0.62185 |
| Homogeneity | 0.62 | 0.61402 |
| Completeness | 0.63 | 0.62988 |
| Mutual information | 1.40 | 1.37665 |

Before fitting this control, the numeric diagnostic tolerances were declared as
V 0.60..0.66, homogeneity 0.59..0.65, completeness 0.60..0.66 and 482..492 scored
clips. All pass for source seed 1. These are our engineering tolerances, not
source confidence intervals. The frozen plan and independent contract audit
verify numeric proximity and parameters, not exact reproduction of the source
vocabulary. It did not silently replace the unresolved primary LSA. The subsequent
explicit variant review is separate and does not change LSA's original failed gates.

Across the ten fixed seeds, V-measure is 0.62025 +/- 0.01809 on the accepted
subsets; the source seed is used rather than the best run. On all 493 assignments,
source seed 1 gives V 0.61761 and the ten-seed mean is 0.61334 +/- 0.01589. These
all-cohort values are diagnostics. Future improvements must be compared on a
fixed common cohort, not by separately rejecting each model's difficult clips.
Changing LSA to this existing LDA control is not algorithmic novelty.

The source-preprocessing audit independently extracts the author's original
functions and map-transform loop, using a pinned 2017 ROS quaternion helper.
All 493 clips / 67,486 frames match: camera error 0, map error <=3.553e-15,
yaw error <=4.441e-16. An AST audit also confirms the effective QSR parameters
after the author's shared graphlet-parameter overwrite. The reproduction review
rechecks saved probabilities, masks, source metric intervals, source signatures
and every re-extracted per-clip count/input digest. It verifies approximate LDA
reproduction of this explicit public-code condition, not bitwise feature identity
or the entire original ROS runtime. The +10/-1 word-count residual stays visible.

## First Candidate Improvement: Failed Primary Hypothesis

`EXTENSION.md` describes the implemented relative joint/bone reliability,
episode-to-graphlet weighting, source-mass-preserving Gibbs counts, graphlet-family
balancing and label-free topic alignment/consensus. The configuration, hashes and
seeds were frozen before candidate scores. All original per-clip graphword counts
are unchanged before weighting, verified on all 493 clips. All variants below are
scored on those same 493 clips, without changing rejection masks between methods.

| Profile | Ten individual fits, mean V | Ten-fit consensus V |
| --- | ---: | ---: |
| Original source counts | 0.61334 | 0.62138 |
| Reliability weighting | 0.61015 | 0.64303 |
| Global channel/episode-scale balancing | 0.57878 | 0.60769 |
| Reliability + global balancing, primary candidate | 0.58716 | 0.60977 |

The primary combination loses 0.02618 mean V; its paired-seed 95% t interval is
[-0.05064, -0.00172]. Reliability-only individual fits lose 0.00318, with an
interval spanning zero. Thus the primary candidate failed and neither individual
representation is called a verified improvement. The reliability consensus's
positive exploratory difference (+0.02165 vs equal-budget source consensus) is
reported as an ablation signal, not retroactively declared the successful primary.
Feature capture takes 121.4 s wall time / 884.3 s summed worker time; the 30 new
LDA fits take 292.5 s wall time with four workers. The source models are reused.

## Registered Confirmation

The revised hypothesis keeps reliability parameters and source token mass fixed,
omits harmful global balancing and evaluates reliability consensus against source
consensus in four disjoint new ten-seed batches, seeds 10..49. Each method has
the same ten-fit budget per batch. The follow-up acknowledges development-based
method selection; these are new random initializations on the original dataset,
not a never-seen test cohort. Mean gain >=0.01, a positive paired-batch 95% t lower
bound and positive conditional stratified-bootstrap lower bound are predeclared
confirmation checks. The completed new-seed confirmation FAILED:

| Seeds | Original-count consensus V | Reliability consensus V | Difference |
| --- | ---: | ---: | ---: |
| 10..19 | 0.64192 | 0.64731 | +0.00539 |
| 20..29 | 0.64700 | 0.61662 | -0.03038 |
| 30..39 | 0.66151 | 0.64998 | -0.01153 |
| 40..49 | 0.65828 | 0.63804 | -0.02024 |

The mean difference is -0.01419 (paired-batch 95% t interval -0.03831..0.00993).
The stratified paired bootstrap, conditional on this cohort and fitted models,
has interval -0.02502..-0.00335. Three of four batches lose quality and none of the
predeclared gain checks passes. The exploratory seed-0..9 signal was not confirmed.
All 80 new fits and scores are retained in
`outputs/reliability_consensus_confirmation_v2/results.json`. Neither v1 nor v2
is a verified improvement. Do not choose the first positive batch or retroactively
present the original-count ensemble control as the successful candidate.

## Foreground/Background Extension: Failed V3

The versioned `BACKGROUND_EXTENSION.md` describes a new source-derived hypothesis:
jointly infer one common background topic and eleven activity topics, with a
background word prior based only on corpus frequency and squared document
prevalence. All original tokens and the source word bank are retained. This is
not another selected paper. A separate pinned engine environment is required
for asymmetric word priors; its original source seed-1 fit exactly matches the
saved source distributions before the experiment begins.

| Profile, all original 493 clips | Mean V, new seeds 50..59 |
| --- | ---: |
| Original source Gibbs engine | 0.61366 |
| Same-engine eleven-topic control | 0.62236 |
| Uniform-background, matched capacity and prior mass | 0.58724 |
| Ubiquity-informed background, primary candidate | 0.55675 |

The primary candidate fails every gain check: mean differences vs source -0.05692
(paired 95% t interval -0.07761..-0.03622), same engine -0.06562
(-0.08197..-0.04926), and uniform-background control -0.03049
(-0.04890..-0.01208). Conditional bootstrap vs same engine is
-0.07850..-0.04356. Equal iterations are not equal CPU time; the complete forty-fit
and scoring workflow takes 196.6 s wall time with four workers. No best seed or
favorable control is promoted as the successful candidate.

An independent audit loads all thirty native engine models, checks their actual
priors/distributions and all forty saved predictions, and recomputes the metrics
and paired intervals. All methods score 493 clips and have eleven active clusters.
Ten additional focused model tests pass in the isolated environment. The source
environment and v1/v2 artifacts remain unchanged.

Inspection recovers 34 source graphwords from four original clips, preserving
their complete histograms and verifying each hash. Eleven of the twelve dominant
background words contain only Away/QTC 0,0 relations; one is Near/QTC 0,0. The
intended common/static bias exists, but it did not yield better activity clusters.
These graphs still identify objects: commonness does not establish irrelevance.
The precise cause of the loss is unresolved. Both the numeric failure and the
inspectable learned patterns are retained, not used to justify post-hoc tuning.

## Global Temporal Graphlets: V4 And V5 Not Confirmed

`TEMPORAL_EXTENSION.md` implements a source-derived representation change, not a
fourth baseline paper. Source graphlets already encode local Allen order. V4
additionally retains their occurrence position in four relative frame-clock
phases within the complete original clip. Static context is retained; deterministic
per-word integer allocation exactly conserves all original graphword margins and
164,069 tokens. The enlarged vocabulary uses eta rescaling so total prior mass
remains 86.25 per topic. Intended static fraction 0.5 becomes 0.61458 after rounding.
The source 493-clip observations and 2,875-word bank are unchanged.

Forty fits at new seeds 60..69 give the following all-493 mean V-measures:
source 0.61246; phase-only ablation 0.62056; shuffled static/phase control 0.60346;
true static/phase primary 0.61785. Primary gain vs source is +0.00540, paired-seed
95% t interval [-0.01686, +0.02765], conditional bootstrap [-0.00365, +0.01584].
The paired interval vs shuffled control also contains zero. Original V4
individual-fit gain checks fail; the best ablation never replaces the primary.

The post-hoc ten-fit consensus on the same development seeds has V 0.65231 vs
equal-budget source 0.62528 and shuffled 0.62209. This is explicitly exploratory.
V5 freezes the unchanged primary representation and consensus procedure before
four new ten-seed batches and four new independent shuffle realizations. Source,
true-time and shuffled profiles each get the same ten-fit budget per batch.
All 120 fits and 12 label-free consensuses are saved before labels enter scoring.

| Seeds | Source consensus V | Shuffled consensus V | True-time consensus V |
| --- | ---: | ---: | ---: |
| 70..79 | 0.64605 | 0.63486 | 0.64400 |
| 80..89 | 0.64941 | 0.62613 | 0.65105 |
| 90..99 | 0.62901 | 0.65363 | 0.64188 |
| 100..109 | 0.63742 | 0.65457 | 0.65301 |
| Mean | 0.64047 | 0.64230 | 0.64749 |

Mean V gain vs source is +0.00702, paired-batch 95% t interval
[-0.00657, +0.02060], conditional bootstrap [-0.00614, +0.01819]. Gain vs shuffle
is +0.00519, paired interval [-0.01976, +0.03014], bootstrap [-0.00336, +0.01183].
None of the six predeclared gain checks passes. A small positive point estimate
is not verified improvement. The original V4 failure and exploratory scores stay
visible; new-seed confirmation does not retroactively change them.

Independent interval/rounding reconstruction matches all V4 features and four
V5 shuffle matrices. Posterior integer sufficient statistics match actual token,
word, alpha and eta margins for all 40 V4 and 120 V5 fits (maximum residual below
1e-8). All 12 V5 consensuses, medoids, label-free weights and topic permutations
are independently reconstructed. Original scoring labels are reparsed from bytes;
full-493 metrics, paired intervals and 1,000-resample bootstraps match exactly.
V4 feature extraction takes 210.0 s, model/scoring 452.2 s; V5 workflow 801.4 s
with four model workers. Equal iterations are not equal CPU/memory cost.

All 83 source/earlier-extension/temporal tests pass together in the relocated
folder. A fresh vid1 interval capture/encoding and a fresh all-493 primary
seed-60 fit there match saved outputs exactly, with no labels read, ROS or original
project imports. This execution reuses full-cohort features and declared installed
dependencies; it does not repeat all-493 extraction or acquisition in that copy.

These are transductive original-cohort experiments, not held-out recognition or
independent participant validation. Whole-clip phase normalization is not causal
online inference. The shuffle perturbs position/duration association and integer
allocation, so it is not a pure causal chronology test. No verified gain is claimed.

## Graphlet Manifold Refinement: Positive V7 Confirmation

V6 tests a new source-derived word/topic neighborhood fusion and fails: primary
V 0.66325 vs source consensus 0.65789 and word-only 0.69794. It is not called a
successful primary. Following this disclosed feedback, V7 keeps the word-only
ablation's parameters unchanged and replaces the final LDA learner in the
**improved method**, not in the faithfully reproduced baseline. Source QSR
graphlets, original observations, df>=6 bank and known K=11 stay fixed. The method
builds a locally scaled union 23-neighbor graph of normalized source TF-IDF,
then applies standard normalized-Laplacian spectral clustering and cluster_qr.
No globally new spectral algorithm or new baseline paper is claimed.

| New source seeds | All-493 source consensus V | Primary graph V | Gain |
| --- | ---: | ---: | ---: |
| 120..129 | 0.63729 | 0.69794 | +0.06065 |
| 130..139 | 0.60039 | 0.69794 | +0.09755 |
| 140..149 | 0.64048 | 0.69794 | +0.05746 |
| 150..159 | 0.62240 | 0.69794 | +0.07554 |
| Mean | 0.62514 | 0.69794 | +0.07280 |

Paired-batch 95% t interval is [+0.04371, +0.10190], conditional stratified
bootstrap [+0.03872, +0.09571]. The same candidate's four eigensolver seeds
give identical cluster partitions; these are numerical checks, not independent
people/datasets. Shuffled graph controls have mean V 0.04399. All six registered
gain checks and the common-cohort gate pass. Forty individual original LDA fits
average V 0.62015. Existing all-493 original LSA diagnostics average 0.64295,
but its original source-threshold reproduction remains unresolved.

Primary H is 0.71725, C 0.67965 and MI 1.61104. All methods score the same 493
clips without model-specific rejection. Do not subtract the primary's full-cohort
score from the source publication's 487-clip score as a controlled improvement.
Source-number alignment and full-cohort improvement are separate comparisons.

The global-bandwidth ablation is stronger, V 0.70489; it is not promoted as the
registered primary. This supports graph-based partitioning over the selected
source LDA baseline, not the necessity/superiority of local bandwidth. Learning
uses no activity labels, but selection after development feedback is disclosed.
No performance claim on unseen people/days or causal online robot inference follows.

Independent reconstruction checks all original feature hashes, all forty source
posterior integer margins, four label-free consensuses and twelve fresh spectral
partitions. Original scoring labels are reparsed from actual bytes; metrics,
paired intervals and 1,000-resample bootstraps match. Current full input rehashing
also confirms all 135,465 original text files and every source histogram. Actual
relocated execution refits the all-493 improved graph and partition exactly,
without labels, ROS or original project imports. Installed declared dependencies
and full-cohort cached graphlets are reused; fresh acquisition/all-493 extraction
is not repeated in the copy.

The prototype export covers all eleven unsupervised clusters and 26 hash-verified
source qualitative graphs, with source histograms preserved while rebuilding six
original clips. It contains representatives and top graphwords, not ground-truth
activity names inserted during learning. Detailed algorithm, ablations and scope
are in `MANIFOLD_EXTENSION.md`. Frozen experiment files stay unchanged; final
verification is a separate review/completion audit.

## Source Table Consistency Check

Table 6.4's 493 labelled clips have true-label entropy 2.246127092589171 nats.
The author's scorer calls standard sklearn homogeneity and mutual information,
for which homogeneity equals MI divided by true-label entropy. Under nearest
two-decimal rounding, a reported homogeneity of 0.66 implies MI in
1.471213..1.493675; reported MI 1.46 permits 1.455..1.465. Even conservative closed
rounding envelopes do not overlap (gap 0.006213 nats).

Thus Figure 6.13a's LSA homogeneity, MI and fixed 493-clip class distribution
cannot all hold under that metric and rounding protocol. The identity also holds
for averages over a fixed cohort. At least a table entry, scoring cohort or metric
protocol differs; this does not identify which, prove the public-code rejection
mask produced the table, or certify our implementation. The calculation must not
be applied to LDA's smaller, unknown original scored subset. Original reproduction
gates remain unchanged. Both source pages were checked visually, not just by OCR.

## Evidence And Scope

- `source_manifest.json`: exact supplied source, author commits and data identity.
- `outputs/observation_acquisition.json`: 135,465 text-member CRC recovery audit.
- `outputs/author_2017/features_summary.json`: full feature dimensions/signature.
- `outputs/author_2017/lsa_results.json`: every seed and metric.
- `outputs/author_2017/reproduction_audit.json`: parsed-frame/coverage gates,
  all-cohort diagnostic and rejected clip IDs/class counts for every run.
- `outputs/lda_control/plan.json`, `results.json`, `contract_audit.json`: frozen
  source LDA control, all ten runs and independently checked source parameters.
- `outputs/svd_version_audit/results.json`: paired old/current SVD checks.
- `outputs/author_history_audit.json`: historical LSA default/acceptance checks.
- `outputs/source_metric_consistency.json`: reproducible rounding/entropy audit
  with explicit assumptions and limits, not an attribution of the discrepancy.
- `outputs/preprocessing_audit.json`, `qsr_contract_audit.json`: original-function
  and effective-parameter checks across the complete source observations.
- `outputs/lda_control/reproduction_review.json`: qualified approximate reproduction.
- `outputs/reliability_scale_consensus_v1/results.json`: failed primary candidate
  and all its fixed-cohort ablations, including the exploratory consensus signal.
- `outputs/reliability_consensus_confirmation_v2/results.json`: all independent
  new-seed confirmations, equal-budget controls and negative gain checks.
- `vendor/qsrlib/provenance.json`: original and actual compatibility-port hashes.
- `outputs/pipeline_verification.json`: all 493 current observation/label digests
  match the frozen inputs; source models and candidate inputs remain unchanged.
- `outputs/foreground_background_v3/{plan.json,results.json,independent_audit.json}`:
  registered v3, every control/seed and independently inspected native models.
- `outputs/foreground_background_v3/inspectable_graphwords.json`: actual source
  graphs underlying dominant background and fixed-seed foreground words.
- `outputs/foreground_background_v3/portability_fit_check.json`: fresh all-493
  candidate fitting after relocation, with exact saved probability/prediction
  agreement, no labels read and no original project-code imports.
- `outputs/global_temporal_graphlets_v4/{plan.json,results.json}`: frozen temporal
  representation and every fixed-cohort individual-fit comparison.
- `outputs/global_temporal_graphlets_v4/{features_independent_audit.json,models_independent_audit.json}`:
  independently reconstructed intervals/rounding and 40 posterior/score checks.
- `outputs/global_temporal_graphlets_v4/exploratory_consensus.json`: disclosed
  development-only consensus; not a replacement primary result.
- `outputs/temporal_consensus_confirmation_v5/{plan.json,results.json,independent_audit.json}`:
  120 new equal-budget fits, four new shuffles, 12 consensuses and negative gain decisions.
- `outputs/global_temporal_graphlets_v4/portability_fit_check.json` and
  `outputs/temporal_suite_83.log`: fresh relocated temporal execution and all 83 tests.
- `outputs/word_topic_manifold_v6/{plan.json,results.json,independent_audit.json}`:
  failed fusion and disclosed word-only ablation; no retrospective primary switch.
- `outputs/graphlet_manifold_confirmation_v7/{plan.json,results.json,independent_audit.json}`:
  fixed new-seed confirmation, all models/controls and independently recomputed gain.
- `outputs/graphlet_manifold_confirmation_v7/portability_fit_check.json`:
  fresh all-493 improved fitting in the relocated folder, no label/project leakage.
- `outputs/graphlet_manifold_confirmation_v7/inspectable_patterns.json`:
  all discovered clusters and hash-checked original qualitative prototypes.
- `outputs/current_inputs_audit.json`: freshly rehashed source observations,
  reparsed labels and all per-clip original matrix/histogram checks.

The original combined 83 source/earlier-extension/temporal tests pass in the copy;
new graph/model and pipeline integrity tests are included in the manifold suite.
All 95 pass together in the final relocated run (`outputs/manifold_suite_95.log`).
the optional v3 environment has 10 additional model tests. The independent
source/v1/v2 training entry point is `run_pipeline.py`; `--with-manifold` adds the
v6/v7 workflow and verifies its audited current artifacts. V3/v4/v5 use separately
documented runners. The entry point does not require ROS or sibling author repositories. Its full current-input
verification completed successfully. A relocated folder now executes fresh vid1
feature extraction and full-493 source seed-1 LDA fitting with exactly matching
histogram, distributions and masks; its 67 tests also pass. The copy reused the
full-cohort cached features and installed declared dependencies; it did not repeat
all-493 extraction or fresh network acquisition. `outputs/portability_check.json`
records these limits. Optional source-code audits remain separate from training.

The selected LDA public-code condition is approximately reproduced, with the
explicit limits above. Initial LSA and exact feature identity remain unresolved.
Versioned experiments v1 through v6 fail and remain visible. The explicitly
refined graphlet-manifold v7 passes controlled gain verification on the original
benchmark. Its scope is original-cohort transductive clustering, not unseen-data
recognition, automatic class-count discovery, continuous segmentation or globally
new spectral theory. Final source/improvement/goal status belongs to the separate
completion audit; historical experiment flags are not rewritten.
The current completion review confirms the requested goal within this explicit
scope (`outputs/goal_completion_review.json`, `COMPLETION_AUDIT.md`). The Vietnamese
supervisor summary is `TOM_TAT_CHO_CO.md`.
