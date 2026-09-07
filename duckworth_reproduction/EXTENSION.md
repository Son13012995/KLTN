# Reliability, Graphlet Scale Balancing And Topic Consensus

This is a candidate extension of QSR/graphlet + Gibbs LDA from the supplied
Duckworth thesis. It does not borrow a fourth paper as its baseline. The explicit
within-document variant decision and reproduction limits are documented in
`METHOD_SELECTION_UPDATE.md`. Global literature novelty is not claimed.

## Changes Relative To The Source

The source assigns unit mass to each selected graphlet. Temporal filtering is
already present in the thesis, so merely adding another median filter is not the
contribution here. The candidate propagates relative joint/frame reliability
through each episode and graphlet occurrence, balances representation families,
and combines activity distributions from multiple source-compatible fits.

1. For each joint, calculate its raw-to-source-filtered displacement and robust
   deviation of adjacent bone lengths. The center and MAD scales use observations
   only, with a fixed 0.02 m floor. Beyond 3 MAD units, reliability falls as
   exp(-excess^2/2); invalid raw depth has zero reliability. Bone and displacement
   scores are combined conservatively. These are relative scores, not calibrated
   probabilities of tracking correctness.
2. Episode reliability is the time average of the minimum reliability across its
   original participating joints. TPCC's head-torso plane explicitly uses both
   original joints. Graphlet reliability is its weakest selected episode. Source
   graphlet enumeration and hashes are unchanged: an AST observer captures the
   original selected episode IDs before body/object type abstraction. It does not
   rely on the source's cumulatively updated graphlet-timepoint metadata.
3. Group graphwords by map/camera channel and episode count 1..4. Source counts
   already contain these graphlet sizes; the new operation is balancing their
   masses, not claiming that multiple sizes were absent. Factors use the square
   root of median-group-mass / group-mass, capped to [0.5, 2], without labels.
4. Freeze the original frequency>=6 word bank. Normalize each weighted document
   back to its original retained event mass, then use largest-remainder integer
   allocation for the source's Gibbs LDA engine. This avoids attributing a change
   in prior strength/document length to a representation improvement.
5. Fit the original LDA parameters at seeds 0..9. Choose a medoid and run weights
   from agreement of predicted clusters only. Align topic-word distributions to
   the medoid using Hungarian assignment on cosine similarity, then average the
   aligned document-topic distributions. True activity labels do not influence
   reliability, word weights, seed choice, alignment or consensus.

## Evaluation

`configs/extension_v1.json` and `outputs/reliability_scale_consensus_v1/plan.json`
freeze the method and input/code hashes before scoring. The primary representation
candidate is the reliability-plus-scale profile. Four profiles and their
consensuses provide component ablations. Scores use the original fixed 493-clip
cohort; posterior >0.3 scores are only secondary source-protocol diagnostics.

Paired differences over fixed random seeds are conditional on this dataset, not
held-out robot generalization or activity-recognition accuracy. The ten-fit
consensus is compared to an original-count ten-fit consensus, not just a cheaper
single model. Discovered labels are evaluated with V-measure, homogeneity,
completeness and MI. Runtime and source-preservation checks are also recorded.
Failure to improve the primary candidate is reported as a failure, not hidden
behind a favorable ablation or best seed.

## Commands

```powershell
.\.venv\Scripts\python.exe run_extension.py --workers 8 --model-workers 4
```

The independent folder requires its original acquired data and dependencies, not
ROS or the sibling author repository, to run this experiment. Optional source
audits read the sibling checkout and are not training dependencies. Source arrays
and scores are retained separately. Do not edit the frozen candidate and overwrite
its evidence; use a new explicitly named version for subsequent hypotheses.

The primary LSA discrepancies and exact-vocabulary gap remain documented. An
implemented candidate or passing unit tests alone do not establish a gain.

## Outcomes

The v1 primary reliability-plus-scale candidate failed: mean V 0.58716 vs original
0.61334. Its reliability-only consensus ablation initially showed V 0.64303 vs
equal-budget original-count consensus 0.62138, but this was exploratory.

The v2 hypothesis removed harmful global balancing while retaining unchanged
reliability parameters. Four fresh seed batches 10..49 compared ten-fit consensuses
at equal budgets on all 493 original clips. The mean paired difference was -0.01419;
three of four batches lost quality and all gain checks failed. New seeds are not
an unseen test cohort. Both negative experiments are retained in `RESULTS.md` and
their named output folders. There is no currently verified improvement.
