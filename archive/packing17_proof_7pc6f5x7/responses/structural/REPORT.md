# Structural constraints on every admissible packing of 17 unit squares
Independent structural explorer. Status: RESULTS ESTABLISHED (see labels).

## 0. Setting, conventions, standing hypotheses

Q = [-1/2,1/2]^2.  A packing is Q_i = a_i + R_{theta_i} Q, i = 1..17, with
Q_i subset [0,L]^2 and int Q_i cap int Q_j = empty for i != j.  Angles theta_i
are arbitrary reals; contacts (weak separation) are allowed; degenerate
configurations (coincident coordinates, squares touching walls or each other
along edges or at vertices) are allowed and are handled explicitly below.

t_i := dist(theta_i, (pi/2) Z) in [0, pi/4]   (the TILT of Q_i).
w(t) := cos t + sin t = sqrt2 * sin(t + pi/4);  w is increasing on [0,pi/4],
w(0) = 1, w(pi/4) = sqrt2.

Q_i is axis-parallel iff t_i = 0.  The axis-aligned bounding box of Q_i is a
square of side w(t_i) (the width of a unit square of tilt t in EVERY axis
direction is w(t)).  Consequently  Q_i subset [0,L]^2  iff
a_i in [w(t_i)/2, L - w(t_i)/2]^2  (*)  -- in particular a_i in [1/2,L-1/2]^2.

Throughout, "x-interval of S" means the orthogonal projection of S on the
x-axis, and similarly for y.

## 1. Lemma 0 (vertical chord of a tilted unit square).  PROVED

Let t in [0,pi/4], C = cos t, S = sin t, w = C+S.  For a unit square of tilt t
with centre at the origin, the intersection with the vertical line at signed
horizontal distance s from the centre is a segment of length

    h_t(s) = sec t                       for |s| <= (C-S)/2,
           = (w/2 - |s|)/(S C)           for (C-S)/2 <= |s| <= w/2,
           = 0                           for |s| >= w/2.

PROOF.  The four vertices are R_t(+-1/2,+-1/2); their x-coordinates are
+-(C-S)/2 and +-(C+S)/2.  On the middle band the vertical line meets the two
edges of direction (S,-C)-normal; subtracting the two edge equations gives
C + S^2/C = 1/C.  On the outer bands the chord is the linear interpolation
between 1/C at |s| = (C-S)/2 and 0 at |s| = w/2, whose slope is
(1/C)/((w-(C-S))/2) = 1/(SC).  Areas: d*(1/C) + 2*(1/2)(1/C)S = 1, as required.
The same formula holds for horizontal chords, by the symmetry of the square. []

Two consequences used repeatedly.

(0a)  h_t is concave on [-w/2,w/2]; hence for every g the superlevel set
      {s : h_t(s) > g} is an OPEN INTERVAL.

(0b)  For 0 <= g < 1 <= sec t,
         | { s : h_t(s) > g } | = w(t) - g sin 2t.
      PROOF.  h_t(s) > g on the plateau since sec t >= 1 > g; on the ramp
      h_t(s) > g iff |s| < w/2 - gSC, and w/2 - gSC >= (C-S)/2 iff gC <= 1,
      true.  Hence the set is (-(w/2-gSC), w/2-gSC), of length w - 2gSC. []

(0c)  If 1/2 <= g < 1 then  min_{t in [0,pi/4]} ( w(t) - g sin 2t ) = sqrt2 - g,
      attained only at t = pi/4.
      PROOF.  f(t) = cos t + sin t - g sin 2t has
      f'(t) = (cos t - sin t) - 2g(cos^2 t - sin^2 t)
            = (cos t - sin t)( 1 - 2 g w(t) ).
      On [0,pi/4] the first factor is >= 0 and the second is <= 1-2g <= 0
      (as w >= 1), so f is non-increasing; f(pi/4) = sqrt2 - g. []

## 2. Lemma 1 (slice inequality).  PROVED

For every horizontal line y = h,  sum_i |Q_i cap {y=h}| <= L, and the same in
every direction.  In particular at most floor(L) squares can have chord >= 1 on
one line.

PROOF.  The sets int Q_i cap {y=h} are pairwise disjoint open subintervals of
the segment [0,L]x{h}, so the sum of their lengths is <= L.  For a fixed i,
|Q_i cap {y=h}| = |int Q_i cap {y=h}| unless the line contains an edge of Q_i,
which happens for at most 2 values of h per square, i.e. for at most 34 values
of h in total.  Hence the inequality holds off a finite set; both sides are
continuous in h (Lemma 0), so it holds for every h.  []

REMARK (why the finite-exception step is not cosmetic).  If two axis-parallel
squares share a horizontal edge line, their CLOSED chords on that line are
non-degenerate and may be adjacent but never overlapping; the statement is
still true there, but the clean "disjoint open intervals" proof needs the
continuity argument, and a decision procedure that only sampled interior
heights would be unsound at those heights.

## 3. Theorem W (wall contacts).  PROVED

Assume L < 5.  Then at most 4 of the 17 squares meet the line y = 0, and the
same for each of the four sides of [0,L]^2.  Consequently, counting a square
that meets two sides twice,

   #{ squares meeting the boundary } + #{ squares meeting two sides } <= 16,

so at least one square is disjoint from the boundary of the container, and if
c squares touch two sides (corner squares) then at least 1+c squares are
disjoint from the boundary.

PROOF.  Let Q_i meet y = 0.  By (*) its lowest point is then at height exactly
0 and its centre is at height w_i/2.  Its horizontal chord at height y = 1/2
is h_{t_i}(s) with |s| = (w_i-1)/2 (Lemma 0, horizontal version).  If
(w-1)/2 <= (C-S)/2, i.e. 2S <= 1, the chord equals sec t_i >= 1.  Otherwise the
chord equals (w/2 - (w-1)/2)/(SC) = 1/sin(2 t_i) >= 1.  So EVERY square meeting
y = 0 has horizontal chord >= 1 on the line y = 1/2.  By Lemma 1 these chords
are disjoint and their total length is <= L, so their number is <= floor(L) = 4.
The counting statement follows since 17 - 16 >= 1.  []

## 4. Theorem T1 (near-axis-parallel squares are few).  PROVED

Let delta in [0,pi/4] and sigma := 1/w(delta) in [1/sqrt2, 1].  Then in every
admissible packing of unit squares in [0,L]^2 with L > 1,

   #{ i : t_i <= delta }  <=  floor( (L-1) w(delta) + 1 )^2 .

In particular (L = 4.6755 say, delta = 0):  at most 16 squares are axis-parallel;
and for 17 squares one gets

   max_i t_i > delta_1(L),   where   w(delta_1) = 4/(L-1)   (valid for 1+2sqrt2 < L <= 5).

At L = U = 4.675530093604550951...:  delta_1 = 0.0927051772426016666... rad
= 5.3116153950133... degrees.

PROOF.  (i) A unit square of tilt t contains the concentric axis-parallel
square of side 1/w(t): the support function of an axis-parallel square of side
s in the direction of an edge normal of Q_i is (s/2)(|cos t| + |sin t|) = s w(t)/2,
which must be <= 1/2.  Since w is increasing, every Q_i with t_i <= delta
contains the concentric axis-parallel square S_i of side sigma = 1/w(delta).

(ii) The S_i are pairwise interior-disjoint; by (*) their centres lie in
[1/2, L-1/2]^2, so each S_i is contained in the box of side (L-1)+sigma centred
at (L/2,L/2), and its x-interval has length sigma.

(iii) Fix a in R.  For all but finitely many a, no S_i has an endpoint of its
x-interval in a + sigma Z; for such a, the OPEN x-interval of each S_i (length
sigma) contains exactly one point of a + sigma Z.  Two S_i sharing such a point
have overlapping open x-intervals, hence (axis-parallel squares with
overlapping x-interiors) disjoint y-interiors; so the number sharing one point
is at most the number of disjoint sigma-intervals inside an interval of length
(L-1)+sigma, i.e. floor( (L-1)/sigma + 1 ).  Choosing a so that the number of
points of a+sigma Z inside an open interval of length (L-1)+sigma is minimal,
that number is ceil( (L-1)/sigma ).  Multiplying,

   #{t_i <= delta} <= ceil((L-1)/sigma) * floor((L-1)/sigma + 1).

Write B := (L-1)/sigma = (L-1) w(delta).  The minimum over a of the number of
points of a+sigma Z in an OPEN interval of length (L-1)+sigma equals
floor(B+1) when B+1 is not an integer and B+1 when it is; in both cases it is
floor(B+1).  The per-point bound is floor(((L-1)+sigma)/sigma) = floor(B+1) as
well.  Multiplying gives floor(B+1)^2.

CAUTION (this is where a careless ceiling is wrong).  Writing ceil(B)^2 is FALSE
when B is an integer: for B = 4 the true bound is 25, not 16.  The forced-tilt
corollary therefore needs the STRICT inequality (L-1) w(delta_1) = 4:  if every
t_i <= delta with (L-1) w(delta) < 4 then B < 4, floor(B+1) = 4, and at most 16
squares are available -- a contradiction with 17.  []

## 4bis. Lemma R15 (rigidity with 15 axis-parallel squares).  PROVED

Let 4 < L < 5, gamma := L-4, and let an admissible packing of 17 unit squares in
[0,L]^2 contain exactly 15 axis-parallel squares, with x-intervals
[x_m, x_m+1], m = 1..15, so x_m in [0,L-1] = [0,3+gamma].  For generic
alpha in (gamma,1) set  n_i(alpha) := #{ m : x_m in (alpha+i-1, alpha+i) },
i = 0,1,2,3.  Then

   (a)  n_0+n_1+n_2+n_3 = 15  and  3 <= n_i <= 4  for each i;
   (b)  at most ONE x_m lies in each of the three windows
        (gamma,1),  (1+gamma,2),  (2+gamma,3);
   (c)  consequently at least 12 of the 15 left endpoints lie in
        [0,gamma] u [1,1+gamma] u [2,2+gamma] u [3,3+gamma].

The same holds for the y-endpoints.

PROOF.  (a)  The four open intervals (alpha+i-1,alpha+i), i = 0..3, cover
[0,3+gamma] except for the three points alpha, alpha+1, alpha+2 (using
alpha-1 < 0 and alpha+3 > 3+gamma, the latter because alpha > gamma); generic
alpha avoids all x_m, so the counts sum to 15.  Each n_i <= 4 by Step 1 of
Theorem A.  Hence n_i = 15 - sum_{j != i} n_j >= 15-12 = 3.
(b)  F(alpha) := #{m : x_m < alpha} = n_0(alpha) takes values in {3,4} and is
non-decreasing, so it has at most one jump on (gamma,1) and every jump is by 1;
a jump at alpha means some x_m = alpha.  Hence at most one x_m in (gamma,1).
Next F_1(alpha) := #{m : x_m < alpha+1} = n_0+n_1 = 15 - (n_2+n_3) lies in
[15-8, 15-6] = [7,9] and is also <= 8, so F_1 in {7,8}: at most one jump, and a
jump at alpha corresponds to x_m = alpha+1 in (1+gamma,2).  Finally
F_2(alpha) := #{m : x_m < alpha+2} = 15 - n_3 in {11,12}, giving at most one
x_m in (2+gamma,3).
(c)  [0,3+gamma] minus the three windows is exactly the union in (c).  []

REMARK.  With 16 axis-parallel squares the same computation forces n_i = 4 for
every i, F, F_1, F_2 are constant, and NO x_m lies in a window: that is Step 3
of Theorem A.  Lemma R15 is the exact quantitative decay of that rigidity when
one square is removed, and it is the starting point for the next step
(Section 10).

## 5. THEOREM A (main result).  PROVED, AND SHARP

THEOREM A.  Let  4 + 1/2 <= L < 4 + sqrt2/2 = 4.70710678118654752...
Then NO admissible packing of 17 unit squares in [0,L]^2 has 16 or more
axis-parallel squares.  Equivalently: every admissible packing of 17 unit
squares in a container of side L in [4.5, 4+sqrt2/2) contains at least two
squares with t_i > 0.

SHARPNESS.  At L = 4 + sqrt2/2 such a packing exists (Section 6), so the
constant 4 + sqrt2/2 cannot be increased.

Since U = 4.6755300936... lies in [4.5, 4+sqrt2/2), Theorem A applies at U and
at every L < U down to 4.5.

PROOF.  Write k = 4, gamma := L - 4 in [1/2, sqrt2/2).  Suppose 16 of the
squares are axis-parallel; call them S_1,...,S_16 with x-intervals
[x_m, x_m+1] subset [0,L], so x_m in [0, L-1].  Let Q* be the remaining square,
of tilt t* in [0,pi/4].

STEP 1 (at most 4 axis-parallel squares meet a vertical line).  If the open
x-intervals of k axis-parallel unit squares share a point, they pairwise
overlap in x-interior, hence pairwise have disjoint y-interiors; their
y-intervals are then k essentially disjoint unit intervals inside [0,L], so
k <= floor(L) = 4.

STEP 2 (at most 16 axis-parallel squares; so Q* is NOT axis-parallel).  Fix
alpha in (gamma,1) not congruent to any x_m mod 1 (a cofinite set of alpha).
The points of alpha + Z inside (0,L) are exactly alpha, alpha+1, alpha+2,
alpha+3 (alpha+3 < 4 < L, and alpha+4 < L would need alpha < gamma).  Every
open interval (x_m, x_m+1) has length 1 and neither endpoint in alpha+Z, so it
contains exactly one of those four points.  By Step 1 each point is contained
in at most 4 of them.  Hence at most 16 axis-parallel unit squares fit, and a
17th axis-parallel square is impossible; t* > 0.

STEP 3 (rigidity of the 16 left endpoints).  With 16 squares and 4 points each
carrying at most 4, EVERY point carries exactly 4, for EVERY generic
alpha in (gamma,1).  "alpha+i lies in (x_m,x_m+1)" means x_m in (alpha+i-1, alpha+i).
Since 0 <= x_m <= L-1 = 3+gamma, and alpha-1 < 0, alpha+3 > 3+gamma, we get for
every generic alpha in (gamma,1):

   #{m : x_m < alpha} = 4,  #{m : x_m in (alpha,alpha+1)} = 4,
   #{m : x_m in (alpha+1,alpha+2)} = 4,  #{m : x_m > alpha+2} = 4.

The function F(alpha) = #{m : x_m < alpha} is non-decreasing and equals 4 on a
cofinite subset of (gamma,1); a non-decreasing function constant on a cofinite
subset of an interval is constant on the interval, so no x_m lies in (gamma,1).
Adding the second identity, #{m : x_m < alpha+1} = 8 for all generic
alpha in (gamma,1), so no x_m lies in (1+gamma, 2); likewise none in (2+gamma,3).
Therefore

   x_m in [0,gamma] u [1,1+gamma] u [2,2+gamma] u [3,3+gamma],  exactly 4 in each.

(The four "clusters" are the four columns.)  In particular EVERY square of
cluster k has x-interval containing [k+gamma, k+1]: this is the CORE of
column k, of length 1-gamma = 5-L > 0.

STEP 4 (the cores are blocked).  Let k in {0,1,2,3} and x in (k+gamma, k+1).
Each of the 4 squares of cluster k satisfies x_m <= k+gamma < x < k+1 <= x_m+1,
so its OPEN x-interval contains x; hence 4 pairwise y-disjoint unit intervals
sit on the vertical line at abscissa x inside [0,L].  The chord of Q* on that
line is an interval disjoint from all four and inside [0,L], so

   chord_{Q*}(x) <= L - 4 = gamma   for every x in (k+gamma,k+1), k = 0,1,2,3.

STEP 5 (the fat part of Q* has nowhere to go).  By (0a),(0b),(0c) and
gamma in [1/2,1), the set  I* := { x : chord_{Q*}(x) > gamma }  is an open
interval of length  w(t*) - gamma sin 2t* >= sqrt2 - gamma.  By Step 4,
I* is disjoint from the closed set  Union_{k=0}^{3} [k+gamma, k+1].  Since
Q* subset [0,L]^2, I* is contained in

   [0,L] \ Union_k [k+gamma,k+1]
       = [0,gamma) u (1,1+gamma) u (2,2+gamma) u (3,3+gamma) u (4,L],

whose connected components have lengths gamma, gamma, gamma, gamma, gamma
(the last being L-4 = gamma).  An interval of length >= sqrt2 - gamma cannot be
contained in a component of length gamma as soon as sqrt2 - gamma > gamma,
i.e. L < 4 + sqrt2/2.  Contradiction.  []

BOUNDARY CASES EXPLICITLY COVERED.  (a) arbitrary real angles: only t* in
[0,pi/4] is used, via Lemma 0 which is valid for all real theta after reducing
mod pi/2 and reflecting; (b) contacts: all separations are weak (Step 1 uses
"disjoint interiors", Step 4 uses closed chords with pairwise disjoint
interiors, which still forces the length inequality); (c) squares touching the
walls: only (*) is used; (d) coincident x_m, squares stacked exactly, or Q*
touching several squares: no genericity of the CONFIGURATION is used anywhere,
only genericity of the auxiliary parameter alpha, which ranges over a cofinite
subset of an interval.

## 6. Sharpness construction.  COMPUTED_RIGOROUS (exact algebraic verification)

Let g = sqrt2/2 and L = 4 + g.  Take the 16 axis-parallel unit squares
[X,X+1] x [Y,Y+1] with X,Y in {0, 1+g, 2+g, 3+g}, and the 45-degree unit square

   Q* = { (x,y) : |x - (1+g/2)| + |y - (1+g/2)| <= g }.

All 17 are contained in [0,L]^2 and pairwise interior-disjoint, so
s_17 <= 4 + sqrt2/2 and Theorem A is sharp.

PROOF (self-contained).  Containment: the axis squares reach 3+g+1 = L; Q*
reaches 1+g/2+g = 1+3g/2 < L and 1+g/2-g = 1-g/2 > 0.  Disjointness among the
axis squares is clear since the four X-values give x-intervals [0,1],
[1+g,2+g], [2+g,3+g], [3+g,4+g] with pairwise disjoint interiors.  For Q*:
if p = (x,y) is in int Q* then |x-(1+g/2)| + |y-(1+g/2)| < g, so at least one
of the two terms is < g/2, i.e. x in (1,1+g) or y in (1,1+g).  But every axis
square has x-interval [X,X+1] with X+1 <= 1 or X >= 1+g, and likewise in y;
so p lies in no axis square.  []

This was additionally verified by exact symbolic arithmetic (sympy, surds in
sqrt2): 17 squares, all containments exact, all 136 pairwise separating-axis
tests exact, 0 overlaps.  The separating-axis decision routine was first
subjected to adversarial tests (identical squares; exact edge contact; exact
vertex contact; overlap of size 1/1000; two 45-degree squares in exact edge
contact and in 1/1000 overlap; a case where only one axis separates), and one
test EXPECTATION was found wrong by the routine and corrected -- the routine
itself passed all of them.

## 6bis. THEOREM A_k (the general statement; k = 4 is Theorem A).  PROVED

Let k >= 2 be an integer and  k + 1/2 <= L < k + sqrt2/2.  Then no admissible
packing of k^2 + 1 unit squares in [0,L]^2 has k^2 axis-parallel squares.  At
L = k + sqrt2/2 such a packing exists, namely the k^2 axis-parallel squares
[X,X+1]x[Y,Y+1] with X,Y in {0, 1+g, 2+g, ..., (k-1)+g}, g = sqrt2/2, together
with the 45-degree square {|x-(1+g/2)| + |y-(1+g/2)| <= g}.

PROOF.  Identical to Sections 5 and 6 with gamma := L-k, floor(L) = k, k
clusters [j, j+gamma], j = 0..k-1, cores [j+gamma, j+1], and the k+1 complement
components [0,gamma), (j,j+gamma) for j=1..k-1, (k,L], all of length gamma; the
contradiction is again sqrt2 - gamma > gamma.  The construction is verified
exactly as in Section 6 (the free set contains the open cross
{1 < x < 1+g} u {1 < y < 1+g}, and every interior point of the tilted square
lies in it).  []

REMARK.  k = 2 gives the classical 5-square packing in a square of side
2 + sqrt2/2 = 2.7071..., k = 3 the 10-square packing of side 3.7071..., and
k = 4 the 17-square packing of side 4 + sqrt2/2 = 4.70710678....  Theorem A_k
says exactly: that cross packing is OPTIMAL AMONG ALL PACKINGS OF k^2+1 unit
squares having k^2 axis-parallel squares.  For n = 17 the cross packing is NOT
globally optimal (U < 4 + sqrt2/2), which is precisely why every better
17-packing must have at least TWO tilted squares -- that is the content of
Theorem A at L = U.

## 7. THEOREM A'' (quantitative, open-condition version).  PROVED

Put   ell(delta) := cos delta + sin delta - sin 2delta   (strictly decreasing on
[0,pi/4] because ell'(t) = (cos t - sin t)(1 - 2 w(t)) <= 0;  ell(0) = 1,
ell(pi/4) = sqrt2 - 1).

THEOREM A''.  Let 4.5 <= L < 4 + sqrt2/2 and let delta in [0,pi/4) satisfy

        ell(delta)  >  max( (2L - 4 - sqrt2)/4 ,  L/5 ) .

(The two expressions cross at L = (20+5 sqrt2)/6 = 4.51184463531091...; for
L >= that value the first is the binding one, so for every L of interest here
the condition is simply ell(delta) > (2L-4-sqrt2)/4.)

Then no admissible packing of 17 unit squares in [0,L]^2 has 16 squares of tilt
<= delta.  Equivalently, AT LEAST TWO of the 17 squares have tilt > delta.

Numerically (delta is the largest admissible value; any smaller delta works):

    L = U = 4.6755300936...   delta < 0.01567005977 rad = 0.89782829 degrees
    L = 4.6                   delta < 0.05235068868 rad = 2.99947352 degrees
    L = 4.5625 (baseline)     delta < 0.07024135920 rad = 4.02453343 degrees
    L = 4.5                   delta < 0.09640010973 rad = 5.52331943 degrees

At delta = 0, ell = 1 and the condition reads 1 > (2L-4-sqrt2)/4, i.e.
L < 4 + sqrt2/2: Theorem A'' contains Theorem A exactly.

PROOF.  Suppose A = {i : t_i <= delta} has |A| = 16; write gamma := L-4 in
[1/2, sqrt2/2).  For i in A let

   C_i := { x : the vertical chord of Q_i at abscissa x has length >= 1 }.

By Lemma 0 and (0b) with g = 1 (the plateau value sec t_i is >= 1, so the
superlevel set at level 1 is the closed interval of half-length
w(t_i)/2 - sin t_i cos t_i), C_i is a closed interval of length
ell_i := w(t_i) - sin 2 t_i = ell(t_i) >= ell(delta), and C_i is contained in
the x-projection of Q_i, hence in [0,L].  Write p_i := min C_i, so
p_i in [0, L - ell(delta)].

Fix s with  max( L/5, (2L-4-sqrt2)/4 ) < s < ell(delta)  (non-empty: the
hypothesis gives ell(delta) > (2L-4-sqrt2)/4, and ell(delta) <= 1 while
L/5 = 0.9351... < (2L-4-sqrt2)/4 = 0.9842... at L = U; in general for
L >= 4.5, (2L-4-sqrt2)/4 >= L/5 iff 10L-20-5sqrt2 >= 4L iff L >= (20+5sqrt2)/6
= 4.512..., and for 4.5 <= L < 4.512 one simply takes s > L/5, which is then the
binding constraint and the proof is unchanged).

STEP 1'' (at most 4 cores meet a vertical line).  If x lies in C_i for k indices
i, then on the vertical line at abscissa x there are k pairwise interior-disjoint
chords of length >= 1 inside a segment of length L, so k <= floor(L) = 4.

STEP 2'' (four lattice points).  Fix a in (L-4s, s) (non-empty since s > L/5),
generic in the sense that no p_i lies in a + s Z.  The points of a + s Z inside
(0,L) are exactly a, a+s, a+2s, a+3s (a - s < 0; a + 4s >= L by a >= L-4s).
Every C_i has length >= ell(delta) > s, so (p_i, p_i + ell_i) contains a point
of a + s Z; assign i to the SMALLEST such point, a + k_i s.  Then
p_i in [a + (k_i-1)s, a + k_i s), and a + k_i s <= p_i + s < p_i + ell_i, so the
assigned point really lies in C_i.  Since p_i in [0, L - ell(delta)] subset
[a-s, a+3s) (using a < s and a + 3s > L - s > L - ell(delta)), we have
k_i in {0,1,2,3}.  By Step 1'' each of the four points is assigned at most 4
indices, and there are 16 indices, so EACH IS ASSIGNED EXACTLY 4.

STEP 3'' (cluster rigidity).  #{i : p_i < a} = #{i assigned to a} = 4 for every
generic a in (L-4s, s).  As in Theorem A Step 3 this non-decreasing function is
then constant on (L-4s, s), so no p_i lies in (L-4s, s); adding the next count,
no p_i lies in (L-3s, 2s), and then none in (L-2s, 3s).  Hence

   p_i in [0, L-4s] u [s, L-3s] u [2s, L-2s] u [3s, L-s],  exactly 4 in each.

STEP 4'' (cores).  If i is in cluster k then p_i in [ks, ks + (L-4s)] and
C_i = [p_i, p_i + ell_i] contains  Core_k := [ks + (L-4s), ks + ell(delta)],
an interval of length ell(delta) + 4s - L, which is > 0 because
ell(delta) + 4s > s + 4s = 5s > L (using ell > s and s > L/5).  Thus on Core_k there are 4
pairwise disjoint chords of length >= 1 and hence, for the 17th square Q*,

   chord_{Q*}(x) <= L - 4 = gamma   for every x in Core_0 u Core_1 u Core_2 u Core_3.

STEP 5'' (no room).  By (0a),(0b),(0c) the set { x : chord_{Q*}(x) > gamma } is
an open interval of length >= sqrt2 - gamma (here gamma in [1/2,1) is used).  It
must lie in one connected component of [0,L] minus the four cores, and those
components are

   [0, L-4s),  (ell, L-3s),  (s+ell, L-2s),  (2s+ell, L-s),  (3s+ell, L],
   ell := ell(delta),

of lengths L-4s, and L-3s-ell (four times), all <= L-4s because ell > s.  So a
contradiction follows as soon as

   sqrt2 - gamma > L - 4s   i.e.   4s > 2L - 4 - sqrt2,

which is how s was chosen.  []

REMARK (why this beats the obvious "inscribe a smaller square" argument).  An
earlier version of this theorem replaced each near-axis-parallel Q_i by the
concentric axis-parallel square of side 1/w(delta) and ran Theorem A on those;
it needs  sigma > (2L-1-sqrt2)/7  and yields only delta < 0.00914599 rad
(0.524 degrees) at L = U.  Theorem A'' uses the REAL chords (length >= 1, not
>= sigma) for the blocking and only the core intervals for the lattice, which
replaces the coefficient 7 by 4 and gains a factor 7/4 in delta.  Optimising the
level c in "chord >= c" instead of c = 1 gives the condition
w(delta) + c(1 - sin 2delta) > (2L-sqrt2)/4, maximised at c = 1; so c = 1 is
optimal inside this family.

## 8. What this does and does NOT give for G

OBLIGATION SUPPORTED: G (universal lower bound "every admissible packing has
L >= U"), via the sub-obligation

   G_tilt :  every admissible packing with L < U has at least two squares whose
             tilt exceeds an explicit delta(L) > 0.

Theorems A, A'', T1 PROVE G_tilt in the forms stated.  The region of the
17-square configuration domain that is now RIGOROUSLY EXCLUDED for every
L in [4.5, 4+sqrt2/2) is the closed (semi-analytic) region

   R_16 := { (a_1,theta_1,...,a_17,theta_17) : at least 16 indices i have
             dist(theta_i,(pi/2)Z) <= delta },
   with delta = 0 admissible for every L in [4.5, 4+sqrt2/2) (Theorem A) and,
   by Theorem A'', delta as large as
       0.01567005977 rad (0.8978 deg) at L = U,
       0.07024135920 rad (4.0245 deg) at L = 4.5625,
       0.09640010973 rad (5.5233 deg) at L = 4.5.

This is a genuine continuum (positive-dimensional, and of positive measure for
delta > 0), not a finite sample.  Its boundary cases (contacts, wall contacts,
equal coordinates) are inside the proof, not excluded from it.

NOT GIVEN.  Theorem A/A'' is compatible with the existence of a packing with
L < U in which three or more squares are tilted; the complement of R_16 is
where all the difficulty lies, and it is essentially the whole problem.
Concretely, writing  R_j(delta) := { at least j of the 17 squares have tilt
<= delta },  we have R_17 subset R_16 subset ... subset R_0 = everything, and
what is proved here is the exclusion of R_16(delta).  What is missing is an
exclusion (for L < U) of

   R_15(delta) \ R_16(delta),  R_14 \ R_15,  ...,  down to R_0 \ R_1
   (the last being the stratum in which at most one square has small tilt),

i.e. of the ENTIRE complement of R_16.  There is no covering shortcut: those
strata are not a finite list of points but the bulk of the domain.  I emphasise:
Theorem A is TRUE and a packing below U may still exist outside R_16.  The
additional theorem needed is a lower bound valid on the complement of R_16 --
for instance a version of Step 3 (the rigidity of the column clusters) that
survives the presence of two or more tilted squares.  I have not proved that,
and Lemma R15 shows only that the rigidity degrades gracefully by one step.

BEST RIGOROUS LOWER BOUND ON s_17 OBTAINED HERE: none beyond the 4.5625
baseline.  Theorems A, A'' do not by themselves lower-bound s_17; they are
conditional structure theorems.  The only unconditional numerical fact I add is
an UPPER bound, s_17 <= 4 + sqrt2/2 = 4.70710678..., from Section 6.

## 9. Exploratory computations (NOT used in any proof)

COMPUTED_HEURISTIC (floating point, exploratory).  For the sub-problem "how
many MUTUALLY parallel unit squares fit in [0,L]^2, L = 4.6755, when the common
direction makes angle t with the container axes", the transversal-line bound
   n <= min_beta sum_k floor( ctilde_t(beta+k) )
(ctilde = the largest interval containing the x-intervals of all squares whose
y-interval meets the line, computed from the band-chord of the rotated
container) evaluates to 16 for t <= 7 degrees and to 17 for t >= 8 degrees.
So this mechanism alone does NOT exclude 17 mutually parallel squares at large
common tilt; the exactly-parallel case away from the container axes remains
open.  A 2-D lattice (piercing) bound and a greedy/ILP covering bound were also
tried and are weaker (18-25).  These numbers are heuristic and are not used
anywhere above.

## 10. Adversarial testing of everything computational

(1) SEPARATING-AXIS ROUTINE (used only to double-check Section 6).  Exact
sympy arithmetic over Q(sqrt2).  Hostile inputs: identical squares; exact edge
contact; exact vertex contact; overlap of 1/1000; two 45-degree squares in exact
edge contact and in 1/1000 overlap; a configuration where a single axis
separates.  All passed.  One of my own EXPECTED answers was wrong (a 45-degree
square against [7/10,17/10]x[-1/2,1/2] does overlap) and the routine caught it.

(2) THE RIGIDITY STEP (Step 3 / Step 3'').  Its exact combinatorial content is:
for a multiset of 16 reals x_m in [0,L-1] with 4 < L < 5, the condition
"max_i n_i(alpha) <= 4 for every generic alpha in (L-4,1)" is EQUIVALENT to
"the x_m lie in the four clusters [k,k+(L-4)], 4 in each".  I tested the
non-trivial implication by brute force on 40000 multisets drawn from four
adversarial distributions (uniform; near-cluster with one outlier; one endpoint
forced into a forbidden window; unequal cluster sizes), refining alpha to 60000
sample points whenever a candidate survived:  0 counterexamples.  Targeted
checks: the multiset with one endpoint at 0.85 (inside the forbidden window
(0.6755,1)) gives max_i n_i = 5, exactly as the proof predicts; the perfect grid
and an arbitrary in-cluster spread both give 4.

(3) A big-M MILP feasibility model for "16 axis-parallel unit squares with one
left endpoint pinned inside a forbidden window" was also built.  It returned
FEASIBLE for the allowed pinned values (0 and L-4) and hit the time limit on the
forbidden ones without proving infeasibility.  I record this as INCONCLUSIVE and
do NOT use it as evidence; the proof of Step 3 does not depend on it.

## 11. Next materially different step

The single missing implication is the stratum "15 squares of small tilt, 2
tilted".  Lemma R15 says the rigidity does not collapse: at most one left
endpoint escapes each of the three windows, so at least 12 of the 15 endpoints
still sit in the four clusters and at least one cluster still has 4 members.
The materially different step I would take next is NOT to re-run Theorem A, but
to replace the pointwise blocking inequality by a BUDGET inequality.  Precisely,
write N(x) for the number of small-tilt squares whose core interval C_i contains
x, and c_1(x), c_2(x) for the vertical chords of the two tilted squares.  Then
Lemma 1 gives, for every x,

   N(x) + c_1(x) + c_2(x)  <=  L,

while integrating over x gives  integral N >= 15 * ell(delta)  and
integral c_1 = integral c_2 = 1.  Combining the two with the cluster structure
of Lemma R15 (which localises where N can drop below 4) is an honest inequality
chain with no new hypothesis, and it is the natural next attempt.  I have NOT
carried it out, and I am not asserting that it closes; the stratum with three or
more tilted squares is untouched by any of this.
