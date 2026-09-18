# Coreset Audit Protocol: 2026-10-06

This protocol is fixed before computing the new candidate-search results. It
uses the already inspected early public GeoLife slice, not an unseen holdout.
It does not claim recovery of the original cohort or experimental settings.

## Source reading

- LP-Mine PDF page 7 explicitly prints an expansion of `1 + 1/epsilon`.
- It gives only `O(1/epsilon)` for the subset size; the hidden constant and the
  experimental epsilon are not specified. The expansion center is not stated.
- Cited Kumar/Mitchell/Yildirim paper studies minimum enclosing **balls**, not
  axis-aligned rectangles with minimum sum of widths.
- The cited survey's smallest-ball-with-outliers paragraph also concerns balls;
  its minimum-ball coreset is expanded by `1 + epsilon`.
- These facts do not establish that LP-Mine's numerical results are wrong. They
  do prevent silently assigning a rectangle approximation guarantee or guessing
  the original expansion setting.
- Reading VI.D in context suggests a subjective-interpretability problem with
  temporal-annotated patterns. This is an interpretation, not author confirmation.
  It is not necessarily inconsistent with the objective measurements in VI.B.

## Declared sensitivity settings

Use the fixed 41-user `outputs_temporal_legacy_cohort` reference and its cached
daily visits. Use support 0.1, all 164 closed symbolic patterns; never filter by
test performance or by proximity to the reported 0.73.

Enumerate all subsets of sizes 1 through **2** over distinct temporal vectors.
The subset cap is an explicit local computational parameter, not a recovered
value of the paper's O-notation. Expand about the midpoint. Zero-width dimensions
remain zero-width. Set epsilon to 0.25, 0.5, and 1.0, and evaluate both:

1. literal PDF factor `1 + 1/epsilon`;
2. sensitivity factor `1 + epsilon` (not a correction asserted to be original).

Deduplicating coordinates does not discard ownership: one day counts once even
when many of its embeddings lie in a candidate. Select the feasible candidate
with smallest sum of expanded widths, with deterministic enumeration/ties.
Reject a whole model when its search exceeds 100,000 candidate subsets or when
none is feasible; do not silently truncate or substitute the exact solver.

Compare all variants only on the **common complete-user cohort**: each user's
entire frozen pattern set must succeed under every variant and have a certified
exact reference. Report dropped users/patterns and the reason. Record per-pattern
width, train/test distinct-day coverage, runtime, and the paper's predictability.
Use paired user-level bootstrap, seed 20261006, 5,000 draws. This is exploratory
sensitivity on data already viewed, with no multiple-comparison or novelty claim.

An independently implemented greedy bounded matcher must check each saved box,
and construction from the saved candidate subset must reproduce its bounds.
The exact box's width is a lower bound for every feasible expanded candidate,
not necessarily an upper bound on future predictability.

## Sources

- [LP-Mine PDF, V.C and VI.B/VI.D](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/Mining20Individual20Life20Pattern20Based20on20Location20History.pdf)
- [Kumar, Mitchell, Yildirim: Approximate Minimum Enclosing Balls](https://www.cs.fsu.edu/~piyush/meb/journal.pdf)
- [Agarwal, Har-Peled, Varadarajan: Geometric Approximation via Coresets, Section 7.1](https://www.cs.princeton.edu/courses/archive/spring04/cos598B/bib/AgarwalHV-CoresetSurv.pdf)
