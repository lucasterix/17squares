# btrans: independent derivation (written before opening check_transfer.py / TRANSFER_CHECKS.json)

Input: frozen `663c7194:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex`,
thm:wallframe (lines 661-690) and the penalty proposition (lines 694-719).
Out of scope (Team A audit, not duplicated): lem:clip, prop:localq, lem:del, and the
identity of thm:transfer. Both items below USE thm:transfer as a dependency.

Conventions. Q_p is the closed unit square centred at p (arbitrary orientation);
squares are pairwise interior-disjoint, contacts allowed; all Q_p lie in [0,L]^2.
C=[1/2,L-1/2]^2, F=[0,L]^2\C, f_p=|Q_p cap F|. P non-collinear, K=conv P,
b=|P cap dK| counts ALL boundary centres (vertices and centres in the relative
interior of hull edges). |.| is Lebesgue area; boundaries are null sets.

## (a) Wall-frame theorem

A1 (L >= 1 and K subset C). Q_p contains the closed disk of radius 1/2 about p
(inradius of a unit square). Q_p subset [0,L]^2 gives p in [1/2,L-1/2]^2 = C, so L>=1,
|C|=(L-1)^2. C is convex, so K = conv P subset C and |C\K| = (L-1)^2 - |K|.

A2 (supporting-line half-square). Let p in P cap dK. K is closed convex with nonempty
interior, p in dK, so there is a closed half-plane H with K subset H and p on the line
dH (supporting-line theorem; this holds for extreme vertices AND for centres in the
relative interior of an edge, where dH is the edge line). The point reflection
s(z)=2p-z maps Q_p onto itself (central symmetry) and maps Q_p cap int(H) bijectively
onto Q_p cap (R^2 \ H), preserving area; Q_p cap dH is a segment (null). Hence
|Q_p \ H| = 1/2. Since K subset H, Q_p \ K contains Q_p \ H, so |Q_p \ K| >= 1/2.

A3 (clipping to C). Q_p subset [0,L]^2 = C disjoint-union F. So
|(Q_p\K) cap C| = |Q_p\K| - |(Q_p\K) cap F| >= 1/2 - |Q_p cap F| = 1/2 - f_p,
and trivially >= 0. Hence |(Q_p\K) cap C| >= (1/2 - f_p)_+.

A4 (disjointness, every boundary centre). For distinct p != p' in P cap dK the sets
S_p=(Q_p\K) cap C and S_p' lie in Q_p, Q_p' respectively, and Q_p cap Q_p' is contained
in dQ_p (interiors disjoint), a null set. Distinct boundary centres are distinct
points (centre distance >= 1 by A1's disk), so each S_p comes from its own square.
Nothing here uses extremality, non-collinearity of consecutive boundary centres or
absence of contacts: collinear boundary centres on one hull edge each get the SAME
supporting line and the SAME half-plane argument, and their half-squares beyond that
line are still pieces of distinct interior-disjoint squares. Contacts (shared
boundary segments/points) are null. The S_p are closed (hence measurable) and
S_p subset C\K. By finite additivity up to null sets (disjointify
S_p \ union_{earlier} S_q, which differs from S_p by a null set),
|C\K| >= |union S_p| = sum_p |S_p| >= sum_{p in P cap dK} (1/2 - f_p)_+.

A5 (subtraction direction). From A1, |K| = (L-1)^2 - |C\K| <= (L-1)^2 - sum (1/2-f_p)_+.
thm:transfer (dependency): n = |K| + b/2 + 1 - E - I - B with E >= 0, so
n <= |K| + b/2 + 1 - I - B (dropping -E <= 0 is the correct direction).
Combining: n <= (L-1)^2 + 1 + sum_{p in P cap dK} [1/2 - (1/2 - f_p)_+] - I - B.
The sum has exactly b terms, matching b/2. Identity: 1/2 - max(1/2-f,0) = min(1/2,f)
(case f<=1/2: f; case f>1/2: 1/2). This is the displayed inequality.
"In particular": if all boundary edges have length <= sqrt2 then every B term has
factor (l^2-2)_+ = 0, so B = 0, and -I <= 0 by lem:del (dependency). Correct.

Verdict (a): SOUND, conditional only on thm:transfer (E>=0, I>=0, the identity), which
is Team A's audit scope. Remarks (not repairs): "projection width at least one" and
"inradius 1/2" both give K subset C; L>=1 is automatic.

## (b) Explicit edge penalty

Boundary edge e with squared length c, 2<c<4; it lies in exactly one triangle T of the
triangulation; a,b are the other two squared side lengths, a,b >= 1 (centre distance
>= 1). alpha = angle opposite e, in (0,pi).

B1. If alpha <= pi/2, cot alpha >= 0 and ((c-2)/4) cot alpha >= 0 >= -(c-2)^2/(4 sqrt(c(4-c))).
The right side is finite and negative for 2<c<4.

B2. If alpha > pi/2: cos alpha = (a+b-c)/(2 sqrt(ab)) < 0 so a+b < c < 4.
g(a,b) := (a+b-c)/(2 sqrt(ab)) on a,b>0. Direct differentiation:
dg/da = b (ab)^(-3/2) (a - b + c)/4, dg/db = a (ab)^(-3/2) (b - a + c)/4.
(Check: g = (a+b-c)(ab)^(-1/2)/2; dg/da = (ab)^(-1/2)/2 - (a+b-c) b (ab)^(-3/2)/4
= b(ab)^(-3/2)[2a - (a+b-c)]/4.) On the region {1 <= a, 1 <= b, a+b < c}: b < c <= c + a,
so a-b+c > 0; symmetric for b. Path: (a,b) -> (1,b) -> (1,1), coordinates decreasing,
so a+b stays < c and a,b stay >= 1; g strictly increasing in each coordinate along the
path, hence g(a,b) >= g(1,1) = (2-c)/2 in (-1,0).
The intermediate points need not be triangles for this argument (g is defined for all
a,b>0); the author's extra remark is nevertheless true: H = 4ab-(c-a-b)^2 with
0 < c-a-b < c-2 < 2 gives (c-a-b)^2 < 4 <= 4ab, so H > 0.

B3. alpha = arccos g(a,b) <= arccos((2-c)/2) =: alpha0 in (pi/2,pi) (arccos decreasing).
cot is strictly decreasing on (0,pi) so cot alpha >= cot alpha0 =
((2-c)/2)/sqrt(1-(2-c)^2/4) = (2-c)/sqrt(4-(c-2)^2) = (2-c)/sqrt(c(4-c)),
since 4-(c-2)^2 = 4c - c^2. Multiply by (c-2)/4 > 0: claimed inequality.

B4 (strict cap c<4). At c=4 the formula divides by zero; for c>=4 no finite bound exists
uniformly: squared sides a=b=(1+eps)^2, c=4 is a genuine triangle with alpha -> pi as
eps -> 0 (cot alpha -> -inf). So "every boundary edge shorter than two" is needed.
Edges with length >= 2 are outside the corollary; the signed B still applies.

B5 (no dropped adverse term). -B = -sum_e ((c_e-2)_+/4) cot alpha_e.
Edges with c_e <= 2 contribute exactly 0. For each boundary edge with 2 < c_e < 4,
-(c_e-2)/4 cot alpha_e <= (c_e-2)^2/(4 sqrt(c_e(4-c_e))) =: pen(c_e) >= 0. Summing over ALL
boundary edges with c_e > 2 gives -B <= sum pen. Replacing -B by sum pen in either
n-inequality (transfer or wall-frame) is in the valid direction. -I <= 0 and -E <= 0
are the only other dropped terms, both with proved sign (dependencies).
Sharpness remark: squared sides (1,1,c) with 2<c<4 are NOT realizable by packed unit
squares (distance exactly 1 forces a common frame and a face-to-face offset 0, so
c in {2,4}); the bound is valid but not attained. Not needed for validity.

Verdict (b): SOUND (the nondegeneracy remark is correct but unnecessary).
