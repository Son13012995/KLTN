# Foreground/Background Activity Model: Registered V3

This extends QSR graphlets + Gibbs LDA from the supplied Duckworth 2017 thesis,
Chapter 6.2 B1. No fourth research paper replaces the baseline. The original 493
Leeds clips, frozen graphwords and original document occurrence masses are reused.
V1 and V2 failures remain in their own folders. Global literature novelty is not
claimed; a verified improvement and a defensible thesis contribution remain open.

## Hypothesis And Model

The retained vocabulary has 2,875 words and 164,069 occurrences. Fifteen words
appear in more than half the clips; the twenty most frequent account for 26.315%
of tokens. These are unlabeled statistics, not evidence that every common word
is semantically irrelevant. Instead of discarding/reweighting observations, infer
one shared background topic jointly with the eleven source activity topics.

For source count matrix X, define p_bg(w) proportional to corpus token frequency
times (document frequency / 493)^2. Each activity topic retains symmetric eta
0.03. The background word prior is eta + tau * p_bg(w), where tau = 10 * V * eta.
All document-topic alpha entries stay 0.5; hyperparameter optimization is disabled.
Fit 1,000 Gibbs iterations with one thread per fit. Background assignment is
latent, not a separate labelled activity. Normalize the first eleven document
topic probabilities for clustering and retain the background mass for inspection.
This is an empirical-Bayes asymmetric-prior model, not a new hand-written sampler.

The source library `lda` does not expose topic-specific word priors. Use the
documented `tomotopy.LDAModel.set_word_prior` API in a separate pinned environment:
https://bab2min.github.io/tomotopy/v0.13.0/en/#tomotopy.LDAModel.set_word_prior
https://pypi.org/project/tomotopy/0.13.0/
These are implementation dependencies, not selected research papers. Its Windows
wheel needs NumPy 1.x; the existing source/v1/v2 environment is left untouched.
A seed-1 source refit must exactly match saved source distributions before v3 runs.

## Controls And Gates

At new seeds 50..59, fit four profiles on identical counts:

- `source_lda`: the original source Gibbs engine and parameters.
- `engine_11`: unmodified symmetric eleven-topic LDA in the new engine.
- `background_uniform`: twelve topics, the same background prior mass and alpha
  as the candidate, but uniform background word prior.
- `background_ubiquity`: the primary candidate; twelve topics with p_bg above.

The latter two both output eleven foreground activity clusters. The uniform
control separates background capacity/concentration from corpus-informed prior
shape. Iterations/tokens match; equal iterations are not equal CPU time, so report
actual fit runtimes. No favorable control is retroactively renamed our improvement.

`configs/background_v3.json`, dependency versions and code/input hashes are frozen
before v3 scores. Training, prior construction and profile/seed selection never
read activity labels. Labels first enter scoring after every fit is saved.
Primary scores cover the same complete 493 clips, without model-specific rejection.
The >0.3 scores are secondary diagnostics, not an alternative success criterion.

The candidate must gain >=0.01 mean V over both the source and same-engine baseline,
with positive paired-seed 95% t lower bounds; beat the uniform-background control
with a positive paired interval; and have a positive conditional paired stratified
bootstrap bound against the same-engine baseline. New seeds remain the same
transductive dataset, not held-out generalization. A positive development outcome
still needs independent new-seed confirmation. Tests alone are not a gain.

## Independent Commands

```powershell
python -m venv .venv-background
.\.venv-background\Scripts\python.exe -m pip install --only-binary=:all: -r requirements-background.lock
.\.venv-background\Scripts\python.exe -m unittest discover -s tests_background -v
.\.venv-background\Scripts\python.exe run_background.py --workers 4
```

The acquired original feature matrix and saved source seed 1 are prerequisites;
`run_pipeline.py` builds them in the independent main environment. Neither v3
training nor the main pipeline needs ROS or a sibling author-code checkout.

## Status

Ten focused model tests pass. All forty original-benchmark fits completed; an
independent audit loads the native models and verifies applied word priors,
saved distributions, unchanged tokens and all-493 metrics/paired intervals.

| Profile | Mean V, seeds 50..59 | Population SD |
| --- | ---: | ---: |
| Original source engine | 0.61366 | 0.01818 |
| Same-engine eleven-topic control | 0.62236 | 0.00966 |
| Uniform-background capacity/prior-mass control | 0.58724 | 0.01939 |
| Ubiquity-informed background, primary | 0.55675 | 0.01576 |

The candidate fails all gain checks. Paired mean differences and 95% t intervals:
source -0.05692 [-0.07761, -0.03622]; same engine -0.06562
[-0.08197, -0.04926]; uniform background -0.03049 [-0.04890, -0.01208].
Conditional bootstrap against the same-engine baseline is [-0.07850, -0.04356].
All models still output eleven active clusters; failure is not caused by dropping
clips or collapsing to fewer clusters. No positive-only follow-up is needed for
this failed hypothesis, and no hyperparameter sweep is relabelled confirmation.

Mean background probability is 0.22101, versus 0.08030 in the uniform control.
Recovering 34 original hashed graphs from four label-blind selected clips verifies
their exact source histograms. Eleven of the top twelve mean-background words
contain only Away/QTC 0,0 spatial relations; the remaining word is Near/QTC 0,0.
Object identities remain present. This supports the intended common/static bias,
not the assumption that these patterns are irrelevant to activity discrimination.
The loss could involve removing useful context or the chosen soft-prior model;
its precise causal explanation is not established.

Full evidence: `outputs/foreground_background_v3/results.json`,
`independent_audit.json`, `inspectable_graphwords.json` and all native model files.
The candidate also refits after relocation: a fresh all-493, 1,000-iteration
seed-50 fit exactly matches all saved foreground/background distributions and
predictions, without reading labels or importing the original project. Its ten
tests pass in that copy. `portability_fit_check.json` records reuse of original
cached features and declared installed dependencies; portability is not a gain.
The forty-fit/scoring workflow takes 196.6 s wall time with four workers; summed
fit times are source 374.3 s, same-engine 94.0 s, uniform 97.3 s, primary 97.1 s.
Library speed alone is not a methodological gain. No fourth baseline is selected.
`improvement_verified` and `goal_complete` remain false.
