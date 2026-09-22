# anglebox3 — certified excluded angle box of nonzero width

STATUS: IN PROGRESS (checkpoint 1, opened before any computation)

## Assignment
Deliver an explicit angle box B in R^17 of nonzero width, a branch-coverage
argument, rational multiplier / rational interval data, and an independent
checker, proving every admissible 17-square packing with angle vector in B
has L >= c(B). Must measure what part of angle space is NEW, i.e. not already
covered by the proved tilt bound L >= 1 + 4/w(delta).

## Plan (checkpoint 1)
1. Validate the Section-B robust multiplier machinery by reproducing s_2 = 2
   exactly, including the branch min.
2. Main line: a GENERALISED CELL LEMMA that strictly contains the tilt bound
   and that can use pairwise RELATIVE angles. Target: a box with one or two
   squares tilted well beyond 5.3116 deg.
3. Two independent checkers (exact rational; arb interval).
4. Consistency check: the known packing at L = U must have angle vector
   OUTSIDE any box we claim c(B) > U for.
5. Report exactly where the disjunction (max over separating branches) is
   handled and why the direction of the inequality is the valid one.

Nothing is claimed yet.
