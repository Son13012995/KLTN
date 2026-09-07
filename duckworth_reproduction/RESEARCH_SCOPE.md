# Authoritative Research Scope

Corrected 2026-10-06 after the user's explicit clarification. This supersedes the
previous DVSM/ADM baseline selection and associated completion/blocking claims.
The latest human instruction governs the research scope.

## Exactly Three Allowed Sources

1. `part1/20217 Unsupervised Human Activity Analysis for Intelligent mobile robots.pdf`
2. `part2/p_rashidi_120707.pdf`
3. `part2/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf`

Only these documents may supply the method selected for reproduction and subsequent
improvement. All three filenames were confirmed in the workspace. The corrected
comparison now selects the supplied Duckworth thesis, Chapter 6.2 / Experiment B1,
with Leeds robot pose observations and qualitative graphlets. Initial LSA gates
remain failed and unchanged. The explicit within-document variant decision now
uses Gibbs LDA as the improvement foundation; see
`../duckworth_reproduction/METHOD_SELECTION_UPDATE.md`.
Selection is not successful reproduction. See `METHOD_COMPARISON.md` and
`../duckworth_reproduction/README.md` (workspace: `duckworth_reproduction`).

Compare the robot thesis's actual unsupervised method, not only the old part1 EDA
or label-based proposal. Assess the GPS document's topic fit without replacing it
with another indoor paper. Sharing an author, group or application does not make
a later paper equivalent to a supplied source.

LSA and LDA in the supplied robot thesis are within-document learning variants,
not different newly selected papers. The original LDA control has subsequently
received an explicit, qualified reproduction review and variant selection.
Numerical proximity is not our improvement or completion of unresolved LSA.
The earlier v1..v6 candidates failed and remain recorded. A subsequent explicit
v7 graphlet-manifold refinement keeps the original source representation and
replaces its final learner, without choosing another paper. Its controlled gain
passes on the same original cohort. Final completion, its evidence and limits are
audited separately in `COMPLETION_AUDIT.md`; no unseen-data or all-thesis claim follows.

## Withdrawn Choices

DVSM/ADM 2011, released AL AD, AD 2013, COM and the 2011 dissertation are not
authorized replacement baselines. The separate multi-granularity paper is also
outside the clarified source set: its three PrefixSpan variants are not the
three documents specified by the user. Adding outside baselines requires explicit
user approval and must not happen silently.

Existing AL runs, DVSM components, CASAS recovery, source checks and tests are
retained as historical engineering work. They do not count as selecting,
reproducing or improving one of the three allowed sources. No old result is
relabeled as an allowed-paper result. Historical outputs are not deleted.

Missing DVSM code/configuration blocked the unauthorized DVSM direction, not this
corrected task. The previous completion audit is superseded as a current-scope
audit. The old external DVSM evidence request is withdrawn and was never sent.

## Actual Required End State

Compare the three supplied documents' actual algorithms, data handling, topic fit,
reproduction feasibility and meaningful improvement opportunities. Distinguish
paper claims from measured comparisons; do not rank effectiveness using
incompatible datasets or an EDA substitute.

Select one method from those sources with an explicit rationale. Build an
independent implementation of its original procedure, recover its original
benchmark and scoring protocol, and verify results close to that source on the
same data. Then implement a meaningful improvement and compare baseline and
improved method on the same benchmark, with controlled experiments and ablations.

If required data/details are absent, report the specific gap for the selected
allowed source. Do not switch to a fourth paper or invent benchmark equivalence.
This correction does not claim the original research objective is complete.
