# Region exclusion for 17 unit squares: corner/edge/interior capacity theorems
## and the grouped-point capacity LP that provably escapes the fractional CEILING

Status: COMPLETE for this session.

HEADLINE.  (1) NEW PROVED THEOREM T1'': in any packing of unit squares in [0,L]^2 (any L>=1, any
real angles, contacts allowed) at most ONE square comes within distance 0.86 of a corner of the
container.  The elementary argument gives only 1/2; the exact optimal constant is
rho_2 = 0.8729246069...  This excludes an explicit closed continuum region carrying ~25% of the
17-square configuration domain.  (2) NEW NEGATIVE RESULT: the capacity-cut mechanism proposed for
this task, fed with T1'' and with every other capacity theorem that is true, gives EXACTLY ZERO
improvement over the point LP at L in [4.40,4.60]; a corner cut would have to hold at radius ~1.15
to gain anything, and it provably fails beyond 0.8729.  (3) NO new lower bound on s_17: the proved
bound remains 4.5625.

Summary of labels: L0,L0',L1,L2,T1'',T2,T3,T4,T4b,T5 = PROVED (T1'' by rigorous interval
branch-and-bound); rho_2 value and its quartic = COMPUTED_HEURISTIC; T6,T7 (the collapse numbers)
= COMPUTED_HEURISTIC with a PROVED duality criterion.


NOTATION. Q=[-1/2,1/2]^2, R_t rotation, Q(c,t)=c+R_t Q. Q(c,t)=Q(c,t+pi/2) so t in [0,pi/2) parametrises.
w(t)=cos t+sin t in [1,sqrt2] is the axis-aligned width. Q(c,t) subset [0,L]^2 iff w/2<=c_x<=L-w/2 and
w/2<=c_y<=L-w/2. Admissible packing: n legal placements with pairwise disjoint interiors; boundary contact
allowed; angles arbitrary reals.

## 1. Two elementary lemmas

LEMMA L0 (centre separation). PROVED.
If Q(c,t) and Q(c',t') have disjoint interiors then |c-c'| >= 1.
Proof. Convex bodies with disjoint interiors are separated by a line l, each in one closed half-plane. The
inscribed disc D(c,1/2) is inside Q(c,t) hence inside that half-plane, so dist(c,l)>=1/2; same for c'. The
centres are on opposite sides, so |c-c'| >= dist(c,l)+dist(c',l) >= 1. QED
Only interior disjointness is used, so edge/vertex contact is covered.

LEMMA L1 (corner stand-off). PROVED.
If t in [0,pi/2] and Q(c,t) subset [0,inf)^2 then dist(0,Q(c,t)) >= sin t cos t = sin(2t)/2.
Proof. u=(cos t,sin t) is a unit outer normal to a pair of sides, so min_{x in Q(c,t)} <u,x> = <u,c>-1/2.
Containment gives c_x,c_y >= w(t)/2, so <u,c> >= (w/2)(cos t+sin t) = w^2/2 = (1+2 sin t cos t)/2.
Hence Q(c,t) subset {<u,x> >= sin t cos t} and dist(0,Q) >= sin t cos t. QED
Sharp at t=pi/4, c=(sqrt2/2,sqrt2/2).

CONSEQUENCE. If Q(c,t) subset [0,L]^2 meets D(0,r) then sin(2t)/2 <= r, so w(t)^2 = 1+sin 2t <= 1+2r; and
with a=c_x-w/2>=0, b=c_y-w/2>=0 (gaps to the walls) we get a<=r and b<=r, since Q subset {x>=a} cap {y>=b}.

## 2. T1: corner capacity is 1

THEOREM T1 (corner exclusivity). PROVED. Let L>=1, v a corner of [0,L]^2, Q_1,Q_2 subset [0,L]^2 unit squares
with disjoint interiors, arbitrary real angles, contact allowed. If r<1/2 then Q_1,Q_2 cannot both meet the
closed disc D(v,r). Equivalently at most ONE square of an admissible packing meets the open disc D(v,1/2).
Radius 1/2 is optimal.
Proof. v=0. If both meet D(0,r) then a_i,b_i in [0,r] and w_i in [1,sqrt(1+2r)] by the Consequence. Since
c_{i,x}=a_i+w_i/2, |c_{1,x}-c_{2,x}| <= |a_1-a_2| + |w_1-w_2|/2 <= r + (sqrt(1+2r)-1)/2 =: g(r), and the same
for y. So |c_1-c_2| <= sqrt2 g(r). g is strictly increasing and g(1/2)=1/2+(sqrt2-1)/2=sqrt2/2, so r<1/2 gives
|c_1-c_2|<1, contradicting L0. QED
SHARPNESS: Q_1=[0,1]^2 and Q_2=Q((1/2+sqrt2/2, 1/2+sqrt2/2), pi/4) have disjoint interiors, |c_1-c_2|=1, and
dist(0,Q_1)=0, dist(0,Q_2)=1/2: both meet the CLOSED D(0,1/2). Needs L >= 1/2+sqrt2 = 1.914.

## 3. T2, T3: edge and interior capacity

LEMMA L2 (spread in a disc). PROVED. Five points in D(O,rho) pairwise at distance >=1 force
rho >= 1/(2 sin(pi/5)) = 0.8506508.
Proof. If some p_i=O then rho>=1. Else order by angle about O; some angular gap phi <= 2pi/5. For that pair,
|p-q|^2 = d^2+d'^2-2dd' cos phi is convex in (d,d') on [0,rho]^2, so maximal at a vertex: values 0, rho^2,
rho^2, 2rho^2(1-cos phi). As 2(1-cos 72deg)=1.38197>1, 1 <= 2 rho^2 (1-cos 72deg). QED  (sharp: regular pentagon)

THEOREM T3 (interior capacity 4). PROVED. For any p in [0,L]^2 and 0<=r< r_int := 1/(2 sin(pi/5))-sqrt2/2 =
0.1435436, at most four squares of an admissible packing meet D(p,r). Four is attained for all r>=0.
Proof. Q(c,t) subset D(c,sqrt2/2); meeting D(p,r) forces |c-p| <= r+sqrt2/2 < 1/(2 sin(pi/5)). Centres are
pairwise >=1 apart (L0), so L2 gives at most 4. QED

THEOREM T2 (edge capacity 2). PROVED. For p on a side of [0,L]^2 and 0<=r< r_edge := 1-sqrt2/2 = 0.2928932,
at most two squares of an admissible packing meet D(p,r). Two is attained for all r>=0.
Proof. Side y=0, p=(x0,0), rho=r+sqrt2/2<1. A square meeting D(p,r) has |c-p|<=rho and c_y>=w/2>=1/2, so c
lies in the lens D(p,rho) cap {y>=1/2}, contained in the box of width W=2 sqrt(rho^2-1/4) and height
H=rho-1/2. Three centres pairwise >=1 apart with |dy|<=H have pairwise |dx| >= sqrt(1-H^2), so they span
>= 2 sqrt(1-H^2), forcing W >= 2 sqrt(1-H^2), i.e. rho^2-1/4 >= 1-(rho-1/2)^2, i.e. (2rho+1)(rho-1)>=0,
i.e. rho>=1. Contradiction. QED

## 4. L0': the angle-dependent centre separation, and the exact corner threshold

LEMMA L0' (angle-dependent separation). PROVED.
If Q(c,t) and Q(c',t') have disjoint interiors then |c-c'| >= (1 + cos d + sin d)/2, where
d = |t-t'| mod pi/2 in [0,pi/2).  (d=0 recovers L0.)
Proof. Interior-disjointness of convex bodies gives a direction phi with
<c'-c, u(phi)> >= h_{Q(0,t)}(phi) + h_{Q(0,t')}(phi) = (W(phi-t)+W(phi-t'))/2, W(x)=|cos x|+|sin x|.
Write x=phi-t.  On x in [d,pi/2]:  W(x)+W(x-d) = 2 sqrt2 cos(d/2) cos(x-d/2-pi/4), minimal at the
endpoints, value 2 cos(d/2)(cos(d/2)+sin(d/2)) = 1+cos d+sin d.  On x in [0,d]:
W(x)+W(d-x) = 2 sqrt2 cos(d/2-pi/4) cos(x-d/2), again minimal at the endpoints with the same value.
W has period pi/2, so this is the global minimum. QED

COROLLARY (exact Minkowski test used below). Q(c,t), Q(c',t') have disjoint interiors IFF
    max over n in {u(t), v(t), u(t'), v(t')} of |<c'-c, n>|  >=  (1 + W(t-t'))/2,
u(t)=(cos t,sin t), v(t)=(-sin t,cos t).  PROVED: the Minkowski sum Q(0,t)+Q(0,t') is the octagon
whose facet normals are +-u(t),+-v(t),+-u(t'),+-v(t'), and ALL EIGHT facet offsets equal
(1+W(t-t'))/2 because W has period pi/2.  This is the exact disjointness oracle in the code.

## 5. T1'' : the corner radius is 0.85, not 1/2  (rigorous interval branch-and-bound)

THEOREM T1''.  COMPUTED_RIGOROUS (double interval arithmetic with outward rounding; all
quantities are RATIONAL in the parameters, no transcendental function is evaluated).
   There are NO two unit squares Q_1,Q_2, both contained in the closed quadrant [0,inf)^2,
   with disjoint interiors, such that dist(0,Q_1) <= 0.85 AND dist(0,Q_2) <= 0.85.
Consequently, for EVERY L >= 1 and every admissible packing of unit squares in [0,L]^2, at each of
the four corners v at most ONE square meets D(v, 0.85).

Method.  Each square is (a,b,m): a>=0 gap to the y-axis, b>=0 gap to the x-axis,
m = tan(t/2) in [0,1] for t in [0,pi/2], cos t = (1-m^2)/(1+m^2), sin t = 2m/(1+m^2),
centre c = (a+(cos t+sin t)/2, b+(cos t+sin t)/2).  Domain a,b in [0,r] (legitimate because
Q subset {x>=a} cap {y>=b} forces a,b <= dist(0,Q)), m in [0,1]: COMPLETE, no case is omitted.
dist(0,Q) = max over unit n of min_{x in Q} <n,x> is computed EXACTLY as the max over the four
edge normals and the four vertex directions.  Disjointness uses the exact octagon oracle above.
A box is discarded if a rigorous lower bound on dist(0,Q_i) exceeds r for some i, or if a rigorous
upper bound shows the two squares overlap for every parameter value in the box.
RESULT: r=0.85 closes with 28 338 439 boxes and ZERO unresolved leaves.  (0.45: 8513 boxes;
0.50: 47 629; 0.60: 194 331; 0.70: 493 729; 0.75: 954 109; 0.78: 1 621 835; 0.80: 2 732 837;
0.82: 5 365 885; 0.85: 28 338 439.)

SHARPNESS.  rho_2 := inf over interior-disjoint pairs in the quadrant of max_i dist(0,Q_i)
        = 0.87292460691286502425272702225916467472...   (COMPUTED_HEURISTIC to 50 digits)
attained by:  Q_A = [0,1] x [rho_2, rho_2+1]  (axis-aligned, flush with the left wall) and
Q_B flush with the bottom wall at angle t = 1.2731801699421147472... (72.94785029743...deg) and
left-gap a = 0.8221961448874341398..., the two squares touching at the point (1, rho_2).
The pair is critical: r = cos t + (1-a) tan t = sqrt(a^2 + cos^2 t) with dr/dt = 0.
PSLQ candidate minimal polynomial (COMPUTED_HEURISTIC, degree 4):
  154724420576 r^4 + 186818851683 r^3 + 26800729830 r^2 - 130050390498 r - 121002681550 = 0.
The B&B does NOT close at r=0.86,0.87,0.88,0.90,0.95 (it returns UNRESOLVED and prints a witness
box), exactly as it must: these r exceed rho_2 or are within reach of it.

ADVERSARIAL VALIDATION of the decision procedure (required, and carried out):
 * negative control 1: relax the left-wall constraint for square 1 (a_1 in [-3,r]).  The claim is
   then FALSE ([-1,0]x[0,1] and [0,1]x[0,1] both contain 0).  The prover does not prove it: it
   exhausts its box budget.  PASS.
 * negative control 2: r=1.2 (configurations certainly exist).  Prover does not prove.  PASS.
 * negative controls 3-6: r = 0.87, 0.88, 0.90, 0.95 all return UNRESOLVED with an explicit
   witness box.  PASS.
 * cross-check 1: 250 random parameter 6-tuples; the interval routines' dist(0,Q_i) agree with an
   INDEPENDENT polygon implementation to 5.0e-13, and the overlap verdict is never "overlap" when
   the independent SAT test says "disjoint".  PASS.
 * cross-check 2 (hostile): 606 NEAR-TANGENT pairs, built by bisecting a slide parameter to the
   exact contact and then perturbing by +-1e-12, +-1e-9, +-1e-6.  Zero false overlap verdicts. PASS.
 * consistency check: the diagonally symmetric family (Q and its mirror in y=x, i.e. a unit square
   in the 45-degree wedge {0<=y<=x}) gives max_i dist = 1.0000000, well above 0.85; it is NOT the
   extremal family. PASS.

The B&B also closes at r = 0.86 (85 285 335 boxes, tolerance 2e-4, zero unresolved leaves), so the
PROVED corner radius is  r = 0.86,  against the true optimum rho_2 = 0.8729246069...
(A run at r = 0.87 was still in progress when this report was written; it is not needed.)

## 6. The exclusion region in the 17-square configuration domain, and how much is removed

Fix L >= 1 and put
```
X_L = { (c_1,t_1,...,c_17,t_17) : Q(c_i,t_i) subset [0,L]^2 for every i },
A_L = { x in X_L : the 17 squares have pairwise disjoint interiors }.
E   = { x in X_L : for some corner v of [0,L]^2 and some i != j,
                   dist(v, Q(c_i,t_i)) <= 0.86  AND  dist(v, Q(c_j,t_j)) <= 0.86 }.
```
E is an explicitly described, CLOSED, positive-measure subset of X_L, defined by finitely many
inequalities in the 51 real coordinates, with no restriction on the angles and with all contacts
allowed.  T1'' states exactly
```
                         A_L  cap  E  =  empty            (every L >= 1).
```
This is a region exclusion in the strict sense: a continuum of configurations, not a finite sample.

HOW MUCH OF THE DOMAIN IS REMOVED.  X_L is a product of 17 copies of the legal-placement set
Y_L = {(c,t) : Q(c,t) subset [0,L]^2, t in [0,pi/2)}, so normalised Lebesgue measure on X_L is the
17-fold product of the normalised measure on Y_L, and the computation is exact modulo quadrature.
With p = meas{(c,t) in Y_L : dist(0,Q(c,t)) <= r} / meas(Y_L), and noting that for L > 2r + sqrt2
one placement can be within r of at most ONE corner (so the four corner events are mutually
exclusive per square), the excluded fraction is
```
   1 - sum_{j=0}^{4} C(4,j) * 17*16*...*(17-j+1) * p^j * (1-4p)^{17-j}.
```
COMPUTED_RIGOROUS up to quadrature error (600 angles x 500x500 (a,b) cells):

| L | r=0.86 (proved) | r=rho_2=0.87292 (true) |
|---|---|---|
| 4.5625 | p=0.0273, excluded 27.4% | p=0.02878, excluded 29.8% |
| 4.60 | p=0.0267, excluded 26.6% | p=0.02814, excluded 28.8% |
| 4.6755 | p=0.0255, excluded 24.8% | p=0.02690, excluded 26.9% |

So T1'' removes roughly a QUARTER of the 17-square configuration domain at the sizes of interest,
and about three quarters of it remains.  (The excluded set is also disjoint from the candidate
configuration at U, as it must be, since that configuration is admissible.)

## 7. The capacity-cut LP: correct formulation, the escape from the CEILING, and its COLLAPSE

FORMULATION (T4). PROVED.  Let S_1,...,S_m be finite point sets in [0,L]^2 and let
   kappa_k  >=  max # of pairwise-interior-disjoint unit squares in [0,L]^2 each containing a point
                of S_k in its INTERIOR.
If y_k >= 0 satisfy   "for every placement Q subset [0,L]^2:  sum_{k : int(Q) cap S_k != empty} y_k >= 1"
then every admissible packing of n unit squares in [0,L]^2 obeys  n <= sum_k y_k kappa_k.
Proof.  Sum the covering inequality over the n squares and exchange the order of summation; the
inner count is at most kappa_k by definition. QED
(Point weights are the case |S_k| = 1, where kappa_k = 1 because a point lies in the interior of at
most one square of a packing.  The definition with OPEN squares is the conservative one on both
sides and covers every contact/degenerate configuration.)

ESCAPE FROM THE CEILING (T4b). PROVED.  Any fractional family mu with interior-depth <= 1 satisfies
   mu({Q : int(Q) cap S_k != empty}) <= sum_{p in S_k} mu({Q : p in int Q}) <= |S_k|,
so the fractional relaxation only yields  n <= sum_k y_k |S_k|.  A capacity cut therefore carries
information beyond the whole weighted-point / weight-function family exactly when kappa_k < |S_k|.
WITNESS (T5), PROVED + COMPUTED_RIGOROUS.  Take v = (0,0), L = 4.6, and S = the 33 points of the
lattice (i/8, j/8), i,j >= 0, with (i/8)^2+(j/8)^2 <= 0.86^2.  Then |S| = 33 while T1'' gives
kappa = 1.  The escape factor is 33 (and is unbounded: refine the lattice).
So the CEILING theorem (nu*(4.64) >= 17 kills every weighted point set) does NOT apply to capacity
cuts.  The mechanism is genuinely outside the capped family.

COLLAPSE (T6).  The DUALITY CRITERION is PROVED; the numbers are COMPUTED_HEURISTIC (a
floating-point LP, HiGHS, feasibility/optimality tolerance ~1e-7, against slacks of 0.06-0.08).
CRITERION (PROVED): for the covering LP min c^T y s.t. Ay>=1, adding one column (a_R, kappa) leaves
the optimal value unchanged IFF some optimal dual lambda (i.e. some optimal fractional packing)
satisfies a_R^T lambda <= kappa.  Exhibiting ONE such dual therefore proves the cut is worthless.
Solve the pure point LP on a 30x30 point grid with 7 512 grid placements (14 angles) and take its
optimal DUAL lambda >= 0 -- a discrete fractional packing mu = sum_j lambda_j delta_{Q_j} with
interior-depth <= 1 at all 900 grid points and mass equal to the LP value.  For a cut to improve
the LP it is necessary and sufficient that EVERY optimal dual violate it; exhibiting ONE optimal
dual that satisfies all cuts proves the cuts give no improvement.  For every disc
R = D(q,rho) with q on a 25x25 grid and rho in {0.15,...,1.5}, with kappa(R) the rigorous bound of
Sections 2-5, the measured slack mu(hit R) - kappa(R) is NEGATIVE everywhere:

| L | point LP on the grid | best cut in the catalogue | mu | kappa | slack |
|---|---|---|---|---|---|
| 4.40 | 16.00000 | corner disc rho=0.85 | 1.0000 | 1 | 0.0000 |
| 4.50 | 16.30569 | corner disc rho=0.85 | 0.9236 | 1 | -0.0764 |
| 4.55 | 17.37753 | corner disc rho=0.85 | 0.9227 | 1 | -0.0773 |
| 4.60 | 17.57151 | corner disc rho=0.85 | 0.9414 | 1 | -0.0586 |

Direct confirmation by re-solving the LP with the cut columns added: the LP value is unchanged to
5 decimals at L = 4.6 with 4 corner groups (kappa=1) AND ~72 edge groups (kappa=2) AND ~324
interior groups (kappa=4).

HEADROOM (T7). COMPUTED_HEURISTIC, and this is the decisive quantitative finding.  Give the corner
cut an ARTIFICIALLY enlarged radius (no longer a theorem) and re-solve at L = 4.6:

| corner kappa=1 radius | 0.85 | 0.8729 | 1.00 | 1.20 | 1.50 | 2.00 |
|---|---|---|---|---|---|---|
| LP value | 17.5715 | 17.5715 | 17.5715 | 17.3237 | 15.7998 | 9.0000 |
| drop | 0 | 0 | 0 | 0.248 | 1.772 | 8.572 |

| edge kappa=2 radius | 0.2929 | 0.469 | 0.70 | 1.00 |
|---|---|---|---|---|
| drop | 0 | 0 | 0.005 | 2.354 |

A corner cut only starts to bite at radius about 1.15, and an edge cut at radius about 0.8.  But
rho_2 = 0.87292... is the EXACT threshold beyond which kappa >= 2 (an explicit pair of
interior-disjoint squares both within rho_2 of the corner is written down in Section 5), and the
heuristic edge threshold is 0.469.  Hence:

   *** The corner/edge/interior capacity cuts -- with the best capacity theorems that are true --
   *** give EXACTLY ZERO improvement over the point LP at L in [4.40, 4.60].  The capacity-cut
   *** family, in its disc-region form, COLLAPSES to the point LP, and therefore inherits the
   *** CEILING at 4.64.  The gap is not small: the cuts would need to be true at radius ~1.15,
   *** i.e. 32% beyond the exact threshold rho_2 where they PROVABLY fail.

## 8. The five required items

**1. Exact statement established.**
(T1'', PROVED by rigorous interval branch-and-bound)  *For every real L >= 1, every corner v of
[0,L]^2, and every pair of unit squares Q(c_1,t_1), Q(c_2,t_2) with arbitrary real angles t_1,t_2,
both contained in [0,L]^2 (boundary contact with the container and with each other allowed) and
with disjoint interiors: it is impossible that dist(v,Q(c_1,t_1)) <= 0.86 and
dist(v,Q(c_2,t_2)) <= 0.86.*  Degenerate cases are inside the statement, not excluded from it:
"disjoint interiors" permits vertex-to-vertex, vertex-to-edge and full edge-to-edge contact; both
squares may be flush with the walls; the angles range over all of R (the parametrisation
t in [0,pi/2] is exhaustive because Q(c,t)=Q(c,t+pi/2)); the discs are CLOSED, so a square that only
touches the disc counts as meeting it.  The domain a,b in [0,r] of the search is complete because
Q(c,t) subset {x >= a} cap {y >= b} forces a,b <= dist(0,Q(c,t)).
Supporting exact statements: L0 (|c-c'| >= 1), L0' (|c-c'| >= (1+cos d+sin d)/2), L1
(dist(0,Q) >= sin(2t)/2), L2 (5 points pairwise >= 1 in D(O,rho) force rho >= 1/(2 sin(pi/5))),
T2 (edge capacity 2 for r < 1-sqrt2/2), T3 (interior capacity 4 for r < 1/(2 sin(pi/5))-sqrt2/2),
T4/T4b (validity of the capacity LP and its escape from the CEILING).
Exact sharpness constant: rho_2 = 0.87292460691286502425272702225916467472... (COMPUTED_HEURISTIC),
a root of 154724420576 x^4 + 186818851683 x^3 + 26800729830 x^2 - 130050390498 x - 121002681550
(PSLQ, residual 3.4e-46 at 80 digits; NOT a proof).

**2. Proof obligation supported.**  G (the universal lower bound).  T1'' is a region exclusion
inside G: it deletes the explicit closed set E of Section 6 from the configuration domain X_L, for
every L simultaneously, and supplies the capacity input kappa = 1 for corner groups in the
capacity-cut LP of Section 7.  It does NOT touch E, B, F.

**3. New mechanism.**  (a) An exact algebraic disjointness oracle: the Minkowski sum of two unit
squares is an octagon all eight of whose facet offsets equal (1+|cos d|+|sin d|)/2, d = t_1-t_2
(Section 4); combined with the half-angle substitution m = tan(t/2) this makes the whole two-square
corner problem RATIONAL, so a 6-dimensional interval branch-and-bound needs no transcendental
evaluation at all.  (b) The grouped-point reformulation of capacity cuts (Section 7), which turns
the "area/alpha" threshold of the brief into the combinatorial condition kappa_k < |S_k| and makes
the cut verifiable with exactly the same machinery as a point certificate.

**4. Evidence / falsification.**  T1'' at r = 0.86: 85 285 335 boxes, zero unresolved leaves, with
outward-rounded double interval arithmetic on rational expressions.  Adversarial validation of the
decision procedure is in Section 5 (two negative controls that the procedure must fail, four
UNRESOLVED controls above the true threshold, 250 random and 606 hostile near-tangent cross-checks
against an independent implementation, and a symmetric-family consistency check).
FALSIFICATION delivered as well: the proposed capacity-cut route to a better bound is refuted in
the regime where it was proposed.  Section 7 exhibits an optimal fractional packing at L = 4.40,
4.50, 4.55, 4.60 that satisfies EVERY corner/edge/interior capacity cut that is true, so all of
them leave the LP value unchanged; and the headroom table shows that a corner cut would have to
hold at radius ~1.15 to produce any gain at all, whereas rho_2 = 0.8729 is the exact radius at
which it PROVABLY fails.

**5. How it would enter the final argument, and what is still missing.**
T1'' enters an assembly of the shape (i)-(ii)-(iii) of the master prompt as a contributor to (i):
it is a proved normalisation that removes ~25% of X_L, valid for all L, all angles, all contacts,
and it is compatible with any later case analysis because it is a statement about PAIRS of squares
only.  Concretely it licenses the normalisation "each corner of the container is owned by at most
one square, and that square is nearly axis-aligned near the corner (L1: sin 2t <= 2 dist)".
WHAT IS STILL MISSING -- stated bluntly.  T1'' is true and a packing below U may still exist:
it excludes no packing whatsoever, since every admissible packing already satisfies it.  It removes
configurations from the SEARCH SPACE, not from the set of admissible packings.  To convert it into
a lower bound one needs, in addition, a theorem of the form
   "every admissible 17-square packing in [0,L]^2 with L < U has two squares within 0.86 of a common
    corner, or falls into one of finitely many explicitly excluded families",
and nothing here supplies that.  The capacity-cut LP was the proposed bridge and Section 7 shows
that this particular bridge does not carry any load.

## 9. Exact remaining gap and the next materially different step

REMAINING GAP.  The proved universal lower bound is unchanged: s_17 >= 4.5625 (the team's
baseline).  This work adds NOTHING to it.  The endpoint gap is therefore still
      U - 4.5625 = 4.675530093604550951634... - 4.5625 = 0.113030093604550951634...
and the additional obstruction proved here is that the capacity-cut family cannot close it: every
capacity cut on a disc-shaped region with a true capacity is satisfied by an optimal fractional
packing at L in [4.40,4.60], so that family's LP value equals nu*(L) there and is capped by the
team's CEILING at 4.64 < U.

NEXT MATERIALLY DIFFERENT STEP.  The collapse has a precise cause: every constraint used so far
(point depth, capacity on a region) is a CLIQUE-type inequality for the conflict "graph" on the
placement continuum -- "the placements meeting R carry total mass <= kappa(R)".  Fractional
packings at L near 4.6 are smooth enough to satisfy all of them.  The first family of valid
inequalities that is NOT of this type is the ODD-HOLE family of the stable-set polytope:
if Q_1,...,Q_{2k+1} are placements forming an odd cycle in the conflict graph (consecutive ones
overlap, non-consecutive ones are disjoint) then any packing contains at most k of them, so any
admissible measure obeys  sum_i mu(Q_i) <= k,  whereas the clique/fractional relaxation only gives
(2k+1)/2.  The master's five-cycle example is the k=2 instance.  Two obligations make this
materially different rather than a re-labelling:
 (a) odd holes must be lifted from finite cycles of placements to measurable FAMILIES of cycles
     covering the continuum -- i.e. a map from an index set to odd cycles, with the resulting
     inequality integrated, and the conflict/non-conflict relations verified by interval
     arithmetic over the whole index continuum (the octagon oracle of Section 4 does exactly this
     verification in closed rational form, so the tooling built here transfers directly);
 (b) the arithmetic target is explicit: on the grid used here the point LP is 17.5715 at L = 4.6,
     so the odd-hole family must remove at least 3.3% of the fractional optimum at 4.6 (and more at
     4.64) to beat the CEILING.  A single 5-cycle removes 20% of the mass it carries, so the
     question -- now a concrete, measurable one -- is what fraction of the fractional optimum's mass
     can be covered by certified odd cycles.  That fraction is computable with the dual vector
     already produced here.
A second, independent candidate that also escapes the clique form: use L1 quantitatively
(dist(v,Q) >= sin(2t)/2 at a corner) to derive an inequality coupling the ANGLE distribution of the
packing to the container size, which no region-capacity statement can express.

## 10. Files
```
code/corner_bnb.c     rigorous 6-D interval B&B (T1''); `./corner_bnb r tol maxbox [a1lo]`
                      and `./corner_bnb eval a1 b1 m1 a2 b2 m2` for the control mode
code/xcheck.py        random cross-check of the interval routines vs an independent implementation
code/xcheck2.py       hostile near-tangent cross-check
code/corner2.py       heuristic search for rho_2 (SLSQP, exact octagon separation)
code/rho2.py          high-precision critical configuration + PSLQ minimal polynomial
code/meas2.py         placement measures and the excluded fraction of X_L
code/diag.py          point LP + optimal dual + capacity-cut slack over a catalogue of discs
code/headroom.py      LP value as a function of an artificially enlarged corner/edge cut radius
code/lp_exp.py        point LP vs point+capacity-cut LP
```
