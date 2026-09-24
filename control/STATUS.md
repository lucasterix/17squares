# Master status — 24 September 2026, completed external-bound admission

This file and claims.json are canonical. Frozen historical reports keep their
original status. OPT determines s_17; G is the separate conjecture s_17=U.

## Current bounds and evidence

**461300/99853 < s_17 <= U ≈ 4.67553009360455095.** The lower endpoint is
4.61979109290657266...; the remaining numerical gap is about 0.055739000698.
No improved upper packing or matching optimality proof has been accepted.

Latest master review: **b760269d84779ebb5941976a3aed8ae8702f8a67**,
`research/master/progress-review-20260924/REPORT.md`. A is pinned at 31b6b264, B at d7cda023;
B WIP was separately pinned at 138ec9f1. Late addendum 74fdea49bbb11c9a49d6de2ba494395429da9fce
(`research/master/progress-review-20260924-late/REPORT.md`) reads A e663d564 and B ea2f6bec.
Both queue-revision-8 receipts are
confirmed. Revision 9 is published with this checkpoint; receipt not yet assumed.

**EXT461 accepted:** the Kleddamag external certificate at a499e2c7 now has
complete A analytic/code audits, fresh complete Python and JS r2 replays,
a complete independently written 7853-row sweep, and master proof/code review.
Master freshly reconciled every recorded row, hashes and histograms, and ran
three fresh selected rows. No fresh full master geometric sweep is claimed.
The extra adversary sweep remains partial and is not counted as complete.
Source attribution, exact pins, raw records and acceptance reasoning are in
the frozen review. This incorporates an external result; it is not our invention.

Public primary research remains authorized under SOURCE_POLICY.md. The earlier
literature review is ed0775d. Its limited-check flags are historical and remain
unchanged; they do not describe today's completed admission.

## New deliveries and actual remaining gates

- **C14-SI20-FULL:** non-author closure/S2 audit and full kernel check delivered:
  4854/4854 PASS, 7732624 leaves, 0/1140 open multisets. Immutable release exists.
  Master inspected S2 and conditional closure; final kernel/coverage integration
  remains. Status is candidate-master-integration-pending, not awaiting new
  team audits. Only si20 is targeted. Remaining si12, moving cases and broader
  tilt-count classes stay separate.
- **H16W105:** A cross-audit SOUND, 113923 exact leaves and Bernstein check.
  Master verifies twenty retained proof/checker/certificate files match audited
  WIP and formal cfe8ee49. Correct third tilt to >2.9415 degrees or the exact
  2 atan((20-sqrt(359))/41); >2.9416 is too strong. Both full non-author audits and the release transfer are now delivered;
  versioned decimal correction and master proof integration remain. The exact 21/20 candidate changes no scalar bound.
- **MOM and ER6:** positive independent audits delivered; ER6 is now formally
  committed at 59d2e721. Original statements await master integration, with no
  repeat non-author audit requested. MOM's demonstrated exclusion overlaps S1.
- **ER6-Plus, released at 55fc5129:** positive audit reports seven five-obstacle cases and six
  stronger specified three/four-obstacle cases, each excluding eleven near-axis
  squares in radius-1/128 neighbourhoods. Consolidate scope wording repairs before integration. No universal reduction into these regions exists.
- **RTI/flow, released at 32500312:** eighteen family/mode computations and own adversary replays
  are delivered; earlier placeholders are filled. Added centre geometry gives
  exclusions; two-direction coupling gives zero additional gain in every tested
  case. Reopen with new information or domain, not another identical phase scan.
- **Construction:** cons-class, cons-lpx, cons-pt newly committed at d40d7d57.
  Inflation comparator at 2617990a is also delivered, bringing the total to
  eight reported formulations; still no below-U packing. Earlier 49 exports were freshly master-verified
  feasible and above U; no new master replay of these new campaigns is claimed.
- **WP-2:** repair and B acceptance-path audit delivered at 12d1f958. Resumed
  output is CONDITIONAL-ON-CACHE, never unconditional VERIFIED. A's cross-review at 21fedf5f recommends resolution under its exact
  exit/fresh-JSON/hash consumer rule; stdout alone is insufficient. Tool release
  integration remains separate. Accepted fresh WP147 remains valid.
- **Admission/rank adapter:** production admission release and audit delivered;
  v1.1 test-boundary/help-exit repair and non-author check launched at e663d564.
  Final integration separate. SI20 does not use the rank-cut adapter, but future
  rank-cut jobs must replace the canonical unrepaired module and pin executed bytes.

## Earlier accepted results retain their exact scopes

- WP147: s17 >=147/32, accepted with two complete fresh master replays. It is
  now a weaker valid lower bound, not the current frontier. No method ceiling.
- CM9: at L<=V=11689/2500 some width >2289/2000 and unsigned tilt >9 degrees.
- F15: at L<=V at least three unsigned tilts exceed 1/64 rad; whole fifteen-core
  class closed via I-X, 36 classes and 755924 Farkas leaves master-replayed.
- H16-R3: at L<=V at least two widths >5479/5000, second tilt >5.79 degrees;
  master analytic/code review and three exact covering replays completed.
- C14-FOUND: required token facts, no double sliders, chains, W14/X14/coupled
  rows, S1 and W+ accepted within their stated scope. Not blanket C14 closure.
- C14-O20-POINT: twelve fixed-tilt certificates, 28050 leaves accepted. The
  new full SI20 release is a distinct stronger candidate.
- RC1: a strict improvement has a rational strict certificate at some rational
  side below U. This does not imply a rational optimum or a finite complete search.
- FC1, M1, TKPG, TA1, SC1 and FF1 retain inherited scoped status in claims.json.

C14 merged 19/21 constant and 175/190 moving exclusions still need final master
integration; round-2 and SI20 additions must be tracked separately. Nine actual
16-square cross-pair packings pass the master's own exact walls and 1080 pair
checks; those cross-pair domains cannot be excluded using only these squares.
RP3/RP4/MP6/MP7 audits are delivered; their published domains lie inside CM9.
No duplicate audits or redundant count-only refinements are requested.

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

11. H16W's exact width threshold 21/20 implies third tilt >2.9415 degrees,
    not the too-large rounded lower bound >2.9416 degrees.

## Remaining obligation

OPT and G are unresolved. E1 supplies the inherited exact upper construction;
the lower bound does not match it. The unrestricted mixed-angle complement,
exhaustive coverage, standalone final English LaTeX and the Lean objective remain.
E1 has seven tilts above 1/64 and is outside F15/C14. No theorem reduces every
optimum to its contact pattern or neighbourhood. Relaxation witnesses and
failed searches do not decide packing optimality. Construction search remains
independent of the conjecture that U is optimal.
