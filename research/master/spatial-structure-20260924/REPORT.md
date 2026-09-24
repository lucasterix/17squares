# Rotation arcs and quartic elimination; new delivery review

Baseline: b90787a4ea792ef427824474b5873e67da0af4f3.
Released heads inspected: A 179d77b1434147bd337b9ae22f646e6f482067df,
B 702954e5526fbd0b1b160e347f847ad5b5910c0f. Only immutable releases were read.
Bounds remain **461300/99853 < s17 <= U**. OPT and G remain unresolved.

## New master mathematics: complete author proofs, independent audit pending

The standalone English `ROTATION_ARCS.tex` contains three related results.

1. **ROTATION-ARC.** For a square with a fixed centre and one fixed square
   obstacle, the feasible orientations modulo a quarter turn form a closed
   connected arc, a point, the whole circle or the empty set. Unequal positive
   side lengths and all contacts are included. The proof unites the moving-edge
   normal interval with the fixed-edge interval: whenever the latter is nonempty,
   the aligned orientation lies in both. This is not a small-angle approximation.
   An exact rational/quadratic kernel now returns complete feasible angle sets
   for a fixed centre and fixed neighbours, rather than merely necessary intervals.
2. **SPATIAL-ELIM.** The graph of centre distances strictly below sqrt(2) is
   planar whenever all unit-square pairs are separately feasible. Its degree
   is at most eight, and every induced subgraph is five-degenerate. A fixed-centre
   independent set can have all its orientations eliminated independently and
   exactly, conditional on the other poses. At E1V, an exact maximum independent
   set has eight vertices out of seventeen. This is an example, not a universal
   eight-variable reduction. Union graphs over centre boxes need not be planar.
3. **FREE-SQUARE-Q4.** With rational fixed square obstacles and a rational square
   container, existence of one additional square of prescribed rational side,
   with BOTH translations and its rotation free, has a complete finite decision
   using event polynomials of degree at most four. If feasible, a placement exists
   over a real number field of degree at most four. The proof uses O(m^2) pairs of
   support boundary lines on O(m) angle sectors and tests O(m) rows per pair.
   There is no simultaneous enumeration of all obstacle-branch choices. Both
   mixed fixed/rotating-normal cancellations are written out explicitly.

The last result is the strongest new mechanism. It removes three continuous
variables in a complete *one-body extension problem*, and includes isolated
algebraic placements that a rational-only heuristic search could miss. It does
not remove the variables of the fixed obstacles. There is no inference that
all 16-square configurations below U have been classified or are nonextendable.
A general audited quartic solver is NOT delivered: the finite procedure is proved,
and its polynomial degree construction is checked symbolically. The implemented
complete fixed-centre solver is separate and uses only quadratic roots.

### Six probes give a continuum consequence

Using the fixed inner obstacles of side 1-9rho, rho=1e-8, six rational SAT tests
and the arc theorem imply q in (9/100,3/4) for any square avoiding SAC17 obstacles
3 and 7 at the specified centre neighbourhood. Its axis width must exceed
11719/10081 > 29/25. The left wall requires width <501/500, a contradiction.

This excludes the specified neighbourhood **without any near-axis assumption**
on square 15 or the other nine formerly near-axis squares. Only the three centre
boxes and the two obstacle frame boxes are used. The finite-probe-to-continuum
inference is proved by connectedness; it is not numerical sampling. This is an
extension of a particular excluded domain, not a global bound or k=7 closure.

### Verification performed

- `run_exact.py`: complete quadratic decisions on the six-probe pair/star problems,
  all ten legal E1V near-axis stars, full/empty/contact controls, and 60 rational
  single-obstacle arc controls. General connectedness follows from the proof.
- `replay_geometry.py`: exact six probes, 1,360 direct-support versus polynomial
  comparisons, the 28-edge E1V graph, its maximum independent set of size eight,
  and an exact packing with seven relevant neighbours of one square.
- `check_quartic.py`: 598 exact symbolic line-pair/test-row cases (FF, RR and FR)
  verify cancellation to degree at most four. This is not a general solver run.
- The English TeX compiles. No external mathematical source was consulted.

The seven-neighbour packing refutes a proposed improvement of the degree bound
from eight to six; it is a certificate, not just the optimizer's output. Exploratory
triangle-area and eight-neighbour searches found no proof. In particular no
triangle-area lower bound, common-orientation theorem for triangles or degree-seven
upper bound is asserted. Their finite nulls do not justify escalation.

## SHARED-ANGLE is now admitted in its original scope

A's non-author audit checks all nine load-bearing parts and has no load-bearing
objection. Master read the argument and the five wording notes, and freshly ran
its independent exact checker in an isolated copy: **PASS 2913**. Inputs and
replay outputs are frozen here. See `SHARED_ANGLE_ADMISSION.md` for explicit scope.

This is an admission/verification advance for the earlier shared-angle ingredient
and its uniform method-separation example. No new residual class or bound follows.
ATC-CROSS remains pending: A's already running cross-audit covers it and the new
sac-decision lemmas. Do not duplicate that audit.

## New A consumer result: a precise typing gap, not a no-go theorem

The existing si12 T-only model lacks a token centre and a forced fixed normal.
The same-sign fixed-obstacle corner rows alone cannot create opposite demands.
A supplies new moving-owned vertex and signed-chord lemmas, with its own examples;
these are already in the running cross-audit. No new consumer computation is
justified by the delivered decision. The reported pilot stopped on a box CPU cap;
its non-author verdict is still pending, so no box admission is made here.

The phrase 'no row expressible without a centre and forced branch' describes the
current consumer's typing. It must NOT be promoted to a theorem forbidding centre
elimination or complete disjunctive treatment. The new FREE-SQUARE-Q4 construction
shows an explicit way to do both when obstacle poses are fixed. In si12 those
poses still range over a domain; uniform obstacle/centre-domain contracts remain
necessary. Hence there is no automatic cure for the tilt-box failure.

## B deliveries: relevance and next decisions

### TLS session 1

Producer and non-author reports are read and pinned. They deliver candidate
line-capacity/event/DP lemmas and exact controls, but **no target exclusion and
no target evader**. The blind search fails the known seven-obstacle positive
control. Its failure to find an evader is therefore inconclusive. The theorem-
strength TLS-4 assertion is not a result. No second scan or larger budget is
started. Reopening needs a new proved sharing constraint or a specifically
calibrated construction mechanism with an admissible positive control.

Preserve the auditor's corrections: justify the window inequality from its
hypotheses; the original dilation example leaves the container, while its repaired
wall-centred dilation is admissible; correct attribution, threshold dependence
on L, and the unadmitted PIN' label. The alleged E1 contact count 24 includes two
support-line equalities without geometric contact; the audited true count is 22.
No full root replay/admission of TLS code is performed in this research checkpoint.

### FD2 and deficit addenda

FD2 has no witness at either requested threshold. The non-author replay confirms
its explicit rational FD6 control and near-miss certificates, but the unseeded
FD6 calibration also fails. These nulls give no exclusion or feasibility theorem
for FD2. Pause the numerical campaign, preserve controls and record the reported
2% per-start budget overshoot. No automatic r=2 continuum cover follows.

The GDEF endpoint correction is delivered; the original sufficient lemma remains
valid. The non-author addenda check repairs BA's selection argument and E_r's
set-overlap wording and supplies new exact traps. This package remains a pending
master admission step; the missing uniform anchors/coverage bridge is unchanged.
Several B reports still call EXT461 pending: this is stale metadata, superseded
by the current accepted registry. No rollback of the bound is permitted.

### Construction and frame elimination

No packing below U was delivered. The frame theorem is an exact conditional
placement device, not a universal frame classification. The independent checker
reports 666 exact exports with no improvement and 342 consistent decisions.
These are inherited audit results, not newly replayed here. The stated 4.6 ratio
has a 90% interval [2.23,10.50]; a 3x advantage is not established.

The important reuse defect is the census cache: a sorted-square key stores
order-dependent square indices, so a relabelled configuration can select the
wrong physical core. Repair this with an explicit permutation control before
reuse. Preserve raw pre-repair numeric candidates as well as repaired/dilated
exports. The purported float-versus-exact capacity discrepancy is misdiagnosed;
the auditor identifies the index mapping as the cause. No repeat of the completed
census or its 666 checks is requested. Independent construction remains active,
with a new mechanism required before a larger census.

## Dispatch

A keeps its current cross-audit, pilot adversary and C13 work; the admitted
SHARED-ANGLE result and the exact limits of MP-SI12 are communicated.
B receives the non-author audit of the new arc, planar and quartic proofs,
with special attention to contacts, determinant zeros, sign changes, degree
cancellation and the absence of exponential branch enumeration. This is a
new mathematical mechanism after TLS session 1, not a renamed TLS retry.
No fixed allocation or duplicate A audit is requested. A general solver pilot
is gated on that proof audit and a genuinely new complete-extension consumer.
