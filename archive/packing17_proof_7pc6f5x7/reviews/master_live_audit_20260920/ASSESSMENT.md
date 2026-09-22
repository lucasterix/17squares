# Master audit of the live round, 20 September 2026

This audit uses only the task's local work. Sources were snapshotted with hashes
in `snapshot_manifest.json`; the team was writing concurrently. Do not confuse
the old reply with the newer corrected computation.

## Judgment

There is useful progress in the mathematical infrastructure: a sound replacement
for the sign routine, an explicit disjunctive packing model, translation-affinity,
and elementary global tilt/capacity lemmas. There is still no demonstrated global
lower bound reaching the endpoint U. The all-rotations-frozen result in the pasted
reply is false. The broad dismissal of second-order methods is unjustified.

## 1. The original MILP was infeasible, not rigid

In `h2_milp.py`, the implemented inequality is

    a.d + M z >= M,  M > ||a||_1,  ||d||_infinity <= 1.

Every unselected branch (z=0) requires a.d >= M, which is impossible. With
multiple nonempty branch blocks and sum(z)=1 there is necessarily an unselected
block. In particular d=0, which belongs to every true homogeneous tangent cone,
is rejected. The intended implication is a.d-M z >= -M.

Furthermore `best=0` is updated only when `res.success`; failures are thus
reported as optimum zero. This is a logical error, not floating-point noise.
The code did not record solver statuses in its result JSON.

The later `fix_stress_h2.py` repairs these two issues and discards noncontacts.
Its result, timestamp 18:52:08, reports rotation of square 9 with objective 1,
and a small objective about 10^-6 for square 5. The latter is unresolved
numerically; it is neither a certified motion nor certified freezing.

## 2. Square 9 has an explicit genuine rotational motion

Use the source's zero-based labels. Squares 2 and 6 are [0,1]^2 and
[0,1] x [1,2], and square 9 initially has centre (3/2,1/2) and angle zero.
For 0 <= e <= 1/1000 put

    h(e) = (cos(e)+sin(e))/2,
    centre_9(e) = (1+h(e),h(e)),   theta_9(e)=e,

and leave the other sixteen squares and L fixed. The moving square has bounding
box [1,1+cos(e)+sin(e)] x [0,cos(e)+sin(e)], so it remains disjoint in interior
from squares 2 and 6 and remains within the container (U>4).

`check_square9.py` checks, in exact rational field arithmetic with a sound
interval sign test and an independent rational Sturm root count, that each of
the other fourteen squares has a separating-line gap greater than 1/100 from
the initial square 9. The Hausdorff displacement of the moving square is at
most sqrt(2)e < 1/100: centre displacement is at most e/sqrt(2), and rotating
the centred unit square displaces each point by at most e/sqrt(2).
Every one of these strict separating lines therefore continues to separate.

Thus all constraints involving square 9 remain satisfied along the path; all
other constraints are unchanged. At zero the motion has

    dx_9=dy_9=1/2, dtheta_9=1, dL=0.

This is a countercertificate to universal rotation freezing, not to optimality.
Replay succeeded; explicit separating witnesses are in `square9_certificate.json`.

## 3. The actual local disjunction is smaller and different

For branch b define G_b=min_k g_bk, and for a pair define h=max_b G_b.
A pair with h>0 imposes no local restriction, even if some different G_b=0.
A pair with h=0 contributes the OR of exactly those branches with G_b=0.
Within a selected branch, only its zero atoms contribute tangent inequalities.
Zero vertex/edge-line incidences with a negative minimum are not contacts.

The later `gaps.json` and the independent neighborhood report agree on 22
actual contact pairs and 8192 branch selections, not 30 pairs and over a million.
Deleting all atoms involving square 9 leaves 1024 selections to examine.
The counts themselves should be replayed exactly before certificate acceptance.
The old 44-multiplier stress uses invalid contact rows and does not certify
admissible packing rigidity. An exact identity for an incorrect model is insufficient.

## 4. The trace theorem has a narrower, valid scope

For an equilibrium stress on a genuine selected branch, the reported symbolic
identity trace(H) >= 1/2 is supported by its proof: active wall terms contribute
at least 1/2 per unit weight, pair terms contribute phi(relative angle)-1/2 >=0,
and the L equation normalizes the weights on upper/right walls to total one.
Consequently H cannot be negative semidefinite on the entire ambient space.

This does not exclude second-order sufficiency on the critical cone. For
example H=diag(2,-1) has positive trace and is negative definite on the subspace
d_1=0. For minimization with g>=0 the Lagrangian Hessian is -H; it is the
restriction to the relevant critical directions that matters. The report's
own Theorem 3b acknowledges this distinction. No theorem about the sign of a
restriction follows from the ambient trace alone. Also, the old numerical
trace uses a stress containing invalid geometric rows and must not be cited
as a valid instance of the genuine-contact trace theorem without repair.

## 5. The neighborhood theorem needs repairs before application

Theorem 3a's mechanism is useful: translation-affinity makes the nonlinear
remainder proportional to angular displacement, and a cone certificate can
then force that displacement to vanish. Its present version is not ready:

* H3 requires every alternative branch to be strictly unavailable at the base
  point. That is false at its multiple-branch contacts. Use a finite union of
  local branches, with separate certificates and a uniform radius.
* Its epsilon is allowed to equal the positive solution of M c(epsilon)=1,
  but its proof needs strict inequality. Choose a certified factor of safety.
* With centre increments bounded in the infinity norm, the mixed angular/
  translation remainder has bound 2 sqrt(2) r A, not the displayed 2 r A.
  The decimals 3.311 and the resulting numerical radius must be recomputed.
* A gradient bound on the base configuration is not automatically a bound on
  the whole tube. Unavailable-branch negative margins and noncontact positive
  margins serve different purposes; each must be certified separately.
* A theorem stated for all L<=U cannot use an unstated |Delta L| bound.
  Here this is repairable: pair atoms do not depend on L and wall dependence
  on L is exactly affine, so neither requires such a bound in the remainder.
* Theorem 3b also needs explicit regularity/uniformity assumptions for its
  manifold and moving-base-point argument. Its brief proof is not a license
  to call every claimed tube proved.

A corrected qualitative branchwise lemma, with its proof, is in
`MATHEMATICAL_STEERING.md`. It permits omitting square 9 from the certificate.

## 6. What should count as progress toward optimality

The full angle-reduction report correctly says fixed angles AND a fixed
branch assignment give an LP; all branches must still be handled. Preserve
this qualification in coordinator summaries. The reduction alone establishes
no new lower bound. A next useful deliverable is a rigorous exclusion of an
explicit continuous angle box for every branch it represents, using shared
partial-branch certificates. The robust residual certificate in the companion
note gives a concrete way to lift numerical LP multipliers to whole boxes.

The tilt lemma is a genuine elementary auxiliary bound. The region report's
corner, edge and interior capacity upper bounds are also useful candidates
for independent audit, but no finite cover summing to a bound below 17 is
provided. Its blanket sharpness statements need container/point qualifications.

The earlier audit's missing 2096-square witness for the asserted 4.64 ceiling
has not been supplied by the new files reviewed here. The conditional ceiling
theorem and the concrete ceiling must keep separate statuses. Do not mark a
whole research family blocked using an unreplayed numerical claim.

Use per-author files and an accepted-results registry: two workers currently
share a neighborhood folder, while the original control registry is stale.
Proof status, tested status, failed runs and partially completed sweeps must
remain distinguishable. `drop9.py` can print success after a time limit with
done<total; acceptance must additionally require done==total and full certificate replay.
