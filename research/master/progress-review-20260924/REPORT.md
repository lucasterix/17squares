# Master progress and EXT461 acceptance — 24 September 2026

The accepted interval is now **461300/99853 < s_17 <= U**, with
461300/99853 = 4.61979109290657266... and U = 4.67553009360455095...
The remaining numerical gap is approximately 0.055739000698. OPT and G remain
unresolved. This incorporates an external result after review; it is not a new
lower-bound discovery by this project. There is no new accepted upper packing.

## Immutable scope

This review reads Team A at `31b6b2642877b6fb6ce0d44f96938633b94a2fb9`,
Team B at `d7cda0237eb3ef0ef72b6b548fcc19d10366c712`, and the separately labelled
B WIP snapshot `138ec9f14f39d33d28fb3644d7aec1b950392f9a`. Both revision-8
queue receipts are confirmed and frozen here. The old main was `8aa475bd`.
No team checkout was changed and no PR was merged. A checkpoint is evidence of
delivered files, not evidence that its workers are currently running.

## EXT461: accepted as an exact computer-assisted lower bound

Source: [Kleddamag v1.0.0](https://github.com/Kleddamag/17-squares-certified-bound/tree/a499e2c739ce7853fa04c8bcdc85caf1c2b01b37),
certificate SHA-256 `0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec`.
Credit the stated Joshua Levy / Guzhou / Mira method lineage. This is a public
computer-assisted release, not a claimed journal theorem or Lean formalization.

The previously missing computational premise has now been delivered:

- Fresh r2: both complete original engines pass all 7,853 intervals; pre/post
  integrity checks pass; timeout is false; the earlier unsuccessful r1 remains
  historical evidence. R2's Python minima and JS histogram are preserved here.
- A's independently written `indep_sweep.py` also completes all 7,853 intervals.
  It uses the other sweep axis, logical triple unions, exact domain projection
  and a different range-minimum structure. Its full row records are now frozen
  here as compressed data, not left solely in a temporary directory.
- Separate analytic, implementation and adversarial reviews are delivered.
  The master read the argument, the independent sweep implementation in full,
  and the completed audit records. Boundary coverage and the strict inequality
  are justified below; no appeal to reviewer votes is involved.
- The master's new `check_records.py` independently reconciles every row,
  original raw-file hashes and three histograms. Every interval minimum agrees;
  the minimum is 1,000,020,517 units. Five corrupt-record controls are rejected.
  The master additionally executed three fresh rows, including the unique
  minimum row 6237, with previously absent output. All agree.

The master did **not** repeat a complete geometric sweep this turn. Acceptance
uses the audited algorithms and their complete recorded executions, plus the
master's analytic/code inspection and fresh checks. Reconciliation of logs is
not itself a new geometric proof. The independent runner automatically skips
existing output rows; its resume interface is not accepted as a validator of
untrusted cached records. This admission does not depend on such a claim.

### Load-bearing argument checked by the master

Set L=4613/1000 and A=99853/100000. Assign nonnegative weights to sites and to
triples. A closed core earns a site's weight when it contains that site and a
triple's weight when it contains at least two of its three distinct sites.
For pairwise disjoint closed cores each site is counted at most once; a triple
cannot charge two cores because two subsets of size two in a three-element
set intersect. Thus the sum of core charges is at most M=16,998,427,356 units.

For each parent orientation, square symmetry and the exact chained catalogue
select a concentric closed core strictly inside the parent's interior. The
containment checks are positive quadratic inequalities on entire closed
half-angle intervals, not samples. Parent centres lie in the checked square
with half-width L/2 minus A/2 times the minimum endpoint value of cos(phi)+sin(phi).
This is the safe domain direction: the sine-cosine width is concave in phi on
the relevant interval, and its minimum occurs at an endpoint. The catalogue
extends beyond tan(pi/8); it includes the irrational diagonal orientation.

For a fixed core each site's capture region is a closed rectangle in centre
space. Each triple's qualifying region is a finite union of intersections of
such rectangles. The logical charge is therefore upper semicontinuous with
finite range, and is constant on generic arrangement cells. Every point of the
closed centre square is a limit of generic interior points. Consequently a
lower bound on all generic cells extends to event lines and the domain boundary.
This argument uses nonnegative logical charges; it does not incorrectly infer
positivity from the signed inclusion-exclusion implementation.

The sweep checks every generic cell meeting the domain: on an open slab the
projection of the interior domain is an interval. Its endpoints are obtained
from affine boundary functions at the clipped slab ends and their kinks.
Exact floor/ceiling comparisons select all intersecting open cells; sentinels
also include possible zero-charge cells. Updates maintain the site contribution
and the union of active pair intervals for each triple. Integer range minima
therefore bound every centre. All 7,853 rows give charge at least Gamma=1,000,020,517.

The prescribed closed cores of hypothetical interior-disjoint parents are
disjoint even at parent boundary contacts. But
17 Gamma - M = 1,921,433 > 0, a contradiction. Scaling excludes unit squares
at side L/A=461300/99853. The optimum is attained: bounded centres, orientations
modulo pi/2 and container side form a compact parameter set, and containment
and interior-disjointness are closed conditions. Excluding the endpoint thus
proves the **strict** inequality. No assertion about the entire remaining
interval up to U follows.

### Audit wording correction

The extra `xaudit-ext461-indep/REPORT.txt` has a stale claim in section 8 that
its own second cover is complete, while section 3c says PENDING. The final
ledger correctly records this extra adversary's cover as partial. That partial
run is **not** counted as a complete replay here. Its analytic/code review is
useful independently. The completed `ext461-indep` run, and fresh r2, are
distinct and their full records have been checked. No missing run is silently
upgraded by the final recommendation.

## SI20: independent audits complete, master integration remains

The immutable release `team-a-si20-20260924` exists. The non-author kernel
reports 4,854/4,854 PASS, 7,732,624 exact leaves, and no unsupported/missing
records. The separate closure audit checks S2, typing, signed-coordinate order,
closed domain union and the pigeonhole implication. The master inspected its
S2 derivation: relative projection width is bounded using
w(1-eps^2/2)-|cos(t)-sin(t)| eps; separation along either square's edge normals
then gives the stated twelve necessary options.

Fourteen excluded single types leave two cells. The six excluded same-cell
sign pairs force three exceptional squares into a contradiction. The master
rechecked all 1,140 multisets, conditional on the geometric certificates.
The realizable cross-pair 16-square examples are not premises of this exclusion.

Canonical status becomes **candidate-master-integration-pending**, rather
than awaiting team audits. This review does not claim a fresh SI20 leaf replay
or complete master kernel/union integration. Only this si20 class is at issue:
the remaining constant si12, moving cases and unrestricted complement stay
separate. The rank-cut repair is not a dependency of SI20, but the uncorrected
canonical adapter must not be used for future rank-cut tiles. S2 demonstration
wording must not claim that its witness survives every S1 row.

## H16W: positive cross-audit and a necessary numerical correction

A's independent checker reports all 113,923 leaves pass, with a separate
Bernstein check and nineteen rejected mutations. The formal B producer is
`cfe8ee49b15e93d5b482805b389dea335dea3c2f`. The master compared all twenty
retained proof/checker/certificate files against audited WIP
`b80738a`: they are byte-identical (H16W_TRANSFER.json). Deleted discovery
subcertificates do not replace the final root-cover certificate.

The claimed consequence is three widths >21/20, hence the third unsigned tilt
exceeds 2 atan((20-sqrt(359))/41). This threshold is between 2.94157493 and
2.94157494 degrees. **Use >2.9415 degrees, never >2.9416 degrees.** The latter
still appears in the B handoff and formal release. A's cross-audit found this
repair; it is a real overstatement of the decimal corollary. The exact-width
theorem is not disproved by it. Master proof integration and the final B audit
remain separate obligations. Do not repeat the accepted H16-R3 audit.

## Other genuine updates and their limits

- **ER6:** the original independent audit is now formally published at
  `59d2e721`; MOM's audit was already delivered. Final master integration of the
  original statements remains pending; neither needs another identical audit.
- **ER6-Plus, WIP:** producer and independent audit report seven five-obstacle
  cases and six stronger cases: one specified three-obstacle set {0,3,4} and
  five specified four-obstacle sets already bound additional near-axis cores
  by ten, uniformly on radius-1/128 neighbourhoods. Eleven such squares are
  excluded, with the other squares unrestricted. This is broader restricted
  spatial coverage, not a global classification. Audit wording repairs W1-W4
  and a formal pinned release remain to be integrated. The ten E1V near-axis
  squares show sharpness of these strip capacities, not optimality of E1.
- **RTI/flow, WIP:** the former placeholders are filled. Eighteen family/mode
  combinations are reportedly reproduced by the adversary. All have zero
  improvement from two-direction coupling over the better strip bound. The
  added centre geometry can strengthen a line relaxation; the tested flow
  coupling contributes no further strength. Repeating the same phase search
  needs a new mechanism. This is no general impossibility theorem for flow.
- **WP-2:** B's versioned repair is formally available at `12d1f958`; resumed
  output is CONDITIONAL-ON-CACHE, never unconditional VERIFIED. Its B audit
  is delivered and A has created the cross-review brief. Fresh WP147 stands.
- **Construction:** cons-class, cons-lpx and cons-pt have been committed with
  internal audit notes; no below-U packing is reported. This review does not
  claim fresh master replay of those new exports. Failed campaigns exclude
  no configurations. Independent actual-packing search remains mandatory.

## Next decision boundary

Dispatch revision 9 preserves active work and consumes completed audits rather
than starting them again. A targets remaining C14 coverage, applies the adapter
repair where needed, and completes the already launched WP-2 cross-review.
B corrects H16W's decimal statement, publishes ER6-Plus and completed flow
evidence, and tests any new charging work against the accepted EXT461 benchmark.
Master's next substantive proof review is SI20's certificate/coverage integration,
then H16W's exact theorem and the scoped MOM/ER6 results. The general mixed-angle
complement and matching lower bound remain the decisive open obligations.
