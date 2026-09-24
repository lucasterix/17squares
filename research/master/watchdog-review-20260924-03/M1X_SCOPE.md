# Master audit of the fixed-period separable obstruction

This is a non-author derivation of the plain phase-count part of the M1-X
extension in Team A's xaudit-area-scope. The extension is attributed to that
auditor. No general prohibition on weight functions, other periods, joint
geometry or pointwise occupation certificates is asserted.

Put V=11689/2500, s=3937/4000, d=V-4s=3693/5000. Phases are represented
in (0,s]^2. For p in this set let N_p(Q) count points of p+s Z^2 in the OPEN
interior of Q, and let C(p) count the lattice points in the open container.
Every actual packing satisfies sum_i N_p(Q_i)<=C(p).

Fix any finite nonnegative Borel measure nu on this phase set. A separable
count certificate would contradict a proposed unsigned-angle profile if

    sum_i inf_{Q of the specified angle, Q contained in [0,V]^2}
               integral N_p(Q) dnu(p) > integral C(p) dnu(p).

The infima do not impose pairwise disjointness between different squares.

**Claim AREA-M1X-S:** such a contradiction is impossible for every profile
(45 degrees; x repeated n times; 0 repeated 16-n times), where
x=2 atan(13/250) and n=0,...,16. This is an obstruction at this fixed V and
period s, not a packing construction and not a global numerical ceiling.

## Proof

One phase coordinate in (0,d) gives five open-container lattice points;
one in [d,s] gives four. Thus C is respectively 25, 20 or 16 according as
two, one or no coordinates are outside [d,s]. This includes the boundary
phases correctly, since points on the container boundary are not counted.

Let A be an axis-parallel unit square with centre chosen uniformly in J^2,
where J=[1/2,s+d-1/2] has length ell0=s+d-1. Let X have unsigned tilt x
and centre uniformly in I^2, where I=[w/2,s+d-w/2],
w=cos x+sin x=68831/62669, with length ell=s+d-w. These distributions
are mathematical averaging devices; different squares may overlap.

Every such A or X lies in the container, contains the closed rectangle
[d,s]^2 strictly in its interior, and has its interior disjoint from the
other fifteen translated band rectangles. For X, this follows from its
inscribed axis square of side 1/w and circumscribed axis square of side w:

    s-1/(2w) < w/2,   s+d-w/2 < d+1/(2w),
    I+[-w/2,w/2] = [0,s+d].

The analogous A inequalities replace w by 1. All these strict inequalities
and positive lengths are checked exactly in check_area_bounds.py. In
particular N_p(A)=N_p(X)=1 at every band phase p in [d,s]^2.

Use a 45-degree square E centred at g=(s+d/2,s+d/2). Its open interior is
the diamond |z_x-g_x|+|z_y-g_y|<1/sqrt(2). The nearest band rectangles
have L1 distance d from g. Since d>1/sqrt(2), E misses every band probe.
It is contained in the container. It contains at most two points of ANY
phase coset: any two such points must have L1 distance less than sqrt(2),
whereas 2s>sqrt(2). Their lattice indices must therefore be adjacent in the
square lattice. Three indices cannot be pairwise adjacent, since that lattice
is bipartite. Thus N_p(E)<=2 everywhere and N_p(E)=0 on the band.

We next bound the averaged counts outside the band. For a translating open
interval of length a<2s, the count of one coset is at most two. The set of
translation parameters producing count two consists of intervals of length
max(a-s,0), separated by gaps at least 2s-a. Over a translation interval of
length h<2s-a, the measure of that set is at most max(a-s,0). Consequently
the mean count is at most 1+max(a-s,0)/h. Endpoint conventions do not change
this integral; all counts are measurable and bounded.

For X, any horizontal or vertical chord has length at most lambda=1/cos x.
The exact inequalities ell<2s-lambda and ell<2s-w hold. Therefore, conditional
on a horizontal line meeting X, averaging its lattice count over the horizontal
centre coordinate bounds it by

    alpha = 1+(lambda-s)/ell.

The mean number of horizontal coset lines meeting X, averaging the vertical
centre coordinate, is at most beta=1+(w-s)/ell. For a mixed phase, its band
coordinate has exactly one line meeting the entire possible square; choosing
the direction accordingly gives mean count at most alpha. For a doubly
non-band phase, condition first on the vertical centre, apply the chord bound
on each line, and then average vertically. The mean count is at most alpha*beta.
No independence of a square's two chord lengths is assumed here.

For A the corresponding mixed and doubly non-band bounds are alpha0 and
alpha0^2, with alpha0=1+(1-s)/ell0. This uses ell0<2s-1.

The exact rational constants satisfy, for every n=0,...,16,

    (16-n)*alpha0 + n*alpha + 2 <= 20,
    (16-n)*alpha0^2 + n*alpha*beta + 2 <= 25.

The maxima are less than 18.543 and 21.565, respectively; the proof uses the
exact rational comparisons, not these rounded displays. On band phases the
total is exactly 16. Thus for every phase the sum of the averaged square
counts is at most C(p). Integrating against nu and interchanging the finite,
bounded nonnegative integrals gives a sum of averaged scores at most
integral C dnu. Each per-square infimum is no larger than its averaged score.
This proves the claimed obstruction for every nu simultaneously. No choice
of a joint packing, or existence of one, is inferred. QED.

## Relevance and limits

For n>=2, the cited independent area audit checks that these angle profiles
survive its seven named rank/profile tests. They have k=n+1, so the obstruction
has examples in each class k=3,...,17. Being uncovered by a specified list is
not geometric feasibility and not absence of all other theorems. A whole
downward angle orthant is not declared open merely because its corner survives.

The argument above admits only the plain separable common-phase-measure
statement. Any extension to additional zone constraints must bind their precise
definitions and be checked separately. Changing the period, exploiting
pairwise disjointness jointly, or using a stronger pointwise certificate is
outside this obstruction. Those are valid reopening mechanisms.
