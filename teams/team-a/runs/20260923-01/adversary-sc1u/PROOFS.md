# adversary-sc1u — proofs behind the verdicts

Constants (SAME_CELL.tex, TOKEN_STRUCTURE.tex): V = 11689/2500, s = 3937/4000,
d = V - 4s = 3693/5000, gamma = V - 4 = 1689/2500, D = s + d = 34457/20000,
h = s - d. Bands C_k = (ks+d, (k+1)s), windows B_i = (i+gamma, i+1), both open.
Q_theta = R_theta [-1/2,1/2]^2, w(theta) = |cos theta| + |sin theta|,
f = w - gamma (w^2 - 1), W(x) = |cos x| + |sin x|. n(theta) = (cos theta, sin theta),
perp(x, y) = (-y, x). Unless stated otherwise, every set below is a subset of R^2
and every statement is exact.

## 0. Object under audit

For a cell (k, r) in {0,...,3}^2 and an orientation theta, SAME_CELL.tex defines the
individual-condition centre set

R(theta) = [w/2, V - w/2]^2 ∩ ([ks + f/2, (k+1)s + d - f/2] x [rs + f/2, (r+1)s + d - f/2])
           \ ⋃_{24 open rectangles R} (R ⊕ int Q_theta)
           \ (k, r in {1,2} only: the four open Lemma-2 quadrants,
              e.g. {x > (k+1)s + d - w/2, y > (r+1)s + d - w/2}).

The 24 rectangles are C_{k'} x B_i (k' != k) and B_i x C_l (l != r). For open R,
int(z + Q_theta) ∩ R = ∅ iff z ∉ R ⊕ int Q_theta, because Q_theta = -Q_theta.
Containment z + Q_theta ⊂ [0,V]^2 iff z ∈ [w/2, V - w/2]^2, since both axis
half-widths of Q_theta equal w/2.

**SC1U (claim.json at f505750).** For every cell, all theta_1, theta_2 with
f(theta_1) + f(theta_2) > D, all z_j ∈ R(theta_j), every edge normal n of Q_1 or Q_2
and sigma = ±1:
  c - sigma n·(z_1 - z_2) >= 47/10000, with c = 1/2 + W(theta_1 - theta_2)/2.

## 1. Task 1: what the margin is (Lemma P, own derivation)

Put p = z_1 - z_2, P_j = Q_{theta_j}, M = P_1 ⊕ P_2 (compact, convex, centrally
symmetric), and N = {sigma n : n an edge normal of P_1 or P_2, sigma = ±1}
(8 unit vectors, 4 distinct when theta_1 ≡ theta_2 mod pi/2). For nu ∈ N,
h_M(nu) = h_{P_1}(nu) + h_{P_2}(nu) = 1/2 + W(theta_1 - theta_2)/2 = c, because a
unit square has half-width 1/2 along its own edge normal and half-width W(phi)/2
along a direction at angle phi to it. Let s(p) = min_{nu ∈ N} (c - nu·p).

**Lemma P.** (i) int(z_1 + P_1) ∩ int(z_2 + P_2) = ∅ iff s(p) <= 0.
(ii) If s(p) > 0, the penetration depth
pd(p) = inf{|t| : int(z_1 + t + P_1) ∩ int(z_2 + P_2) = ∅} equals s(p).

*Proof.* int(z_1 + t + P_1) ∩ int(z_2 + P_2) ≠ ∅ iff p + t ∈ int P_2 - int P_1 =
int P_2 + int P_1. For convex bodies, int A + int B = int(A + B): "⊂" is clear. For "⊃",
take x ∈ int(A + B), a_0 ∈ int A and b_0 ∈ int B. For small tau > 0 we have
x + tau (x - a_0 - b_0) = a' + b' ∈ A + B, so
x = [a' + tau a_0]/(1+tau) + [b' + tau b_0]/(1+tau). Each bracket is a convex
combination with positive weight on an interior point, hence interior. So the
condition is p + t ∈ int M.

The facet normals of a Minkowski sum of two convex polygons are facet normals of
the summands. So N contains every facet normal of M, and
M = ∩_{nu ∈ N} {x : nu·x <= c}. The interior of a finite intersection of closed
half-planes is the intersection of the open ones, so
int M = ∩_{nu ∈ N} {nu·x < c}. This gives (i).

(ii) For nu ∈ N, the point p + (c - nu·p) nu lies on {nu·x = c} and so outside
int M. Hence pd <= s(p). Conversely, if |t| < s(p), then
nu·(p + t) < nu·p + s(p) <= c for every nu, so p + t ∈ int M. Hence pd >= s(p). ∎

So "c - sigma n·(z_1 - z_2) >= m for all eight branches" is exactly
"penetration depth (minimum separating translation) >= m". The claim's
"Equivalently ..." sentence is correct. It is a statement about the
**relaxation** (pairs of squares whose centres satisfy the individual conditions),
not about actual packings; in actual packings the regime is empty (SC1).

**Uniformity.** SC1U asserts
inf{ s(z_1 - z_2) : F > D, z_j ∈ R(theta_j) } >= 47/10000,
over the whole continuum of positions and orientations. A leaf certificate
qualifies only if it bounds s from below for **every** theta in the closed leaf and
**every** admissible centre, not only at the leaf centre or at the centre angles.
Section 2 gives such a bound, M(B), independently of sc1-audit.

## 2. Task 2: enclosures used by adv_verify.py (all directions proved)

Leaf B = [a_1, b_1] x [a_2, b_2] in u = tan(theta/2), with -U <= a < b <= U and
U = 41422/100000 < 1. So theta ∈ [theta_a, theta_b] ⊂ (-pi/2, pi/2), and
n(theta_a), n(theta_b), n(theta_c) (with u_c = (a+b)/2) are exact rational points
of the unit circle.

**E0 (w and f).** On (-pi/2, pi/2), w = cos theta + |sin theta|. On [0, pi/2) it
equals sqrt2 sin(theta + pi/4); on (-pi/2, 0] it equals sqrt2 cos(theta + pi/4).
Both pieces are concave (w'' = -w), with maxima at ±pi/4 (u = ±(sqrt2 - 1)).

- wmin = 1 if 0 ∈ [a, b]; otherwise it is the smaller endpoint value, since a
  concave function attains its minimum over an interval at an endpoint.
- wmax = Q2P = 141421357/10^8 > sqrt2 if ±(sqrt2 - 1) ∈ [a, b]. The test is exact:
  (a+1)^2 <= 2 <= (b+1)^2, and its mirror image. Otherwise w is monotone on each
  side of 0 within the interval, so wmax is the larger endpoint value.
- f = F(w) with F(x) = x - gamma(x^2 - 1). F is decreasing for x > 1/(2 gamma), about 0.74,
  so fmin = F(wmax) <= f <= F(wmin) = fmax on the leaf.

**E1 (outer region, valid for every theta ∈ [theta_a, theta_b]).**
(a) [w/2, V - w/2] ⊂ [wmin/2, V - wmin/2], and
[ks + f/2, (k+1)s + d - f/2] ⊂ [ks + fmin/2, (k+1)s + d - fmin/2]. So the true box
is contained in X.
(b) **Kernel lemma.** Let Delta = theta_b - theta_a ∈ (0, pi) and
c_K = (1 + cos Delta)/2, with cos Delta = n(theta_a)·n(theta_b) rational. Then
K = c_K (Q_{theta_a} ∩ Q_{theta_b}) ⊂ Q_theta for every theta ∈ [theta_a, theta_b].
*Proof.* Let e ∈ {0,1,2,3} and n_e(theta) = R_{e pi/2} n(theta). Then
n_e(theta) = alpha n_e(theta_a) + beta n_e(theta_b), where
alpha = sin(theta_b - theta)/sin Delta >= 0 and beta = sin(theta - theta_a)/sin Delta >= 0.
Their sum is alpha + beta = cos(theta - (theta_a + theta_b)/2)/cos(Delta/2) <= 1/cos(Delta/2).
For p = c_K q with q ∈ Q_{theta_a} ∩ Q_{theta_b}:
n_e(theta)·p <= c_K (alpha + beta)/2 <= c_K/(2 cos(Delta/2)) <= 1/2.
The last step uses cos(Delta/2) = sqrt((1 + cos Delta)/2) >= (1 + cos Delta)/2,
since sqrt(x) >= x on [0, 1]. The four e give |n·p| <= 1/2 and |perp(n)·p| <= 1/2,
that is, p ∈ Q_theta. ∎
Hence int K ⊂ int Q_theta, and R ⊕ int K ⊂ R ⊕ int Q_theta. Moreover
R ⊕ int K = int(cl R ⊕ K) (Lemma P's interior identity), and the program removes
exactly the strict interior of the exact hull of cl R ⊕ K. Removing a subset of
the forbidden set gives a superset. If the computed intersection polygon were
too small, the result would still be a superset (safe direction). The program
asserts at run time that every vertex of K satisfies the four inequalities of
both Q_{theta_a} and Q_{theta_b}.
(c) Lemma-2 quadrants with wmin: since w >= wmin,
{x > (k+1)s + d - wmin/2} ⊂ {x > (k+1)s + d - w/2}, and similarly for the other
three. Removing the smaller set gives a superset.
(d) A rectangle is skipped only if the open bounding box of R ⊕ int K misses the
closed X. Then that removed set does not meet X, so skipping it changes nothing.

Hence R(theta) ⊂ R^out := X \ ⋃(removed sets) for every theta in the leaf.

**E2 (exact support over R^out).** R^out is compact. For a linear functional l,
max_{R^out} l is attained at an extreme point of conv(R^out), which lies in R^out.
*Candidate lemma.* Every extreme point p of conv(R^out) is (a) a corner of X or a
vertex of a removed polygon, or (b) an intersection point of two non-parallel
boundary segments (edges of X or of the removed polygons).
*Proof.* Suppose not. Let B be a ball around p that meets only the boundary
segments containing p. If p lies on no boundary segment, B ∩ R^out = B, since p is
interior to X and outside every closed removed polygon. Otherwise every segment
containing p contains it in its relative interior and lies on one line L (two
non-parallel segments would put p in case (b)). X ∩ B is B, a closed half-ball
bounded by L, or B ∩ L (degenerate X). Each removed set meets B in the empty set
or in an open half-ball bounded by L. In every case B ∩ L ⊂ R^out, so p is the
midpoint of a segment in R^out and is not extreme. ∎

The program lists all these candidates. Parallel pairs are skipped because their
overlap endpoints are already vertices. It keeps exactly the candidates with z ∈ X
(closed) and z not strictly inside any removed polygon (open), and takes their
exact convex hull H. Membership is exact, so every kept point belongs to R^out.
Extra candidates are therefore harmless, and max_H l = max_{R^out} l. The program
asserts at run time that every kept point lies in H. If R^out ≠ ∅, some extreme
point survives, so an empty H means R^out = ∅ (a vacuous leaf; none occurs).

**E3 (moving normals without a Lipschitz term).** Let m = R_{e pi/2} n(theta_c).
For theta in the leaf interval, n_e(theta) = cos(phi) m + sin(phi) perp(m) with
phi = theta - theta_c ∈ [phi_-, phi_+], where phi_- <= 0 <= phi_+ and |phi_±| < pi/2.
The program asserts cos phi_± > 0. The rational values are
cos phi_- = n(theta_c)·n(theta_a) and sin phi_- = n(theta_c) x n(theta_a) (cross
product), and likewise for phi_+. Then (cos phi, sin phi) ∈ [min(cos phi_-, cos phi_+), 1] x [sin phi_-, sin phi_+].
For fixed p = z_1 - z_2, the map (C, S) ↦ C m·p + S perp(m)·p is linear, so its
maximum over this box is at one of the four corners l_{C,S} = C m + S perp(m).
Therefore
max over theta, z of n_e(theta)·(z_1 - z_2) <= max_{C,S} [max_{H_1} l_{C,S} - min_{H_2} l_{C,S}].
Decoupling the theta of the normal from the theta of the regions is a relaxation,
so this is still an upper bound. The branch -n_e uses -l_{C,S}.

**E4 (c).** Put Delta_- = theta_1a - theta_2b and Delta_+ = theta_1b - theta_2a,
both in (-pi, pi). Their cosines and sines are exact dot and cross products of
the rational endpoint points. Then Wmin = 1 if [Delta_-, Delta_+] contains 0
(sin Delta_- <= 0 <= sin Delta_+) or reaches ±pi/2 (sin > 0 and cos <= 0 at
Delta_+, or the mirror condition at Delta_-). Otherwise the interval lies in
(0, pi/2) or in (-pi/2, 0). W is concave there, so Wmin = min(W(Delta_-), W(Delta_+)).
Since W >= 1 always, returning 1 is always safe. Hence c >= (1 + Wmin)/2.

**Leaf bound.** M(B) = (1 + Wmin)/2 minus the maximum, over the 8 branches, of the
E3 bounds. By E1-E4, M(B) <= s(z_1 - z_2) for every theta ∈ B and every
z_j ∈ R(theta_j).

**E5 (regime filter).** If fmax_1 + fmax_2 <= D, then F <= D on the whole closed
leaf (E0), so the leaf contains no point of the open regime {F > D}.

## 3. Task 3: coverage (own method)

**Orientation representatives.** R(theta), w, f, the set of edge normals and
W(theta_1 - theta_2) are all invariant under theta ↦ theta + pi/2. Every theta has a
representative in [-pi/4, pi/4] ⊂ [-theta(U), theta(U)], because
(U + 1)^2 >= 2 exactly, i.e. U >= tan(pi/8). The two squares are reduced
independently.

**Covering lemma.** Define cover(B) as follows. It succeeds if some closed leaf
contains B. Otherwise it splits B at a leaf edge coordinate lying strictly inside
B and succeeds if both halves succeed. It fails if no leaf meets int(B). Such a
coordinate exists whenever some leaf meets int(B) without containing B. By
induction, success on [-U, U]^2 proves that [-U, U]^2 is contained in the union of
the closed leaves. Disjointness is not needed.

Boundary convention: leaves are closed; E1-E5 are proved on closed leaves; the
regime {F > D} is open, and every F<=D leaf satisfies F <= D on its closed box.
So {F > D} ∩ [-U, U]^2 lies in the union of the leaves that carry a margin
certificate.

## 4. Upper bound on the sharp constant (exact witness)

witness.py, in cell (0,1), uses theta_1 = 2 atan(-789/2000) and theta_2 = 0, where
F - D ≈ 0.0165 > 0. It takes z_2 = (1/2, 5937/4000) and z_1 exact rational (see
out/witness_k0r1.json). Both centres are re-verified directly from the
definitions: all square vertices lie in [0, V]^2; eq:box holds; and for each of the
24 open rectangles an exact four-axis separating test shows the interiors are
disjoint. The exact penetration depth, by Lemma P, is
s = 0.0105822569... < 0.0115. Hence:

- the sharp constant inf s over the SC1U domain lies in [0.009403595408, 0.010582257];
- the lower bound is the adv_verify minimum floored to 12 digits;
- the upper bound comes from this explicit relaxation pair;
- the retracted sampled 0.0115 figure (STATUS Correction 5) is **false** as a
  uniform bound, not merely unproved.

This pair lies in the relaxation, not in a packing. It excludes nothing and
contradicts nothing.
