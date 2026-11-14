# Duckworth 2017: In-Scope Reproduction

Selected source: the user's supplied 213-page thesis,
`references/notes/2026-09-18_part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf`.
Primary experiment: Chapter 6.2 / B1, Leeds Kitchen robot observations, automatic
object locations and qualitative activity graphlets. The initial LSA run remains
unresolved; an explicit within-document refinement uses Gibbs LDA for improvement
work, recorded in `METHOD_SELECTION_UPDATE.md`. This is not a replacement
2019 journal article, DVSM, AL or the old activity-label EDA.

## Honest Status

Latest: the explicit v7 graphlet-manifold refinement passes same-original-cohort
gain confirmation: V 0.69794 vs new-seed source consensus 0.62514, paired 95%
interval [+0.04371, +0.10190]. It preserves original QSR graphlets and replaces
the final learner, not the supplied paper or faithfully reproduced baseline.
All earlier v1..v6 failures are retained. Standard spectral library logic is
reused; no global novelty or unseen-data claim is made. Local bandwidth is not
claimed necessary: its global-bandwidth ablation scores 0.70489. See
`MANIFOLD_EXTENSION.md` and `COMPLETION_AUDIT.md` for the final verification scope.
The final review confirms the requested three-source selection, approximate source
reproduction and same-benchmark improvement goal within those stated limits.
Supervisor-ready Vietnamese summary: `TOM_TAT_CHO_CO.md`.
The consolidated reading notes, presentation, speaking script and code/evidence
index are in `../archive/progress-reports/`; start at `../README.md`.

The three-source comparison and method selection are made. Source resources have
been recovered, and the original archive has 493 structurally complete clips,
67,486 skeleton frames and 67,486 robot frames. All 493 labels were read; the 11
class counts match source Table 6.4. These are acquisition checks, not a reproduced
model. All 135,465 original text members have now been recovered with ZIP CRC
checks. A standalone graphlet/LSA/LDA pipeline exists. Exact source-feature
identity remains unverified. The full cohort has now run: public-code
LSA mean V-measure is 0.6895 but only 432..434 clips are scored. A separate
all-493 diagnostic gives 0.6429. The same thesis's existing Gibbs LDA control now
gives V 0.62185 on 486 accepted clips vs source 0.63 on 487, with independently
checked source parameters. This is approximate numeric agreement for a control,
not an improvement. Whole-cohort preprocessing and source QSR/LDA contracts now
independently support approximate reproduction of the public-code LDA condition,
with vocabulary and original-runtime limits retained. See `RESULTS.md`.

Reliability/scale weighting and label-free topic consensus are implemented and
ablated on all 493 clips. The combined v1 candidate loses quality. Its exploratory
reliability-consensus signal fails confirmation on four new ten-seed batches:
mean paired V difference -0.01419. Neither v1 nor v2 is a verified improvement.

A third versioned foreground/background hypothesis also fails on new seeds 50..59:
mean V 0.55675 vs source 0.61366 and matched-engine control 0.62236. All forty fits
are independently audited; the actual dominant graphwords are inspectable. This
branch is documented in `BACKGROUND_EXTENSION.md` and runs in its own declared
environment because the asymmetric-prior library needs NumPy 1.x. It does not
change the selected paper, original observations or frozen earlier experiments.

The fourth temporal-representation experiment and its fifth consensus confirmation
are now complete and also fail their predeclared gain checks. Four new equal-budget
confirmation batches give mean V 0.64749 vs source consensus 0.64047 and shuffled
consensus 0.64230; both difference intervals contain zero. Independent audits
reconstruct all 120 confirmation fits/12 consensuses and their negative decisions.
These are new initializations/shuffles on the original cohort, not unseen data.
See `TEMPORAL_EXTENSION.md`; its separate commands below use the original environment.

The actual three-source comparison and evaluation gates are included in
`METHOD_COMPARISON.md` and `BENCHMARK_PROTOCOL.md`.
The out-of-scope indoor DVSM/AL workbench was removed during the reviewed cleanup;
its prior existence does not constitute an experiment on Rashidi 2007.

## Original Resources

- Author thesis code: https://github.com/PDuckworth/thesis_repo,
  commit `1269d134fdf398f0755265e06aedf67bbcd9148d` (2017-07-31).
  Unmodified reference checkout: `../references/notes/2026-09-18_part1/reference/thesis_repo`.
- Original robot data DOI 10.5518/86:
  https://archive.researchdata.leeds.ac.uk/235/ (CC BY 4.0).
  The public segmented release used here has 493 activity clips, paired pose/robot
  observations and object locations. The record describes 44 clusters but the ZIP contains 45 cluster
  text files; the author's 14 selected IDs and centroids are recovered exactly.
- QSRLib is the source's domain library. Its version and graphlet behavior must
  be tested before extracting benchmark features. Author fork recovered at commit
  `146cc39356290498d232fde47ecf71fa919f20e6` (2017-05-13), MIT, in
  `../references/notes/2026-09-18_part1/reference/strands_qsr_lib`. The thesis experiment package declares
  `TODO` as its license; no permission to redistribute it is assumed.
  The MIT library and original test fixtures are bundled in `vendor/qsrlib` with
  compatibility changes and per-file provenance recorded separately.

## Data Preflight

Use Python 3.12 and an isolated environment. The data utility downloads the ZIP
directory and optional labels/sample text observations with HTTP byte ranges;
it does not download RGB frames or reinterpret activity labels as observations.
Archive reading uses `remotezip`/Python `zipfile`, not a new ZIP parser.

After installing the declared environment, `run_pipeline.py` is the independent
entry point. It acquires missing original text data, runs original LSA/LDA and
registered v1/v2 candidates, and verifies their current input digests/frozen plans.
With `--with-manifold` it also runs/reuses v6 development and v7 confirmation,
checks independent audits and verifies every recorded model/partition hash.
It does not automatically run optional v3/v4/v5 branches. It needs
no ROS or sibling author checkout. Completed frozen experiments are reused rather
than overwritten. A completed run does not imply a positive research result.

The current full input check passes: all 493 clip observation digests and all
scoring-only label digests match the frozen original-data artifacts, and source
models/candidate inputs are unchanged. Evidence is in
`outputs/pipeline_verification.json`. All 67 unit tests pass. These checks do not
turn a failed candidate into an improvement. A relocated-folder execution now
passes: fresh vid1 graphlet extraction is identical, and a fresh 493-document
source seed-1 LDA fit exactly matches the saved distributions and masks. All 67
tests also pass in that copy. Evidence and limits are in
`outputs/portability_check.json`: cached full-cohort features and the declared
installed dependency environment were reused; fresh network acquisition and
all-493 feature rebuilding were not repeated in the copy. Optional author-source
audits still require the separate reference checkout, unlike the training entry point.

The temporal branch also passes actual relocated-folder execution: fresh vid1
occurrence intervals/encoding and a fresh all-493 primary seed-60 fit match exactly.
No labels, ROS or original project-code imports are used. The same cached-feature
and reused-dependency limits apply. Evidence is in
`outputs/global_temporal_graphlets_v4/portability_fit_check.json`.
Sixteen temporal/audit tests pass in addition to the 67 earlier tests; all 83 also
pass together in the relocated folder (`outputs/temporal_suite_83.log`). The earlier
combined 80-test suite is retained separately.

The final improved graphlet-manifold branch executes freshly on all 493 cached
source documents after relocation, with exactly matching affinity/partition and
no label or original-project imports. The relocated complete pipeline with
`--with-manifold` finishes and verifies all input/model hashes. All 95 source,
temporal, manifold and pipeline-integrity tests pass together there. Evidence:
`outputs/graphlet_manifold_confirmation_v7/portability_fit_check.json`,
`outputs/relocated_pipeline_verification.json` and `outputs/manifold_suite_95.log`.
The temporary relocated copy was removed in the 2026-10-07 cleanup, not these
execution records. Historical paths in the JSON logs identify that past run.
For a fresh baseline/improvement fit without overwriting frozen experiments, use
`../tools/replay_baseline_and_improvement.py`; its latest independent replay is
recorded in `../_audit/fresh_replay/results.json`. This reuses cached features.

```powershell
.\.venv\Scripts\python.exe run_pipeline.py --with-manifold --workers 8 --model-workers 4
.\.venv\Scripts\python.exe run_pipeline.py --with-manifold --verify-only
.\.venv\Scripts\python.exe run_pipeline.py --workers 8 --model-workers 4
.\.venv\Scripts\python.exe run_pipeline.py --verify-only
```

Optional temporal experiments and their independent audits:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests_temporal -v
.\.venv\Scripts\python.exe run_temporal.py --workers 8 --model-workers 4
.\.venv\Scripts\python.exe scripts/audit_temporal_features.py
.\.venv\Scripts\python.exe scripts/audit_temporal_models.py
.\.venv\Scripts\python.exe run_temporal_confirmation.py --workers 4
.\.venv\Scripts\python.exe scripts/audit_temporal_confirmation.py
```

Run optional scripts from this project's directory. Frozen models/features are
reused; preserve their plans and outputs. `analyze_temporal_consensus.py` records
the disclosed exploratory v4 consensus, not a replacement for the failed primary.
For a fresh folder with no v4 exploratory file, run that script between v4 and v5.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts\audit_leeds.py
.\.venv\Scripts\python.exe scripts\audit_leeds.py --read-labels --sample-clips 1
.\.venv\Scripts\python.exe scripts\verify_leeds_cohort.py
.\.venv\Scripts\python.exe scripts\download_observations.py
.\.venv\Scripts\python.exe scripts\download_objects.py
.\.venv\Scripts\python.exe scripts\record_vendor.py
.\.venv\Scripts\python.exe run_baseline.py --workers 8 --features-only
.\.venv\Scripts\python.exe run_baseline.py --workers 8
.\.venv\Scripts\python.exe scripts\audit_reproduction.py
.\.venv\Scripts\python.exe run_lda_control.py --workers 4
.\.venv\Scripts\python.exe scripts\audit_source_metrics.py
```

`outputs/leeds_inventory.json` records archive identity, clip/file inventory,
optional label counts and readiness gaps. `raw/sample/` contains optional original
text samples. Different subset sizes are acquisition diagnostics, never B1 scores.
The utility also accepts a local original ZIP through `--archive` for offline use.
The optional cohort verifier parses the pinned author clip/date dictionary without
executing author code. Pass `--author-code PATH` when the reference checkout is
elsewhere. Matching IDs/dates/counts does not prove that all pose contents or the
resulting feature matrix match the original experiment.

An already acquired folder can run tests, vendor verification and the baseline
without ROS or sibling code checkouts. Only the optional author-cohort audit needs
the reference checkout in this sequence. Labels enter the final scoring stage, never feature
extraction. Cache reuse checks source/configuration and current observation file
digests. `--limit N` saves diagnostics separately under `outputs/author_2017/smoke_N`.
LSA uses source log-TF/log-IDF and signed `argmax(U)`, not LSA plus k-means.
Ten seeds and score acceptance intervals were declared before scoring; a close
score alone does not resolve the source/text configuration differences.

The first two optional commands below audit call sites and history and require
the pinned author checkout. They read source without running ROS or altering
that checkout. The third uses the bundled legacy SVD dependency port:

```powershell
.\.venv\Scripts\python.exe scripts\audit_lda_contract.py
.\.venv\Scripts\python.exe scripts\audit_author_history.py
.\.venv\Scripts\python.exe scripts\audit_svd_versions.py
```

The SVD audit uses bundled BSD-licensed sklearn 0.17.1 functions solely to test
dependency compatibility. It is not a new baseline. Original source-table
inconsistencies are recorded with their assumptions, never silently repaired.

## Verified Scope And Limits

Exact feature identity and initial LSA coverage remain unresolved. The explicitly
selected public-code Gibbs LDA condition has near-source results, V 0.62185 vs
0.63, not activity-recognition accuracy. Versioned experiments v1 through v5
have no confirmed gain; v6 fusion also fails. The explicitly refined v7 graphlet
manifold passes fixed-cohort gain checks and independent verification. Historical
negative experiments are not rewritten. Source-vocabulary identity and initial
LSA remain unresolved but are not claimed as the selected LDA reproduction.
Known K=11 and manually segmented clips remain source assumptions. Population
generalization, continuous segmentation, calibrated LDA uncertainty in the new
partitioner and online deployment are not demonstrated by this experiment.

For the improved workflow alone, the declared main environment suffices:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests_manifold -v
.\.venv\Scripts\python.exe run_manifold.py --workers 4
.\.venv\Scripts\python.exe scripts/audit_manifold.py
.\.venv\Scripts\python.exe run_manifold_confirmation.py --workers 4
.\.venv\Scripts\python.exe scripts/audit_manifold_confirmation.py
.\.venv\Scripts\python.exe scripts/export_manifold_patterns.py
```

Frozen source/improvement models and plans must be preserved; source audits using
the optional author checkout are not required by training or the independent
new-model audit. Historical `goal_complete=false` experiment records reflect their
pre-completion status, not the final review in the scope manifest/completion audit.
