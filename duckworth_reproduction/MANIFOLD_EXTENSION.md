# Word/Topic Neighborhood Fusion: Registered V6

The baseline remains QSR graphlets + Gibbs LDA in the supplied Duckworth 2017
thesis, original Leeds Kitchen robot observations. No fourth paper is selected.
This is a new source-derived extension, not a claim of global algorithmic novelty.
V1..v5 failures and all earlier source artifacts remain unchanged.

## Hypothesis And Procedure

Original LDA models exchangeable graphword counts within documents. Its final
argmax independently assigns each document; label-free consensus stabilizes fits
but does not explicitly preserve the neighborhoods of observed graphword patterns.
A neighborhood representation may help separate non-convex activity groups and
resolve ambiguity between the observed qualitative interactions and inferred
activity mixtures. This is a hypothesis, not evidence that earlier failures were
caused by a particular latent geometry.

1. Keep the original 493 clips, df>=6 word bank and all 164,069 event tokens.
2. Fit unchanged Gibbs LDA for new seeds 110..119, 11 topics, 1,000 iterations,
   alpha 0.5, eta 0.03. Build the already tested label-free topic consensus.
3. Word view: source log(1+count)*log(N/df), L2 document normalization; this
   weighting already belongs to source LSA and is not claimed as our invention.
4. Topic view: square-root consensus probabilities, Hellinger geometry; topic
   permutation does not affect pairwise distances.
5. Each view builds a union k-neighbor graph, k=ceil(sqrt(N))=23, with Euclidean
   distances and local scale sigma_i equal to the kth distance. Use
   W_ij=exp(-d_ij^2/(sigma_i*sigma_j)) on the symmetric neighbor support, no
   self loops. A zero bandwidth uses median positive bandwidth, or 1 if all zero.
   Normalize each graph's total edge mass to N; node degrees need not be equal.
6. Primary affinity is 0.5 word graph + 0.5 topic graph. No score-based weight,
   neighbor count, bandwidth, cluster-count or random-seed tuning.
7. Partition using the installed sklearn SpectralClustering, precomputed affinity,
   11 components/clusters, ARPACK and cluster_qr, fixed seed 20261015. Library
   implementation resources are not replacement baseline papers. See its
   [official API documentation](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.SpectralClustering.html).

## Controls And Gates

Source-consensus control uses the exact same ten LDA fits. Topic-only and
word-only spectral partitions isolate each view. Shuffled fusion permutes the
word-graph node identity, preserving its edge-weight and degree multisets but
breaking correspondence with the topic view. It does not preserve each clip's
individual degree; this limitation is explicit.

All fits, graphs and partitions are saved before original activity labels enter
scoring. Score V/H/C/MI on all 493 clips, no confidence-based document rejection.
Known source K=11 remains known, not discovered. The primary must beat source
consensus, word-only and shuffled fusion by >=0.01 absolute V and have a positive
conditional stratified-bootstrap lower bound against each. Requiring advantage
over word-only prevents presenting an unnecessary fusion as a substantive benefit.
If development passes, four new seed batches 120..159 are already reserved for
separate confirmation, with unchanged parameters and new graph shuffles.

Ten source fits are equal between primary and consensus control, not equal total
runtime. Dense pairwise graphs cost quadratic storage in clip count; record graph
and partition timings. Transductive original-cohort clustering is not held-out
recognition, continuous segmentation or online robot deployment.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests_manifold -v
.\.venv\Scripts\python.exe run_manifold.py --geometry-only
.\.venv\Scripts\python.exe run_manifold.py --workers 4
```

No outcome was observed when declaring the V6 protocol. New seeds are not
unseen data. No verified improvement or goal completion is claimed by that plan.

## V6 Failure And Explicit V7 Refinement

V6 completes all ten new source fits and five partitions on all original clips.
V is 0.65789 for source consensus, 0.67183 for topic-only, 0.69794 for word-only,
0.47779 for shuffled fusion and 0.66325 for the primary fusion. Primary gain vs
source is only +0.00536, with conditional interval [-0.02903, +0.03612]. Fusion
loses 0.03469 vs word-only, interval [-0.05765, -0.00521]. V6 fails its unchanged
primary gates. Its word-only ablation is a disclosed selection signal, not a
retroactively successful V6 primary.

An independent audit recovers all ten source posterior integer statistics,
reconstructs the consensus and both graphs (maximum affinity errors below 1e-15),
freshly refits all spectral partitions and rechecks original labels, scores,
bootstraps and the negative decision. Neighbor-set Jaccard is 0.31930; source
assignments agree along 75.61% of word-view neighbor edges. These are label-free
geometry descriptions, not proof of the causal reason for fusion's loss.

V7 explicitly selects the unchanged word-only representation, with no parameter
search. This replaces the LDA final partitioner in the **improved method**, not
the faithfully reproduced LDA baseline or supplied thesis. Original QSR graphlets,
source df>=6 bank, source log-TF/log-IDF, k=ceil(sqrt(N)), local bandwidth formula,
source K=11 and library partition rule remain exactly fixed from V6. A standard
nonlinear graph partitioner is reused; global originality is not asserted.

`configs/manifold_confirmation_v7.json` freezes four new ten-fit source-LDA
batches 120..159, four eigensolver seeds and four new node shuffles, before its
new results. Compare unchanged candidate to source consensus with equal ten-fit
source budget, and to shuffled word graphs. A global-bandwidth graph on the same
neighbor support is an ablation, not a best-score replacement or a gate claiming
local scaling is necessary. Existing original LSA all-493 assignments are reported
only as diagnostics; their source reproduction remains unresolved.

Require mean V gain >=0.01, positive paired-batch 95% t lower bounds and positive
conditional-bootstrap lower bounds against both source consensus and shuffled
graphs. The deterministic candidate's repeated spectral seeds check numerical
robustness, not independent data samples. Selection after V6 feedback is explicit;
this confirmation does not estimate performance on unseen people/days.

```powershell
.\.venv\Scripts\python.exe scripts/audit_manifold.py
.\.venv\Scripts\python.exe run_manifold_confirmation.py --workers 4
```

## V7 Results And Verification

V7 completes all forty new original LDA fits, four consensuses and twelve spectral
partitions. The unchanged primary scores every original clip, with V=0.69794,
H=0.71725, C=0.67965 and MI=1.61104. Its four eigensolver seeds give the same
partition up to cluster identity. This is numerical stability, not four datasets.

| New source seeds | Source consensus V | Primary graph V | Difference |
| --- | ---: | ---: | ---: |
| 120..129 | 0.63729 | 0.69794 | +0.06065 |
| 130..139 | 0.60039 | 0.69794 | +0.09755 |
| 140..149 | 0.64048 | 0.69794 | +0.05746 |
| 150..159 | 0.62240 | 0.69794 | +0.07554 |
| Mean | 0.62514 | 0.69794 | +0.07280 |

Paired-batch 95% t interval for gain is [+0.04371, +0.10190]; the conditional
stratified-bootstrap interval is [+0.03872, +0.09571]. All six gain checks and
the identical-cohort gate pass. Shuffled graphs have mean V=0.04399. Existing
all-493 source LSA diagnostics average 0.64295, but its original rejection/coverage
problem is still not claimed solved. The forty new individual LDA fits average
0.62015 on the same 493 clips; source consensus is the stronger registered control.

Global-bandwidth ablation scores 0.70489, above primary 0.69794. Thus there is
evidence for the graph-partition method over the source LDA baseline, **not**
evidence that local bandwidth is necessary or better than a global one. Do not
replace the registered primary with the highest ablation after scoring. The
method uses established library spectral clustering and source TF-IDF; no claim
of a globally new spectral algorithm is made. Its scientific contribution here
is a tested source-specific alternative to the original final learner, accompanied
by explicit graph/partition controls and inspectable unsupervised prototypes.

The independent audit reconstructs geometry, all forty posterior integer margins,
all four consensuses and twelve freshly fitted partitions, then reparses original
labels and recomputes all scores, paired intervals and 1,000-resample bootstraps.
The maximum posterior integer residual is 2.03e-10. Workflow wall time is 349.6 s
with four source-model workers. Independent graph reconstruction is below 1 s
and each fresh partition/spectrum is below 0.1 s at N=493 in this environment;
these separately timed audit operations are not the original fit phase timings.
Dense pairwise graphs remain quadratic in N and require a sparse/scalable revision
for a substantially larger stream.

Actual relocated execution freshly extracts vid1 graphlets and recomputes the
complete 493-clip improved affinity and partition exactly. It reads no labels,
requires no ROS or sibling author checkout and imports only copied project code.
It reuses installed declared dependencies and cached full-cohort graphlets, not
a fresh network download or rebuilding all raw features in that copy.

`inspectable_patterns.json` contains all eleven discovered clusters, their member
clips, graph-central representatives and 26 hash-checked qualitative prototype
graphs. Six original clips are freshly rebuilt for interpretation and retain
their complete source histograms. No activity labels are used to construct or
name these prototypes.

```powershell
.\.venv\Scripts\python.exe scripts/audit_manifold_confirmation.py
.\.venv\Scripts\python.exe scripts/export_manifold_patterns.py
.\.venv\Scripts\python.exe run_pipeline.py --with-manifold --workers 8 --model-workers 4
.\.venv\Scripts\python.exe run_pipeline.py --with-manifold --verify-only
```

Experiment files preserve their historical `improvement_verified=false` and
`goal_complete=false`: a successful experiment is not its own completion audit.
The subsequent authoritative decision belongs in the final review and scope
manifest, not by rewriting those frozen outcomes. V1..v6 failures remain visible.
