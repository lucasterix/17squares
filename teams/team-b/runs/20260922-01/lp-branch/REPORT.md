# Claim or experiment

- Claim ID / approach family: TEAM-B-R01-LPSUPPORT, family B-LP (fixed-angle
  translation LP and separating branches)
- Producer and immutable base commit: Team B worker `lp-branch`, base `c91f22d`.
  The worker's write of this file was blocked by the tool harness; the spawner
  transcribed it from the worker's final reply and replayed all checkers.
- Status: candidate (exact obstruction; removes nothing). Adversary pending.
- Exact domain and quantifiers: all angle vectors in R^17 (angles mod 90 deg,
  representatives |tan(theta/2)| <= 41422/100000), V = 11689/2500, closed
  squares, boundary contact allowed, interiors disjoint; pair-supported
  certificates on angle-only boxes (no positional restrictions).
- Exact statement: `claim.json`; full proofs in `DERIVATION.tex`.
- Dependencies: none (FC1, RP3, RP4 not used).

## Proof or certified construction

1. SAT disjunction (complete branch set). Closed unit squares Q_i, Q_j have
   disjoint interiors iff for some edge normal n of either square (4
   directions) and sign sigma, sigma <n, a_j - a_i> >= tau_ij with the common
   threshold tau_ij = (1 + |cos D| + |sin D|)/2, D = theta_j - theta_i.
   Equality (touching) allowed; parallel pairs collapse to 4 branches; for
   non-parallel pairs none of the 8 branches is redundant. Containment:
   w_i/2 <= x_i, y_i <= L - w_i/2, w_i = |cos theta_i| + |sin theta_i|.
2. LP and dual. Feasibility is monotone in L, so "infeasible for all L <= V"
   equals "infeasible at L = V". The Farkas dual is a force balance: an
   equilibrium stress on the squares whose load per unit wall reaction exceeds
   V. Wall-only multipliers never certify.
3. Box validity: fixed multipliers with a bounded residual under exact rational
   enclosures via t = tan(theta/2); soundness theorem for branch-covering
   certificates (Theorem 6 of DERIVATION.tex).
4. Obstruction (main result). At an angle vector in the box, each colour class
   of the pair graph G_S can be given ONE position hosting every square of the
   class: an explicit rational placement at L <= V satisfying every wall
   constraint and one branch of every pair in S. Hence no argument using only
   containment plus non-overlap of the pairs in S can exclude the box, in any
   certificate format. Consequences:
   - every box, even a single angle vector: chi(G_S) >= 10, so >= 45 pairs and
     >= 10 squares (witness: 3x3 grid of cells of side 17/12 at L = 17/4, each
     cell holds a unit square at any angle);
   - boxes containing a common-tilt point (tilts of G_S's squares in one
     interval of a verified 90-interval cover of [0, 45 deg]): chi >= 15, so
     >= 105 pairs (exact robust row arrangements give 14-16 positions per
     interval, minimum 14);
   - near-axis boxes: all 136 pairs needed if every tilt <= 2 atan(47/500)
     (~10.74 deg) or at most one tilt > 2 atan(4529/100000) (~5.19 deg);
   - boxes containing E1's angle vector: no certificate at all.
5. Chain leaves at common tilt phi: a 5-chain along e1(phi) fits in [0,V]^2 iff
   (V - w) w >= 4, w = cos phi + sin phi, i.e. phi >= ~7.856 deg (exact witness
   at t = 1/4). The chain (Dilworth-type) mechanism cannot reach large tilts.
   (Consistent with the independent DTL threshold b* in (7.849, 7.861) deg
   found by `dtl-audit`.)

## Reproduction

Run in this directory, Python 3.12 stdlib, each < 10 s (spawner replay: all PASS):

- `python check_sat_disjunction.py` -> `SAT-DISJUNCTION CHECK PASS (mismatches = 0)`
  (6003 cases vs exact polygon clipping, incl. touching, parallel, +-1e-6 perturbations)
- `python check_obstruction.py` -> `O3 min robust capacity over the cover = 14`, `OBSTRUCTION CHECK PASS`
- `python box_certificate.py` -> `BOX CERTIFICATE CHECKS PASS` (toy complete
  certificate: two squares never fit in [0, 19/10]^2, 364 boxes x 8 branches,
  cover re-checked; a 5-chain leaf refuted on an angle box; E1 negative control
  on the exact rational packing `e1_rational_at_V.json` at L = V: no certificate found)
- `python discovery_capacity.py 90 --emit`: float discovery only, deterministic;
  all emitted values re-checked exactly.

## Adversarial checks

Adversary to attack first: (1) the (=>) direction of the disjunction theorem
(interior of a Minkowski sum; edge-normal and interior facts for polygons);
(2) the common-tilt robust arrangements (interval bound on sigma, row-gap
checks, reflection to negative tilts); (3) the scope of the obstruction theorem
(squares outside the pair graph; relabelling of angle representatives mod 90).

## Coverage gained and exact remaining gap

Coverage row: TEAM-B-R01-LPSUPPORT | candidate | removes nothing | complement
unchanged; minimum support >= 45 / >= 105 / 136 pairs as above.

Route status: BLOCKED by proof ("small pair-supported certificates on angle
boxes"). Full-support certificates are an 8-branch search over >= 45 (mostly
105-136) pairs, i.e. a restatement on that box. Reopen only with: a proved
branch-class reduction for >= 3 normal directions bounding the leaf count;
positional domains supplied by another proved lemma (the box-validity lemma
then applies directly); or an angle box with provably small hosting capacity
plus a certificate of matching size.

Not proved: any lower bound on the number of leaves; a universal capacity above
9; capacities for multi-cluster boxes without a common-tilt point.

Reusable tools delivered: exact Farkas simplex, residual box-validity verifier
with exact t = tan(theta/2) enclosures, and an exact rational admissible packing
at L = V derived from E1 (`e1_rational_at_V.json`) for negative controls.
