# xfer-delaunay: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_f2125689-e08).

## Summary

xfer-delaunay: non-author audit of BOUNDARY-TRANSFER, lens 2. Run 20260925-14, queue A-20260925-027 revision 1. Pinned commit: 9f56007. Times (date -u): start 04:06:57Z, end 04:11:37Z. No computation: 0 CPU processes. check_transfer.py and TRANSFER_CHECKS.json were not opened.

Object: BOUNDARY_TRANSFER.tex, lines 557-653. This covers lem:del, the definitions of I, B and E, and thm:transfer. REPORT.md was read alongside it.

Dependency status, from claims.json at 9f56007:
- TRIANGLE-AREA: accepted-master-audited. Used only for E >= 0, through prop:localq.
- BOUNDARY-TRANSFER: master-proof-audit-pending.
- lem:clip and prop:localq: taken as given, per the brief (lens 1 audits them).

Verdicts:
- Item 1 (existence proof for lem:del by paraboloid lifting): PROVED, with three editorial clarifications.
- Item 2 (empty circle implies nonnegative cotangent sum): PROVED.
- Item 3 (pairing coefficient and sign direction): PROVED.

No objection affects validity. The full report text, with my own derivations and exact hand-arithmetic examples, is in the 'overall' field and in REPORT.txt. The REPORT.md write was refused, so REPORT.txt was written instead.

## Verdicts

### 1. lem:del existence via finite paraboloid lifting (all centres are vertices; collinear boundary centres; cocircular cells with any refinement; non-collinear n>=3; edge-to-edge triangulation of K): **SOUND**

PROVED. My own derivation:
(a) Every lifted point phat is exposed by the nonvertical plane z=2p.x-|p|^2. The vertical difference at any other lifted point r is |r-p|^2>0. So phat is a vertex of Kh and the lowest point of Kh over p. No point is dropped.
(b) The lower function f is convex and piecewise affine. For x in int K, no supporting plane at (x,f(x)) is vertical. So the 2-dimensional lower faces project to closed cells that cover K and meet in common faces. Vertical facets exist only when 3 or more points are collinear on a hull edge, and they project to boundary segments.
(c) Each cell is the convex hull of exactly the points of P on one circle. All other points of P lie strictly outside that circle. A line meets a circle at most twice, so there are no extra points on cell edges or in cell interiors. Collinear hull points split a hull edge into m-1 boundary edges, so b = |P ∩ boundary(K)|. I re-derived the Euler count |T| = 2n-b-2.
(d) Any choice of diagonals keeps every open circumdisk empty of ALL of P. Triangles in different cells still meet in a common face, because each cell edge carries only its two endpoints.
Exact checks: P={(0,0),(1,0),(2,0),(1,1)} (the lift of (2,0) lies strictly above the plane z=x+y); and the 3x3 grid with arbitrary diagonals.

Repair or gap: Editorial only; each clarification is proved in the report.
C1: 'meet along common edges' should say 'meet in a common face (edge, vertex or nothing)'.
C2: define lower faces as the 2-dimensional faces that have a nonvertical supporting plane from below; vertical facets project to boundary segments.
C3: justify that C and D lie on opposite sides of AB: the two triangles share the full edge AB and have disjoint interiors.

### 2. Empty circle implies cot(alpha)+cot(beta) >= 0 (signs, weak equality, nonconvex unions, obtuse angles, every interior edge after cocircular refinement): **SOUND**

PROVED. With A=(0,0), B=(l,0), C=(x,h), D=(y,-k), the power of D with respect to circle ABC, divided by lk, equals (x^2+h^2-lx)/(lh) + (y^2+k^2-ly)/(lk). I checked each term directly from the dot and cross products: they are cot(ACB) and cot(ADB).
The sum equals sin(alpha+beta)/(sin(alpha) sin(beta)), so it is >= 0 iff alpha+beta <= pi. It is 0 iff D lies on the circle.
Convexity is never used. Exact nonconvex instance: P={A(0,0), B(2,0), C(6,2), D(6,-2)}. The only triangulation is the fan around B, and the union of ABC and ABD is reflex at B. The cotangent sum is 7+7=14 and the paired term is 7.
Exact obtuse instance: A(0,0), B(4,0), C(2,1), D(2,-5). Here cot C = -3/4 and cot D = 21/20, with sum 3/10. Putting D at (2,-4), on the circle, gives sum 0. The other diagonal has sum -1/6, so it is not chosen.
Empty circles are global, so the property holds for every interior edge. Across a diagonal inside one cell the sum is exactly pi. Across two different cells it is even strict.

Repair or gap: None.

### 3. Pairing coefficient (l^2-2)_+/4 is common to both triangles; correct opposite angles; sign convention q = area - sum p; direction of use of I >= 0: **SOUND**

PROVED. The coefficient depends only on the length of the edge. The two angles used are the angles opposite e in each triangle, i.e. exactly the angles of lem:del. So each paired interior term is >= 0, and I >= 0.
Area(T) = q(T) + sum p, so the corrections are added back. This gives |K| = |T|/2 + E + I + B = n - b/2 - 1 + E + I + B. From E >= 0: n <= |K| + b/2 + 1 - I - B. The step I >= 0 is used only to drop -I from an upper bound on n. If all boundary edges are <= sqrt2, then B = 0.
Exact hand check of the full identity on the actual 4-square packing A(0,0), B(4,0), C(2,1), D(2,-5):
- |K| = 12, I = 21/20, B = 42/5.
- q = 13/8 and q = 37/40; both agree with the N/(16 Delta) formula of lem:clip.
- E = 31/20.
- 1 + 31/20 + 21/20 + 42/5 = 12, so the identity holds.
This check includes a negative p = -21/8. The 3x3 grid is exact with equality for any choice of diagonals.

Repair or gap: None.

## Overall

xfer-delaunay: non-author audit of lem:del, the empty-circle cotangent sign and the pairing step of thm:transfer

Run 20260925-14, queue A-20260925-027 revision 1, lens 2 of 3.
Times (date -u): start 04:06:57Z, end 04:11:37Z.
Object: git show 9f56007:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex, lines 557-653, read together with REPORT.md.
Compute: NONE. No process was run; check_transfer.py and TRANSFER_CHECKS.json were not opened. All examples are exact hand arithmetic with rationals.

DEPENDENCIES (claims.json at 9f56007)
- TRIANGLE-AREA: accepted-master-audited. Used only for E >= 0, through prop:localq.
- BOUNDARY-TRANSFER: master-proof-audit-pending. This is the object.
- lem:clip and prop:localq: treated as given, per the brief; lens 1 audits them.
- Wall-frame theorem and edge penalty: out of scope (Team B).

CONVENTIONS
- P is finite, distinct and not all collinear, with n >= 3. K = conv P.
- A triangulation is edge-to-edge, has vertex set exactly P, and covers K.
- An empty circumdisk means an empty OPEN disk: points on the circle are allowed.
- alpha_{T,e} in (0,pi) is the angle of T opposite the edge e.

ITEM 1: lem:del. PROVED (SOUND)
(a) Every point is exposed. Write phat = (p, |p|^2) and Kh = conv(lifted points). The plane z = 2p.x - |p|^2 has vertical gap |r-p|^2 > 0 at every other lifted point r. So phat is a vertex of Kh and is the lowest point of Kh over p. No point is dropped.
(b) The lower cells cover K. The lower function f is convex and piecewise affine. For x in int K, no supporting plane at (x, f(x)) is vertical. Hence the 2-dimensional lower faces project to cells that cover K, and two cells meet in a common face. Vertical facets occur only for 3 or more collinear hull points, and they project to boundary segments.
(c) Each cell is cocircular and clean. A cell is the convex hull of exactly the points of P on one circle, and every other point of P is strictly outside that circle. A line meets a circle at most twice, so a cell has no extra points on its edges or in its interior.
  - Consequence for collinear hull points: an edge with m such points splits into m-1 boundary edges, so b = |P ∩ boundary(K)|.
  - I re-derived the Euler count |T| = 2n-b-2.
  - Exact check: P = {(0,0),(1,0),(2,0),(1,1)}. The lift of (2,0) lies above the plane z = x+y, so the two cells are (0,0)(1,0)(1,1) and (1,0)(2,0)(1,1), and b = 4.
(d) Refining the cells. Any choice of noncrossing diagonals keeps every open circumdisk empty of ALL of P. Across cells, T1 ∩ F and T2 ∩ F are faces (F, an endpoint of F, or empty), so the result is edge-to-edge. The coplanar-lift case (all points on one circle) is handled correctly by the text.
Editorial clarifications. Each is a standard fact, proved above:
- C1: 'meet along common edges' should read 'meet in a common face (edge, vertex or nothing)'.
- C2: define lower faces as the faces with a nonvertical supporting plane from below.
- C3: C and D lie on opposite sides of AB, because the two triangles share AB and have disjoint interiors.

ITEM 2: empty circle implies a nonnegative cotangent sum. PROVED (SOUND)
Place A = (0,0), B = (l,0), C = (x,h), D = (y,-k). The circle through A, B, C is X^2 + Y^2 - lX + vY = 0 with v = (lx - x^2 - h^2)/h. The power of D, divided by lk, is (x^2+h^2-lx)/(lh) + (y^2+k^2-ly)/(lk). These two terms are exactly cot(ACB) and cot(ADB), which I checked from the dot and cross products.
- Sign and weak equality: cot(alpha) + cot(beta) = sin(alpha+beta)/(sin(alpha) sin(beta)). So the sum is >= 0 iff alpha + beta <= pi, and it is 0 iff D lies on the circle.
- Nonconvex union: the derivation never uses convexity. Exact instance P = {A(0,0), B(2,0), C(6,2), D(6,-2)}. The only triangulation is the fan around B, and ABC ∪ ABD is reflex at B. The cotangent sum is 7 + 7 = 14 and the paired term is 7.
- Obtuse angle: exact instance A(0,0), B(4,0), C(2,1), D(2,-5).
  - cot C = -3/4 and cot D = 21/20, with sum 3/10.
  - Moving D to (2,-4), on the circle, gives sum 0.
  - D = (2,-k) with k < 4 gives a negative sum.
  - The other diagonal has sum -1/6, so it is not chosen.
- Every interior edge: the empty circles are global, so the property holds after any refinement. Inside one cell the angle sum is exactly pi. Across two different cells the inequality is even strict.

ITEM 3: pairing coefficient and sign direction. PROVED (SOUND)
- Common coefficient: (l_e^2 - 2)_+/4 depends only on the length of e. The two angles are the ones opposite e in each triangle, as in lem:del. So each paired term is >= 0, and I >= 0.
- Sign convention: q = area - sum p, so area(T) = q(T) + sum p; the corrections are added back.
- Global identity: |K| = |T|/2 + E + I + B = n - b/2 - 1 + E + I + B.
- Direction of use: E >= 0 gives n <= |K| + b/2 + 1 - I - B. I >= 0 only lets -I be dropped from this upper bound on n. If all boundary edges are <= sqrt2, then B = 0 and eq:hullonly follows.
- Exact hand check on an actual packing: axis-parallel unit squares centred at A(0,0), B(4,0), C(2,1), D(2,-5).
  - n = b = 4 and |K| = 12.
  - I = 21/20 (with p = -21/8 and p = 147/40).
  - B = 3/2 + 3/2 + 27/10 + 27/10 = 42/5.
  - q = 13/8 and q = 37/40, matching N/(16 Delta) from lem:clip; so E = 31/20.
  - 1 + 31/20 + 21/20 + 42/5 = 12 = |K|, and the inequality reads 4 <= 111/20.
- 3x3 grid: 9 - 4 - 1 = 4 = |K| for every choice of diagonals.

OBJECTIONS
None affects validity; C1-C3 are editorial.

NEGATIVE CONTROL
The object excludes nothing. It is an identity plus inequalities valid for every packing with non-collinear centres, so E1 at U and at V is untouched. Lens 3 owns the numerical controls.

REPLAY
There is no machine replay; all arithmetic is shown by hand.
Source: /Library/Developer/CommandLineTools/usr/bin/git show 9f56007:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex | sed -n 557,653p

RELEVANCE
- Validity stage: the lens-2 part is an independently audited candidate, verdict PROVED -> SOUND. Admission still needs lens 1, lens 3 and master review.
- Exact gain against the accepted scopes (23099/5000 < s_17 <= U): none on the scalar interval. The gain is structural. Once admitted, n <= |K| + b/2 + 1 - B holds without any premise on interior edges, and B = 0 whenever the hull edges are <= sqrt2.
- Remaining gap: B has no sign and no uniform bound; control of long hull edges belongs to Team B. lem:clip is pending lens 1.
- Proposed decision: accept items 1-3 as SOUND with C1-C3 applied as edits. Lens 2 needs no resolver or adversary. The interval stays unchanged, and E1 is not assumed optimal.

## Adversary should attack

Cases where the premises can be violated:
- Degenerate lower faces when the lifted points are coplanar.
- An interior vertex of the triangulation that lies on a hull edge.
- The statement b = |P ∩ boundary(K)| when centres are collinear on the hull.
- Whether prop:localq applies to every Delaunay triangle, which needs 3 distinct packed squares with non-collinear centres. This is guaranteed because every triangle is inscribed in a circle.

## Files written

- xfer-delaunay/REPORT.txt
