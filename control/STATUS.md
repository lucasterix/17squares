# Master status — migration baseline, 22 September 2026

This file and `claims.json` are the live authority. Archived registries retain
old wording, including later corrections. This is a per-file snapshot of live
research, not an atomic snapshot of all workers. Later results require a dated
import with provenance.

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

## New master theorem: analytic audit pending

`research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex` uses actual
chord cores and reflected probes. Twenty-five parameter certificates pass
rational arithmetic and a separate Hutton/Lagrange kernel; 350 direct rational
chord checks also pass. Master executed both kernels. This is not an independent
analytic audit. Subject to acceptance of the written proof, at L <= 4.6756:

- At most four tilts above 1/64 rad implies some tilt > 8.28 degrees.
- All tilts <= 8.20 degrees implies at least five tilts > 4 degrees.
- All tilts <= 8.01 degrees implies at least five tilts > 4.5 degrees.

Team A audits this. Team B may explore extensions conditionally but cannot
treat it as accepted until the audit and master review close.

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

### New midpoint-probe candidate after team startup

The master supplied a second standalone proof in
`research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex`.
It uses two-wall interval coverage and adds the chords of adjacent chain squares
on adaptively positioned midpoint lines. It does not depend on RP4's reflection
argument. Four parameter domains pass two arithmetic implementations; independent
analytic audit is pending. The claimed conclusions at L <=4.6756 are:

- all tilts <=8.17 degrees implies at least six tilts >4.8 degrees;
- all tilts <=7.82 degrees implies at least seven tilts >5.25 degrees.

Read `control/MASTER_HANDOFF.md` for audit routing and exact scope. These are
additional restricted-domain results, not a new unrestricted lower bound.

**G is unresolved:** prove every admissible packing has L >= U without an
assumed contact pattern, angles, symmetry or neighbourhood. The fifteen-core
branch F <= D and many other tilt domains remain. The final Lean objective is
unresolved. Historical `SOLUTION.tex` is a partial working manuscript.

The captured r4 DTL draft is in progress, with no independently reviewed numerical result; an initial
certificate program was captured. F2's captured report had no new result. Neither is promoted from a plan.
