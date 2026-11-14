# V8 — predictive state refinement on original Leeds Kitchen

**The implemented V8 does not meet the registered research-success criteria.** It improves Brier by about 2.19% over its frozen counterpart, but is worse than V7-refit and decoder-only. See the Vietnamese report in `../archive/progress-reports/09_V8/BAO_CAO_V8.md` and exact measurements in `outputs/v2/evaluation.json`.

## Evidence and scope

- Original Leeds segmented skeleton/robot text and author object clusters, DOI [10.5518/86](https://archive.researchdata.leeds.ac.uk/235/). No synthetic benchmark rows. Constructed arrays occur only in explicitly identified unit tests.
- Historical V7 remains in `../research/2026-09-28_spectral-validation` and was not overwritten. Its old V-measure must not be compared directly to the new forecasting Brier.
- 140 completed runs: 14 methods × seeds101–105 × development/final. Final primary cohort: 2,397 windows, 147 clips, 81 recordings; 86 recordings have at least one eligible prefix/horizon. All methods share exactly the same masks.
- No tuning after final evaluation. This is retrospective Leeds validation. CAD-120 was **not** evaluated: original author data could not be retrieved/verified; `references/cad120_status.json` records the missing work.
- `outputs/v1` is an incomplete development attempt: sklearn rejected alpha=1.5. `outputs/v2` uses independent online VB with the same planned priors and is the only version used in the report.

## Entry points

Use the existing environment `D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe`. Exact Python/package versions and source hashes are in `outputs/v2/registration.json`. Thread pools are limited to one thread per worker. No dependency install is required in this workspace.

```powershell
$v8python = 'D:\KLTN\research/2026-09-07_duckworth-reproduction\.venv\Scripts\python.exe'
Set-Location 'D:\KLTN\research/2026-10-26_predictive-structure'
& $v8python test_integrity.py
& $v8python runner.py development --workers 3
& $v8python runner.py final --workers 3
& $v8python evaluate.py
& $v8python instrument.py
& $v8python diagnostics.py
& $v8python clip_clustering.py
```

Existing completed runs are reused, not overwritten. The frozen registration rejects changed model/protocol/source hashes. For a fresh benchmark with identical code, use `reproduce.ps1`; it creates a new sibling directory, copies source/cache (not outputs), and reruns every method without changing existing results. Unit tests, post-hoc analysis and reporting helpers are outside the locked model registration; all delivery files have hashes in `outputs/v2/artifact_manifest.json`.

If the original data are already in the expected `research/2026-09-07_duckworth-reproduction/raw` locations but caches are missing, run `data.py` then `graphlets.py` first. This stage is substantially slower than fitting. Original source URLs/archive hashes are in `../research/2026-09-07_duckworth-reproduction/source_manifest.json`, `raw/objects.json` and `cache/data_manifest.json`; no silent mirror replacement.

## API and temporal boundary

`runner.ContinualExperiment.predict(samples, phase)` receives windows whose `seq` ends at `cut`; it logs active and any pending candidate predictions. `update_completed_recording(samples)` may see that recording's geometric future targets only after its predictions are finished. `snapshot(path)` persists active/candidate parameters, replay, anchor and pending validation state. Resume with `pickle.loads(path.read_bytes())` after importing `ContinualExperiment` into the loading module. Only load trusted local checkpoints.

Prediction logs carry sample ID, horizon, observed frame, training watermark, model version, 15 probabilities, eligible target-frame count and target frequencies. `visible()` strips target fields and full-clip histograms at the model boundary. In benchmark orchestration future targets exist in the evaluator, not the model's predict inputs. Activity names enter only the separate post-hoc clip scorer, after assignments have been saved.

The model uses 16-step windows with stride8; recurrent context resets per window. Batch prediction is equivalent to sequential window encoding, verified by a test. This is not continuous state over an entire raw video. Prefix25/50/75 are separate metrics requiring supplied clip length. Timestamp order is not repaired; numeric frame order is used throughout.

## Recorded adaptations

See `PRIOR_ART.md` for component attribution and departures from published models. Fixed vocabulary/K12 online LDA, QSR/PCA32 Gamma-GWR and the shared geometric decoder are **adapted baselines**, not exact reproduction of the original papers' reported scores.

The frozen V8/Gamma initial representation uses at most64 states and bounded historical memory; V8 has at most128 active states. Every5 eligible recordings, training uses at most80 new windows plus128 replay windows, selected from a deterministic min-hash replay of at most2048 windows and at most16 per recording. The real anchor has226 eligible windows from16 reserved recordings, below its256 cap. The independent audit has12 other recordings. No audit observation is used for fitting, baseline selection, or gates.

New-state proposals choose the supported state with greatest empirical Brier after the provisional update; two-means uses past context only. Each child must have≥5 windows. Candidates can update weights/decoder even when no split is proposed; logs distinguish accepted updates from accepted splits. A five-recording block lacking five **primary-eligible** recordings cannot pass the gate. At stream end, an incompletely validated candidate remains pending.

V7-refit/PCA retain initial full historical training samples plus bounded new windows; completed-clip histograms are used only for clips represented in those samples. This is a growing-history comparator, not memory-budget-matched to V8. Global/Markov/LDA/Gamma decoder updates are immediate every5 recordings; the gated V8 waits5 additional recordings. `v8_no_split` is the closest matched control for splitting. Decoder-only tests the usefulness of maintaining fixed representations with updated future statistics.

## Results and measurement files

| File | Contents |
|---|---|
| `protocol.json`, `outputs/v2/registration.json` | Frozen thresholds, configuration, source/package hashes |
| `outputs/v2/baseline_selection.json` | Development-only choice of V7-refit |
| `outputs/v2/{development,final}/{method}_{seed}/predictions.jsonl.gz` | Every active prediction |
| Same folder, `candidate_predictions.jsonl.gz`, `updates.json` | Shadow predictions, actual gate statistics |
| Same folder, `checkpoint.pkl`, `pending_update.json` | GWR-family resumable checkpoints and unfinished proposal status |
| `evaluation.json`, `results.csv`, `comparisons.csv` | Rescored primary results, paired recording bootstrap, criteria verdict |
| `stratified_metrics.json/.csv` | All method/seed/day/horizon/prefix and robot metrics |
| `instrumentation.json` | 35 checkpoint/audit checks; measured V8 latency, bytes, Windows process memory; audit bootstrap |
| `cohort_audit.json` | Exact masks, excluded clips/recordings and reasons |
| `v8_update_decisions.json`, `failure_cases.json` | Derived readable gate reasons, positive/negative examples |
| `secondary_clip_assignments.json`, `secondary_clip_metrics.json` | Exploratory K11 transductive clip clustering; separate from prediction |

Expected multiclass Brier is `sum(p*p) - 2*dot(p, target_frequency) + 1`, i.e. mean one-hot Brier across future frames, not squared distance to the frequency vector. Average within recording before averaging recordings. CIs use5000 paired recording-bootstrap draws, averaging seeds inside recordings. They describe these retrospective recordings, not new people/kitchens.

`none` is a genuine geometric category; `unknown=-1` is masked out. No unknown frames were found under finite-positive-depth checks. Object success gives zero credit to a `none` decision. `new_object_accuracy_macro` restricts eligible future object mass to objects different from the current region. `none_choice_rate_macro` is an abstention proxy, not a learned confidence rejector.

Runner `initial_fit_seconds` for later GWR variants mostly measures a deep copy of the shared initial model. Do **not** interpret those milliseconds as full training time. Use the separate fresh initialization measurements in `instrumentation.json`. Original runner peak RSS was unavailable (`null`); separate Windows measurements include loaded data and Python/library overhead and are explicitly not per-method training peaks. Snapshot bytes are storage, not RAM. Latency excludes skeleton acquisition and QSR extraction; no end-to-end real-robot latency claim.

## Report

The Vietnamese Markdown report is durable and includes all tables. `../archive/progress-reports/09_V8/report-app` is the same evidence as a local editable report app; serve its entire `dist` directory over loopback. It has not been published or sent to anyone.
