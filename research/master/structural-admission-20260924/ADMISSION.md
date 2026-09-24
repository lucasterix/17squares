# Scoped admission of original geometric results

Master review against main `7acccd2ecfe644e44a1b6717321b77d6977bc336`.
A read through `264def41b180b7df6f296d8051856fa190f3d638`; B through
`940a18bf663bde70adeb1b23a9ecb1d9aae0fd3f`. This review is distinct from the
new short-neighbour manuscript, which has no independent audit yet.

## RR-038: rotation, full-distance spatial graph, and one-body quartics

**Decision: admit the original ROTATION-ARC and SPATIAL-ELIM claims, and the
mathematical FREE-SQUARE-Q4 theorem with the polynomial-count erratum.**
Category: verification of substantive proof ingredients. Bounds unchanged.

Evidence read in full: B run 20260924-06 `rotarc-audit/AUDIT.md` and
`rotarc-audit-check/CHECK.md`. The complete original analytic audit is SOUND
on items 1-6 and 8; item 7's specific objection is correct. The non-author
finding check confirms it and independently checks extreme-point completeness
and determinant-zero endpoints. Master read the actual finding, rather than
relying on the earlier intake summary. The source package bytes match the
previous author freeze a0ae5580 (B names its later 5b7ff746 intake pin).

The adopted correction is exactly the root's existing
`research/master/quartic-complexity-20260924/ERRATUM.md`: O((m+1)^4) counts
**event polynomials**, not arithmetic operations. The procedure as written
makes O((m+1)^5) exact sign queries and O((m+1)^4 log(m+2)) root-order queries.
Neither count is a bit-time bound. The separately authored BIT_COMPLEXITY.tex remains audit-pending; the later
partial addendum and its two wording clarifications are recorded in
LATE_DELIVERIES.md and BIT_WORDING_REPAIR.md. B's proposed incremental sweep is
not needed for admission and is not declared implemented here.

Master analytic scope checks:
- The single-obstacle orientation set is connected on the quarter-turn circle;
  intersections over several obstacles need not be connected. Endpoints,
  singletons, wraparound and unequal sides remain included.
- The six-probe robust exclusion uses only the left wall, three centre boxes
  and two frame boxes, all moving-square angles free. The other fourteen
  squares are unrestricted. It does not close a global angle class.
- The distance-<sqrt(2) graph is planar, degree <=8, five-degenerate at fixed
  centres; union graphs over boxes need not have these properties. Only its
  independent sets support independent angle elimination.
- For one free square among fixed rational obstacles, an extreme point of a
  chosen feasible half-plane chamber supplies two independent support lines.
  FF/RR/mixed determinants, endpoint treatment and the cancellation to quartic
  tests are valid. Contacts and lower-dimensional chambers are retained. The
  degree-four field witness follows because the centre is rational in q.
- This is a complete finite one-body theorem, not a universal cover of all
  sixteen-obstacle families and not a practical runtime claim.

Fresh unchanged independent scripts were run in an isolated temporary clone:
`audit_probes.py`, `audit_kernel.py`, `audit_quartic_algebra.py`, `check_items.py`.
All JSON results agree with the released originals; hashes are recorded in
REPLAY_RESULTS.json. The tests include isolated irrational angle endpoints,
400 exact kernel instances, a generic mixed-pair identity, 600 fixed-angle
branch-clipping comparisons (58 zero-area feasible sets), and 120 box-local
comparisons. These controls support the analytic proofs; finite tests do not
replace them.

**Not admitted by this decision:** the new complete solver implementation,
its algebraic kernel, the new orientation-path theorem, the bit-complexity
supplement, or B's superseded FSX-P1 proposal. Their existing audit work stays
active. B's six proposal defects are preserved: strict prefilter, rational-only
old witness cross-check, seeded inputs, removal/definition of a nonlinear
spare-hole query, calibrated cap, and scope restricted to the 568 screened raw
records. The proposal was never run and is superseded, so no repair campaign
or new implementation is commissioned. The root prototype already contains an
isolated irrational witness control, but its software still needs its own audit.

## RR-039: original core-bar ceiling, not the later joint extension

**Decision: admit COREBAR-CEILING for the original c73df17a witness only.**
Category: method obstruction, with fresh verification. It proves a limitation
of the specified necessary conditions; it is not a better packing.

A run 20260924-17 `corebar-audit/RESULT.md`, `REPORT.txt`, and the independent
`resolve/corebar-audit-f0/RESOLUTION.md` were read. Master freshly replayed
unchanged `audit_check.py` and `check_v14.py`. Both passed and reproduced their
released JSON exactly. The independent checker confirms 320 bar tests, 21 T-T
pairs, 45 S1 and 70 S2 tests, width/rank screens, all ten actual overlaps,
strict perturbation margins, L<U, stronger-model rejection, legal controls
and mutations. The resolver also supplies a legal exact contact control.

Repairs adopted here, without editing frozen proof bytes:
1. **Necessary rows use disjoint interiors/open chords.** Requiring disjoint
   closed bars would reject legal contacts and is not a necessary condition.
   The displayed witness satisfies the stronger strict closed-bar inequalities,
   hence certainly the proper open/interior necessary rows. This implication
   is all the ceiling proof needs. The contact control establishes why the
   distinction matters.
2. Dependencies are E1 for the root enclosure and ATC, C14-FOUND (S1), S2,
   CM9, H16-R3, H16W105, FC1-RANK for necessity/relevance of the rows. All are
   accepted or inherited exact. The previously abbreviated dependency list
   is repaired in the current registry.
3. The old pair/wall exclusion is at the witness's specified tilted frames;
   it is not quantified over all possible frames of both bodies. Its three
   original exact-rotation tests may now use admitted ROTATION-ARC. A's PW
   argument independently corroborates and extends them; no separate PW
   admission is required for the ceiling. Stronger all-chord/full-corner
   models remain outside the ceiling.
4. RR-033's unconditional category at the earlier reported stage was premature.
   This append-only superseding record establishes the now-admitted category;
   earlier wording is not used as evidence of earlier acceptance.

Precise implication: for the stated ten-near/seven-tilted typing, the necessary
open/interior version of the listed rows has a strict overlapping witness at
L=2337/500 and throughout its stated rho=1e-8 centre box. The witness continues
to satisfy the rows when the container side increases through V. Consequently
these rows alone cannot establish L>=U. They exclude no actual alternative
packing and close no global class.

This RR-039 decision does not admit the later joint witness. It is split into
JOINT-CEILING to prevent the old audit being inherited by changed data.
During this turn A's separate run-18 audit then arrived and was replayed; the
separate RR-041 admission is in LATE_DELIVERIES.md. The two decisions must not
be conflated.

## Global relevance and next action

Before and after: **461300/99853 < s17 <= U**, OPT and G unresolved.
The reviews remove uncertainty from useful earlier tools and one precisely
scoped failed model. They do not add a new global exclusion. Keep existing
software/path/addendum and joint/adaptive-core audits, C13, the named-consumer
design, and independent construction. No repeated original audit or LP scan.
