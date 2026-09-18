# Method Notes: Rectangle Coresets and Generalization

These notes concern the implemented reference and sensitivity study, not a
claim that the published LP-Mine experiment has been disproved or reproduced.

## A dimension-dependent obstruction

Consider D coordinates and 2D points `c + e_i` and `c - e_i`, with `c` the
all-100 vector and `e_i` the i-th unit vector. Each point changes just one
coordinate. Use one point per day and require support 1.0.

Any subset Q of fewer than D points leaves at least one coordinate constant at
100. Its axis-aligned bounding box has zero width in that coordinate. Scaling
all side lengths by any finite factor keeps the width zero, so the expanded
box excludes both points that have 99 or 101 in that coordinate. Therefore a
subset that can expand to cover every point needs at least D points.

This is an elementary counterexample to an unrestricted **dimension-independent**
subset-size claim for this particular bounding-box expansion. It does not refute
a fixed-dimension bound with dimension-dependent constants. Nor does it refute
the referenced minimum-enclosing-ball theorem: expanding a sphere is different
from multiplying individual zero-width sides.

For D=4 the unit test enumerates all one- and two-point subsets, even with factor
100, and finds no feasible box. Allowing four points and factor 3 succeeds.
Coordinates are positive, and D can equal 2L as in arrival/duration vectors.

## Optimization is not prediction

The exact reference minimizes the sum of widths for a fixed training support.
Certificates establish that objective and feasibility, not unseen-day accuracy.
Sparse inputs can produce nearly zero-width intervals. Expanded candidate
regions may generalize better, but can gain agreement simply by being broad.

The current grid exhibits this tradeoff. Any subsequent temporal improvement
must use a fixed symbolic pattern family and report both held-out matching and
specificity/coverage. Selecting fewer easy motifs, tuning expansion on test
predictability, or changing the day denominator after seeing results would not
establish the requested contribution.

## Candidate improvement, not yet validated

A plausible next method is day-balanced, multimodal temporal regions with
periodic arrival-time distances, log-duration scaling, and calibration on
training days withheld from shape fitting. It should retain multiple embeddings
but count a day once, and handle small calibration samples explicitly.

Required controls are the original expanded-box implementation once its settings
are recovered, the exact rectangle, a simple quantile region, one-component
versus multiple-component ablations, and calibrated versus uncalibrated variants.
Use paired users for uncertainty and a genuinely uninspected cohort/time slice.
Temporal dependence prevents casually asserting an IID conformal guarantee.

This is a proposed research direction. No code or positive result for that
method is counted as completed improvement. The original-data/protocol gate
must be resolved before declaring the user's reproduce-then-improve sequence
achieved.
