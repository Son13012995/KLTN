# Global Temporal Graphlets: Registered V4

Baseline remains the supplied Duckworth 2017 thesis, Chapter 6.2 B1, original
Leeds robot observations and QSR graphlets + Gibbs LDA. This does not select a
fourth paper. The supplied LP-Mine document's use of temporal annotations is a
conceptual motivation, not a claim that GPS preprocessing or LP-Mine was reproduced
on indoor data. Earlier failed v1/v2/v3 experiments remain unchanged.

## Scientific Hypothesis

The original graphlets already contain local Allen episode order, up to the
source maximum of four episodes. They are not atemporal graphs. What the source
histogram loses is the position of each occurrence within the whole activity clip.
Retaining relative global time may help distinguish activities with similar
qualitative interactions in different phases. It may also overfit manual clip
boundaries; this is a hypothesis, not an established advantage for an online robot.

The v3 loss suggests common/static object context cannot simply be assumed
irrelevant. V4 retains that context while adding time, without reweighting away
existing graphwords, replacing observations or using activity labels in learning.

## Representation

Observe the author's actual selected episode IDs using the existing tested AST
callback. For each occurrence, take the hull [minimum episode start, maximum
episode end] on the original clip frame clock. Do not use the source's cumulative
graphlet_timepoints metadata. Original graph hashes and enumeration are unchanged.
Verify captured counts against the frozen source histogram on every clip.

Partition the clip's frame clock into four equal relative phases, not wall-clock
seconds. Treat an inclusive
frame interval [s,e] as [s,e+1); distribute its one occurrence mass among phases
in proportion to interval overlap, divided by e-s+1. Long intervals never get
additional occurrence mass simply because they last longer.

Freeze the same source df>=6 vocabulary, 2,875 words. The primary representation
combines static and phase-annotated occurrences with intended mass 0.5/0.5. Convert
fractional counts with deterministic largest remainders **per graphword**, so
summing all static/phase copies exactly recovers every original graphword count
in every clip. Stable ties prefer the static block then earlier phases. This can
leave rare singleton occurrences static; report actual static/phase masses rather
than claiming the rounded matrix is exactly 50/50. All zero columns remain part
of the declared word bank; no model-specific frequency filter drops occurrences.

Keep source K=11, alpha=0.5, 1,000 Gibbs iterations and original integer-count
engine. To control the expanded word-bank prior, set augmented eta = source eta
times original vocabulary width / augmented width. Each topic retains total
word-prior mass 86.25, and each document retains exactly its original token mass.

## Controls

New seeds 60..69 fit four profiles on the same complete 493 clips:

- `source`: original graphlet counts and original Gibbs LDA.
- `phase4_only`: global phase annotation without the static block, an ablation.
- `static_phase4_shuffled`: the same static/phase representation but randomly
  permute occurrence intervals among graphwords within each clip before encoding.
- `static_phase4`: the primary true-time candidate.

Shuffling uses a fixed declared seed plus numeric clip ID. Before integer rounding,
it preserves graphword and phase-occupancy marginals while breaking their temporal
association. After rounding, graphword marginals remain exact, but phase margins
can shift slightly. Candidate and shuffled control have identical dimensions,
token budgets, alpha and total word-prior mass. This control tests temporal signal,
not just added vocabulary capacity or changed smoothing. Interval permutation
breaks position/duration association, not solely chronological order; integer
rounding can also change static/phase proportions. Do not claim a pure causal
order test. One shuffled realization
is a development control, not evidence of robustness to all random permutations.

## Evaluation And Commands

Config, code/source hashes and environment are frozen in
`outputs/global_temporal_graphlets_v4/plan.json` before feature extraction/scoring.
Labels first enter after all feature matrices and models are saved. V-measure,
homogeneity, completeness and MI are scored on all 493 clips; rejection scores
are diagnostic only. No best seed or favorable ablation replaces the primary.

V4 requires mean V gain >=0.01 and positive paired-seed 95% t lower bounds against
both source and shuffled control, plus a positive conditional stratified-bootstrap
lower bound against source. Any exploratory follow-up must separately register
new model seeds and new shuffle realizations. This remains transductive clustering on manually
segmented original clips, not held-out recognition or continuous segmentation.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests_temporal -v
.\.venv\Scripts\python.exe run_temporal.py --features-only --workers 8
.\.venv\Scripts\python.exe run_temporal.py --workers 8 --model-workers 4
```

The main declared environment and acquired original data suffice; no new
dependency environment, ROS or author checkout is required. Source caches and
earlier models are never overwritten.

## Completed V4 Results: Not Verified

All 493 clips were freshly captured: 67,486 frames and 198,230 raw graphlet
occurrences. Source byte digests and every original histogram match. Every
representation retains all 164,069 filtered tokens and every per-clip source
graphword margin. Intended static mass is 0.5; the rounded primary representation's
actual static fraction is 0.61458. Source width is 2,875, phase-only 11,500 and
mixed 14,375. Feature extraction takes 210.0 s wall time.

| Profile | Mean V, ten individual fits, seeds 60..69 |
| --- | ---: |
| Source | 0.61246 |
| Phase-only ablation | 0.62056 |
| Shuffled static/phase control | 0.60346 |
| True static/phase, primary | 0.61785 |

Primary gain vs source is +0.00540, paired-seed 95% t interval
[-0.01686, +0.02765]; conditional bootstrap [-0.00365, +0.01584]. Gain vs shuffle
is +0.01439 but its paired interval also contains zero. V4 FAILS its original
individual-fit gates. The forty-fit/scoring workflow takes 452.2 s wall time.
Independent reconstruction matches all feature matrices; independent posterior
checks recover valid integer topic counts and recompute every saved score/interval.

Post-hoc ten-fit consensus gives V 0.65231 for the unchanged primary representation,
vs 0.62528 for source consensus and 0.62209 for shuffled consensus. Phase-only
consensus is 0.65659 but never replaces the registered primary. This one development
batch is exploratory, not a verified gain or a retroactive change to V4's gates.

## Completed V5 Confirmation: Failed

After the disclosed exploratory feedback, `configs/temporal_consensus_v5.json`
registers the unchanged static/phase representation, four new disjoint ten-seed
batches (70..79, 80..89, 90..99, 100..109) and four new shuffle seeds
(20261010..20261013). Source, true-time and shuffled methods each get ten fits
per batch. Labels enter only after all 120 fits and 12 label-free consensuses
are saved. Require mean gain >=0.01, positive paired-batch 95% t lower bound and
positive conditional-bootstrap lower bound against both controls.

| Seeds | Source consensus V | Shuffled consensus V | True-time consensus V |
| --- | ---: | ---: | ---: |
| 70..79 | 0.64605 | 0.63486 | 0.64400 |
| 80..89 | 0.64941 | 0.62613 | 0.65105 |
| 90..99 | 0.62901 | 0.65363 | 0.64188 |
| 100..109 | 0.63742 | 0.65457 | 0.65301 |
| Mean | 0.64047 | 0.64230 | 0.64749 |

Mean gain vs source is +0.00702, paired interval [-0.00657, +0.02060], conditional
bootstrap [-0.00614, +0.01819]. Gain vs shuffle is +0.00519, paired interval
[-0.01976, +0.03014], bootstrap [-0.00336, +0.01183]. None of the six gain checks
passes. The development consensus signal is NOT confirmed. All results remain
in `outputs/temporal_consensus_confirmation_v5/results.json`; wall time is 801.4 s
with four model workers, including shuffle construction and scoring.

`scripts/audit_temporal_confirmation.py` independently reconstructs four shuffle
matrices and all 12 consensuses, checks all 120 posterior sufficient statistics
against actual feature/alpha/eta margins, reparses original label bytes, recomputes
all metrics, paired intervals, 1,000-resample bootstraps and negative decisions.
Maximum posterior integer residual is 9.90e-10. The audit is saved separately in
`outputs/temporal_consensus_confirmation_v5/independent_audit.json`.

Sixteen temporal/audit tests pass. All 83 source/earlier-extension/temporal tests
also pass together in the relocated folder (`outputs/temporal_suite_83.log`).
An actual relocated folder reproduces fresh vid1 source intervals and encoding,
then a fresh all-493 primary seed-60 fit exactly, without reading labels or importing
original project code. `portability_fit_check.json` records that this check reuses
full-cohort cached features and declared installed dependencies; it does not
repeat all-493 raw extraction or fresh acquisition in the copy.

```powershell
.\.venv\Scripts\python.exe scripts/audit_temporal_features.py
.\.venv\Scripts\python.exe scripts/audit_temporal_models.py
.\.venv\Scripts\python.exe run_temporal_confirmation.py --workers 4
.\.venv\Scripts\python.exe scripts/audit_temporal_confirmation.py
```

The phases require the complete manually segmented clip's length, so this is not
causal online inference. New seeds/shuffles do not constitute unseen-data validation;
bootstrap intervals are conditional on this original cohort and its fitted models,
not population-generalization guarantees or independent participant validation.
No verified improvement, global algorithmic novelty or goal completion is claimed.
