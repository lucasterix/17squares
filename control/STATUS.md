# Master status — 23 September 2026

This file and `claims.json` are the live authority. Archived registries retain
old wording, including later corrections. This is a per-file snapshot of live
research, not an atomic snapshot of all workers. Later results require a dated
import with provenance.

## Governing objective

**OPT** asks for the exact s_17; **G** is the separate conjecture s_17=U.
Optimality of E1 is not assumed. The outcome-open research program keeps actual
construction search, universal lower bounds and exhaustive closure active.
See `control/RESEARCH_PROGRAM.md` and the revision-3 team assignments.

## Established in the recorded research

- **E1:** exact algebraic construction at U, approximately 4.67553009360455.
  The degree-18 polynomial, coordinates and sign-checking programs are archived.
- **L1:** recorded certified unrestricted lower bound 4.5625. Certificate and
  verifier are archived; the fast CI does not rerun the old expensive verifier.
- **FC1:** audited five-chain theorem: all unsigned tilts <= beta implies
  `L >= 2 + 3/(cos(beta)+sin(beta))`. At L <= 4.6756 some tilt exceeds 7.45 degrees.
- **M1/TK1/PG1/AH1/CF1/TA1:** audited structural results: two large tilts,
  near-axis tokens, pinned gaps, anisotropic hitting, connected footprints and
  a two-angle necessary condition, with their respective restricted scopes.
- **SC1:** within the fifteen-near-axis class, F > D is excluded by analytic
  lemmas and a 16,120-leaf continuum certificate with independent geometry
  replay. F <= D survives. Both exceptional tilts exceed 2.40 degrees and at
  least one exceeds 18.19 degrees. The whole class is not excluded.
- **FF1:** audited exclusion with at most three tilts above 1/64 rad and all
  tilts <= 8.03 degrees. The later manuscript SC1/FF1 write-up still needs its
  own final adversarial check.

These are inherited audit statuses, not fresh full audits during repository
setup. See `claims.json` for evidence.

## New results and reviews — 23 September 2026

The recorded unrestricted interval remains `4.5625 <= s_17 <= U`, with
U approximately 4.67553009360455. No candidate below has been silently promoted.

- **New construction program:** B is assigned reproducible actual-packing
  search away from E1 as a persistent family. A is assigned independent exact
  candidate admission. The rational geometry/Sturm prototype passes controls;
  RC1 supplies a standalone proof that rational certificates suffice in
  principle for strict improvements. Both lemma and code await independent
  audit. No new packing or changed bound is asserted.
- **WP147 (Team B candidate):** proposed unrestricted lower bound 147/32 =
  4.59375, using 1,848 weighted unavoidable points. Master reproduced the exact
  default verifier run: 749,512 nodes and zero failures. Independent analytic
  and code audits are pending. Master's exact objection WP-1 shows false
  acceptance with invalid grid/failure options; it does not refute this default
  positive run. Producer repair, a complete article, and independent continuum
  replay are required. See `research/master/wp-review-20260923/REPORT.md`.
- **CM9 (new master proof, independent audit pending):** at L<=11689/2500,
  some square has width >2289/2000 and therefore unsigned tilt >9 degrees,
  without a restriction on the number of tilted squares. Its standalone proof
  uses four-line chord mass and the same three chain squares. Rational checks
  and 3,200 direct geometric sanity checks pass. If accepted, its all-tilts<=9
  exclusion contains all published numerical RP3/RP4/MP6/MP7 domains. This is
  not a new unrestricted side-length lower bound.
- **RP3/RP4:** Team A delivered three positive independent audits and exact
  replays of all 25 rows. The one proof wording objection has a written
  resolution. Status is now audit-delivered / master-review-pending.
- **MP6/MP7:** Team A delivered an independent analytic audit and a separate
  exact kernel/geometry audit, both SOUND. At maximum tilt 8.17 degrees there
  must be at least six tilts >4.8 degrees; at maximum 7.82 at least seven
  >5.25 degrees, conditional on final master acceptance. No audit restart.
- **Structural and obstruction candidates:** Team A has delivered positive
  cross-audit reports for Team B's frame/void, LP-support and DTL families,
  with explicit repairs where needed. They remain candidates for master
  integration. The fifteen-core actual-square conditions have useful audits
  but do not close F<=D. See the immutable references in MASTER_HANDOFF.md.

These statements distinguish observed reports from a fresh full master audit.
Revision-2 receipts are now confirmed for both teams: CM9/WP147 audits and
producer repair have been assigned, while useful existing research continues.
The immutable receipts are linked in MASTER_HANDOFF.md. Revision 3 adds the
construction campaign (B) and admission audit (A); its receipt is unconfirmed.
New prompts take effect at the next planning wave, including inside long runs.

A's newer handoff reports three fifteen-core closure routes and a separate
band-weight nine-degree proof with internal positive audit verdicts. These
reports are further candidate evidence, not canonical acceptance or a global
optimality proof. B's cross-audit of the fifteen-core claim is running. Master
must inspect the actual arguments and unresolved coverage before promotion.

## Corrections that must survive migration

1. The old all-seventeen-rotations-frozen MILP result was retracted: a big-M
   sign error and solver failures had been interpreted as zero objectives.
   The old 30-contact-pair / million-branch count was also retracted.
2. Positive ambient Hessian trace does not rule out second-order methods on a
   critical cone. The alleged universal prohibition was an overclaim.
3. The point-weight ceiling implication is proved; the claimed numerical cap
   at 4.64 has an unreplayed continuum-depth premise. It cannot close the family.
4. TA1 alone forces at least one large exceptional tilt, not both > 13.83.
   Relative angle cannot be varied independently of two fixed unsigned tilts
   in an asserted equivalence.
5. SC1 excludes F > D, not every same-column pair. Its reported 0.0115 SAT
   slack came from sampled leaf-centre geometry, not a uniform continuum bound.
6. Pinned geometry plus phase order has exact feasible witnesses in columns
   (1,2). They fail joint budgets. Do not reassign the refuted endpoint-phase lemma.
7. A witness at s' = 12303/12500 does not settle s = 3937/4000 or cap every
   refinement of the actual-core method.
8. Guaranteed lower bounds must be rounded down: old 13.826 and 8.29 degree
   roundings exceeded the associated certified thresholds.
9. Interior chords vanish on supporting edge lines. Generic phases must
   explicitly exclude all relevant projection endpoints.
10. Candidate-local certificates leave the global complement. The delivered
    local argument also lacks its written final closure chain.

## Remaining obligation

**OPT is unresolved:** determine an exact L_* with an admissible construction
and a universal matching lower bound, without assumed contacts, angles, symmetry
or neighbourhood. **G is also unresolved:** either prove the existing U optimal
or refute that conjecture by a certified smaller packing. Refuting G alone
would leave OPT unresolved. The accepted lower bound and upper bound remain
73/16 and U; numerical candidates cannot change either ledger entry.

The fifteen-core branch F<=D lacks final master acceptance of the new closure
candidates. Unrestricted mixed-angle configurations remain uncovered. E1-like
tilts near 36.6 and 39.8 degrees are outside the small-angle exclusions.

Team B supplied exact feasible overlapping relaxation configurations below U.
These are obstructions to methods valid on those relaxations, not packing
counterexamples and not universal ceilings for future geometric refinements.
In particular the newer offset witness does not satisfy all anchored chord
conditions. New positional information remains a meaningful research route.

The final Lean objective and standalone proof of the exact optimum are
unresolved. Historical SOLUTION.tex remains a partial working manuscript.
