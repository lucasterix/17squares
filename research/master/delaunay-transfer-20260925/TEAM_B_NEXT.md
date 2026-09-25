# B-013: boundary geometry after interior-edge transfer

B012 remains closed; do not repeat any packing solver call. TRIANGLE-AREA
has been admitted. A new master proof proposes a global boundary transfer;
Team A independently audits its clipped metric lemma and Delaunay pairing.
Do not duplicate that audit or assume it is already accepted.

Start with an independent analytic review of the wall-frame theorem and
the explicit edge penalty in frozen BOUNDARY_TRANSFER.tex. These are your
two exact inputs, not a request for a global triangulation census.

- Wall-frame: prove the supporting-line half-square inequality, disjointness
  and subtraction direction for every boundary centre, including collinear
  centres and contacts. Attribute the original N1 idea to A026 tri-global.
- Edge penalty: verify every derivative, the intermediate-triangle domain,
  cotangent monotonicity, and the strict edge-length cap below two. Check
  that no adverse B term is silently dropped. An edge of length two or more
  is outside that penalty corollary; the signed general formula still applies.

Then, only if these arguments hold, pursue ONE bounded independent geometric
implication linking a consecutive hull-centre gap, the actual two square
orientations and the area lost toward the container wall. Seek a quantified
local inequality or an exact obstruction to a specific proposed inequality.
The aim is to learn whether boundary data provide new joint information
beyond area and perimeter. Merely restating the final n-bound or proposing
an unproved uniform boundary sum is not a result. Preserve actual shared
square identities and use an exact nonvacuous packing control.

Do not attempt to exclude E1 at U, assume b<=4, count only extreme vertices,
or infer an n=17 exclusion from a smaller example. No mesh, E1 numerical
census, lower-bound ladder, new weight optimization, or construction scan.
The independent search for better seventeen-square packings stays outcome
open; this task neither replaces it nor reopens its stopped campaigns.

Use independent author/adversary roles only for concrete mathematical work.
Before consuming the author's finite controls, preserve your own derivation.
Deliver proved statements with full domains or an explicit unresolved step.
If the only result is a correct audit, classify it as verification.

TOTAL assignment cap: 45 elapsed minutes, 3 aggregate CPU minutes, at most
two CPU processes, including all researchers and adversaries. No reset or
automatic expansion. A failed boundary inequality is useful when its exact
counterexample and restricted scope are supplied. A status report is not.
