# Master assessment, 22 September 2026

## Decision

The latest substantive files are dated 21 September, around 01:19. There is
real, verified progress beyond the previous review: the local proof obligations
have exact certificates, and five continuous angle boxes are excluded outside
the original small-tilt region. The unrestricted lower bound in the team's
accepted record remains 4.5625, below U. There is no complete optimality proof
or new Lean formalization of the sharp bound in the delivered round.

Close the local-certificate task after packaging its checker and theorem.
Do not keep the main research effort on this one configuration. Direct new
work toward coupled placement constraints and the global complement.

## What I independently replayed

### Local certificates: passed, with a repaired radius justification

I wrote `replay_local.py`, using standard Python only. It does not call an LP
solver or import the producer's flint/NumPy/SciPy code. It reads the saved
132 certificate objects, independently reconstructs the geometric gradients
and the exact contact classification, and checks polynomial identities using
a separate integer-polynomial arithmetic kernel. The real root is isolated
by an independent rational Sturm calculation, and signs use interval Horner.

Result: all 132 identities, all multiplier signs, all 44 shared-cone expansions,
and the strict bound M<1024 pass. The expansions are nonnegative and their
coefficients sum to one. Thus these certificates cover all 1024 reduced branch
assignments and preserve the multiplier-sum bound. This compressed coverage
proof is separate from the worker's direct replay of 33792 identities; I do
not describe my replay as 33792 independent solves.

The independent geometry check also verifies all 129 unavailable branches of
the 20 retained contact pairs have a negative atom smaller than -1/20.
The result is in `local_replay_result.json`. Perturbing a saved multiplier by
1/1000 is rejected; see `negative_control.log`.

The delivered radius script has two shortcomings: it prints a bound 12.034214
and then chooses 12 without proving that smaller constant; and its bound on
|P-a_o| is explained for admissible configurations, although a Taylor argument
needs the interpolation segment too. These do not destroy the claimed radius.
I repaired the argument with rational constants

    D=7, C=8, Lip=12, M=1024, eta=6/1000000.

For coordinates within eta of the base point, the segment satisfies
|P_q-a_o| <= sqrt(2) U + (5 sqrt(2)/2) eta < 7. This follows by bounding centre
increments and rotation of a vector of length 1/sqrt(2). Pair gradients have
1-norm at most D+5 sqrt(2)/2<12, while the Taylor remainder is bounded by

    (1/2)[D+11 sqrt(2)/2] eta r < 8 eta r,

where r is the largest relevant angular increment. Wall remainders satisfy
the same bound, and dependence on L is exactly affine. Finally
M C eta=768/15625<1/2 and Lip eta<1/40. All numerical comparisons use the
rational bounds sqrt(2)<10/7 and U<46756/10000. The branchwise lemma from the
previous master review now applies with square 9 omitted. The 48 coordinates
of the other squares must remain in the specified box; square 9 is arbitrary.
This is local minimality of the retained configuration, not global rigidity.

### Angle boxes: passed, with the endpoint comparison made safe

I replayed all eleven delivered angle certificates using the rational checker:
all 136 pairs in each pass. The five delivery boxes B1, B2, B3, B6 and B7 all
give c(B)>4.6756>U, so their exclusion claims do not depend on comparing with a
truncated decimal of U. The smallest of those five bounds is approximately
4.675757441. The generator/checker currently calls a truncated decimal `U`;
future borderline comparisons must instead use a certified algebraic comparison
or an upper enclosure. The five present conclusions survive this repair.

A deliberately incomplete pair cover is rejected. Rational results and the
negative controls are recorded in `regressions_and_boxes.json`.

## New mathematical contributions in this review

`RESEARCH_LEMMAS.tex` contains complete English proofs of the following.

1. **Repair of the quantitative second-tilt theorem A''.** Use open centred
   chord-core intervals of one common length, avoiding the false statement
   about arbitrary boundary slices. The cluster argument then has a direct
   proof. In particular, every packing with L<=4.6756 has at least TWO tilts
   greater than 1/64 radians, approximately 0.89525 degrees. All constants have
   rational certificates. This recovers a substantial continuous structural
   exclusion that was previously marked gapped, not just the zero-tilt case.

2. **Proof of the cell-family cap.** The last round promoted a half-degree
   grid search to a universal cap of two tilts exceeding delta*. That inference
   was invalid. I now supply an analytic proof of the cap for the precisely
   defined current family. Moreover, 4x4 dominates EVERY axis-aligned rectangular
   m-by-n grid with mn<=16 under the same common-centre relaxation. The cap is
   therefore proved for that family; varying its rectangular grid cannot fix it.
   It does not cap parametric LP methods, arbitrary partitions, or all geometry.

3. **A new coupled invariant: the moving missing cell.** With fifteen selected
   nearly axis-parallel squares, a generic translated 4x4 grid has exactly one
   point outside their centred cores. Its column index depends only on the
   horizontal grid phase, its row index only on the vertical phase, and both
   index functions are nondecreasing with at most three changes. The other two
   squares may contain grid points only at that moving hole. This gives a
   concrete necessary-condition problem with twelve continuous parameters,
   instead of all seventeen placements: two squares and at most six thresholds.
   It is not asserted to be sufficient or already infeasible.

4. **A useful negative control for that new route.** An exact pair of 45-degree
   squares at L=4.67 satisfies both separate integer chord-deficit inequalities
   but violates the coupled grid-point condition. Thus reducing the new task
   to separate horizontal and vertical length budgets loses information needed
   even for this simple witness. The proof gives rational centres and a rational
   offending grid phase. This is a relaxation witness, not a seventeen-square
   counterexample.

The new theorems have been derived and checked by the master; the spawner must
assign an independent mathematical audit before promoting them to its accepted
registry. The LaTeX file is an auxiliary manuscript, not `final/solution.tex`.
No TeX executable was available on the current PATH, so it has not been compiled
here; its delimiters and environments were checked separately.

## Assessment of the other research families

* The exact construction is now supported by considerably better evidence.
  Do not keep recovering its polynomial. The old local `square 5` numerical
  anomaly has been resolved by the exact certificates.
* The fractional ceiling at 4.64 is still conditional on a continuum depth
  certificate. Sampling and exact placement containment do not finish it.
  Keep this off the critical path unless it is actually needed to reject a
  proposed proof mechanism.
* The audited corner exclusion at radius 0.86 is useful. Disc-capacity schemes
  with no demonstrated global gain should be reopened only with a concrete
  new coupling mechanism, not another unstructured radius search.
* The B&B audit identifies a repairable acceptance bug: unresolved leaves were
  counted by floating volume, which can underflow to zero. Keep the exact
  witness in the regression set; acceptance must use an integer unresolved-leaf
  count and complete tree coverage. Witness-tracking mode must never certify
  global infeasibility. Neither a low-dimensional test nor the old volume
  estimates validate a seventeen-square proof engine.
* The global residual-LP certificate proposed in the previous review has not
  yet produced the claimed global advance: the delivered angle boxes use the
  cell lemma. Keep these as separate mechanism families in the registry.

## Coordination corrections

`control/REGISTRY.md` contains both old and superseding statuses; in particular
the retracted multiplier-independence statement still has an earlier PROVED
row. `control/state.json` and `registry.json` remain at the original prepared
state. Several REPORT.md files still contain only initial plans despite
successful certificate delivery. The spawner should make one canonical current
state and preserve history separately, without changing other workers' files.

A radius-positive coordinate box is not a measure-zero neighborhood. Conversely,
excluding even several positive-volume regions does not prove global coverage.
Replace both misleading descriptions with explicit quantified domains. The
proper statement is that global G is unresolved, with listed subdomains now
excluded; it is inaccurate to say all new exclusions leave G literally untouched.

The next round should test mechanisms capable of coupling different squares
and different grid cells, and should keep an independent global geometry route
alive. Concrete assignments are in the new spawner directive.
