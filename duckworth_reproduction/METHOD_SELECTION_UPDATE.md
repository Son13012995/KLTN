# Learning Variant Selection Within The Same Supplied Thesis

2026-10-06. The selected research document is unchanged: the supplied 213-page
Duckworth 2017 thesis, Chapter 6.2 / Experiment B1. None of the two other supplied
documents is replaced and no fourth research paper is selected.

## Explicit Refinement

Use the source's **QSR graphlets + Gibbs LDA** branch as the foundation for the
candidate reliability/scale/consensus extension. Retain LSA as an unresolved
source reproduction and within-document comparison, with its original acceptance
gates and outputs unchanged. This is an explicit learning-variant decision, not
an automatic promotion of a green control check.

The reason is the research question: LDA represents overlapping activity concepts
as document-topic distributions and can carry ambiguity into a robot's behavior
understanding module. These distributions allow label-free topic alignment and
consensus; relative observation reliability can be propagated through the
source's count representation. LSA's signed left-singular-vector assignment does
not expose such probabilistic activity mixtures. LDA is not claimed to be more
accurate: the source reports a lower V-measure for it, and our all-cohort LSA
diagnostic also exceeds the individual-run LDA mean. The choice prioritizes
upgrade potential and inspectable reproduction, as requested by the user.

## Source Reproduction Evidence And Limits

The original 493 clips and every one of their 67,486 paired pose/robot frames are
local and CRC audited. An independent extraction of the source's preprocessing
functions confirms camera coordinates exactly and map/yaw differences below
1e-12 on every clip. The actual effective QSR configuration, including the shared
graphlet-parameter overwrite, matches the pinned author call site. Source QSR
relation fixtures pass. An independent LDA AST audit confirms K=11, 1,000 Gibbs
iterations, alpha=0.5, eta=0.03, original seed 1, frequency >=6 and strict posterior
threshold >0.3.

The source LDA comparison is V 0.62185 / 486 scored clips vs published 0.63 / 487,
with homogeneity 0.61402 vs 0.62 and completeness 0.62988 vs 0.63. All numeric
tolerances declared before the control fit pass. This is an approximately
reproduced **public-author-code condition**, not bitwise reconstruction of the
original feature matrix or a claim that all thesis prose settings are identical.
Vocabulary sizes still differ by +10 raw words and -1 filtered word. The full
original Python 2 ROS runtime and its exact dependency versions were not executed.

The LSA coverage failure and source-table consistency issue remain visible in
`RESULTS.md`. They are neither relabeled as successful LDA runs nor explained away
by this variant choice. The goals of source reproduction, meaningful improvement
and verification on the original benchmark remain intact.

## Candidate Comparison

The extension's configuration and all inputs/code hashes were frozen before its
new scores. Four profiles use one fixed original vocabulary and the same 493
clips: original counts, reliability weighting, channel/episode-scale balancing,
and their combination. Original per-document integer event mass is preserved.
The source LDA hyperparameters and seeds 0..9 remain fixed. Labels are read only
after all model fits and unsupervised consensus have completed.

Compare representation changes against original LDA on all 493 assignments,
not on independently selected confident subsets. Compare the enhanced consensus
against an original-count consensus with the same ten-fit compute budget. Report
the original posterior-rejection protocol separately for source-number alignment.
The alternative learner itself, pose median filtering, coordinate conversions,
Python compatibility work and deterministic graph IDs are not our improvement.

No candidate outcome or verified improvement is asserted by this selection note.
Selection is not goal completion.

## Explicit Improved-Learner Refinement After V6

V1..v5 have no verified gain; V6's word/topic fusion also fails its original
gates. Its unchanged word-only graph ablation provides a disclosed development
signal. V7 therefore retains the original QSR representation and explicitly
replaces the final LDA learner **in the improved method** with a locally scaled
graph-neighborhood/spectral partitioner. This is not a fourth source or a claim
that an existing source LDA branch is new. The approximately reproduced baseline
remains source Gibbs LDA and its original author-seed protocol.

This choice no longer preserves LDA's probabilistic mixtures in the improved
output; the current contribution is fixed-cohort cluster quality and inspectable
graphlet prototypes, not calibrated topic uncertainty. Standard spectral library
logic is reused. No global algorithmic originality is asserted. V7 freezes the
unchanged V6 word-graph parameters before new seeds/shuffles and passes its
original confirmation gates against source consensus on all 493 original clips.
Global-bandwidth ablation performs better, so local scaling itself is not claimed
as a proven beneficial component. Details, failures and limits are in
`MANIFOLD_EXTENSION.md`; source identity and baseline gates are unchanged.
