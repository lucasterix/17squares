# Admitted analytic RDZB foundation; numerical bin hypotheses remain separate

27 September 2026. This reconstructs the already independently audited
P0/CH/Z/Z'/C/WB-A/ZB chain in `inputs/AUDIT_ZB.md`, A1--A4. It does not
admit any of the forty-one numerical bin bounds. All angles in formulas
below are radians; a degree value means its exact multiple of pi/180.

## Setting and weighted budget

Let seventeen closed unit squares Q_i have disjoint interiors in [0,L]^2,
L <= V=11689/2500. Put s=3937/4000, d=V-4s=3693/5000,
h=s-d=4913/20000, Pi=[d,s]^2 and epsilon=1/64. A weight W is a nonnegative
Lebesgue density, periodic with period s in each coordinate, zero almost
everywhere outside Pi+s Z^2, and with integral one on a period cell.
No symmetry or piecewise constancy is needed for this analytic theorem.
Write I(Q)=integral_Q W. Boundaries have zero measure.

Only the sixteen translated band cells with indices 0,...,3 in each
coordinate contribute to the integral on [0,V]^2. Others meet that square
at most on boundary lines. Thus integral_[0,V]^2 W=16 and

    sum_i I(Q_i) <= 16.                                      (1)

Equivalently, for p in Pi, define Lambda_p=p+s{0,1,2,3}^2 and
N_p(Q)=#(Lambda_p intersect int Q). Each point is in at most one interior,
so sum_i N_p(Q_i)<=16 for every p. The whole lattice p+s Z^2 has no
additional points in (0,V)^2, since p_x-s<=0 and p_x+4s>=V, similarly
in y. Translation and Tonelli give integral_Pi W(p)N_p(Q)dp=I(Q).
This concerns densities. Extending an almost-everywhere argument to an
arbitrary atomic phase measure would require a separate argument.

## Chords, zones, and the walls

For unsigned tilt t in (0,pi/4], let w=cos(t)+sin(t). A vertical interior
chord at horizontal offset u has length 1/cos(t) on the central plateau,
then (w/2-|u|)/(sin(t)cos(t)) until |u|=w/2. Consequently, for 0<H<=1,
its length is at least H exactly when

    |u| <= ell_H(w)/2,   ell_H(w)=w-H(w^2-1).

At t=0 the condition is instead |u|<1/2. The two supporting lines must not
be counted as nonempty interior chords. Horizontal chords have the same
length function, also for either sign of the angle.

Write ell=ell_s(w). Assume ell>=2h. Define the open periodic zone

    Z(t) = union_{q in Z} (qs+ell/2-h, qs+s-ell/2).

If c_x is outside Z(t), a whole band column [qs+d,(q+1)s] lies within
[c_x-ell/2,c_x+ell/2]. Indeed, write c_x=ks+r, 0<=r<s. For
r<=ell/2-h use q=k-1; for r>=s-ell/2 use q=k, noting
r<s<=d+ell/2. At almost every abscissa in that column the chord has
length at least s. A nonnegative s-periodic vertical density integrates
over that chord to at least one full vertical period. Integrating across
the column collects all horizontal support in one period, hence I(Q)>=1.
The same conclusion holds if c_y is outside Z(t). Alternatively the
chord contains a vertical lattice point for almost every phase; equality
of its length to s removes only one residue of p_y for each p_x.
The zero-angle supporting lines remove a null set of p_x.

Set g(w)=(w+ell_s(w))/2. Containment puts c_x in [w/2,V-w/2]. If
g(w)>=s, the zone with q=0 ends at s-ell/2<=w/2, and the zone with q=4
starts at 4s+ell/2-h>=V-w/2. More distant zones are also inaccessible.
Their openness makes equality harmless. Thus only q=1,2,3 can occur.

## An admissible zone angle, with small rational bounds

For T=25/2 degrees, set M=1193/1000. We have w(T)<M: put x=55/252,
so T=5*pi/72<x using pi<22/7. On [0,x], the Taylor upper polynomial

    P(u)=1+u-u^2/2-u^3/6+u^4/24+u^5/120

is increasing (P'(u)>1-u-u^2/2>0 there), and w(T)<=P(T)<P(x)<M.
The exact P(x) and slacks are in CHECKS.json. On [1,M], ell_s is decreasing,
g is concave, g(1)=1>s, and

    g(M)-s = 3668687/8000000000 > 0,
    ell_s(M)-2h = 1140468687/4000000000 > 0.

The zone side sigma(w)=s+h-ell_s(w) is positive and increasing on [1,M].
Moreover

    1-2 sigma(M)^2 = 4709653191718096031/8000000000000000000 > 0.

These inequalities prove all required zone hypotheses for every t<=T.
The zones for smaller t are contained in the corresponding T zones.
Their nine admissible two-coordinate cells each have diameter less than
one. Centres of disjoint-interior unit squares are at least one apart,
because their open inscribed disks of radius 1/2 are disjoint. Each cell
therefore contains at most one centre.

For t<=epsilon, the square contains a concentric axis-parallel square
of side 1/w(t). Since w(t)<=1+t<=65/64,

    1/w(t) >= 64/65 = s+19/52000 > s.

Its interior contains a closed period square of side s; hence I(Q)>=1.
This verifies WB-A without numerical trigonometric evaluation.

## Conditional profile theorem and the finite-bin interface

Let m_W(t) be the infimum of I(Q) over all centres and orientations of
unsigned tilt t. Suppose 0<Y<=pi/4 and a finite collection of closed bins
[a_b,b_b], with 0<=a_b<b_b<=pi/4, covers [0,Y], and **it has
actually been proved** that
m_W(t)>=theta_b throughout each bin. For 0<y<=Y define

    Lambda(y)=min{theta_b:a_b<y}.

At y=0 use bins starting at zero. For every t<=y, some covering bin
containing t starts before y; at t=y>0 this follows by taking a sequence
approaching y from the left and using finiteness and closedness of the
bins. Thus m_W(t)>=Lambda(y). Bins ending far below y may weaken this
minimum but cannot make it unsound. Lambda is nonincreasing. Set

    B(y)=0 for y<=epsilon,
    B(y)=max(0,1-Lambda(y)) for epsilon<y<=Y.

Then B is nonnegative and nondecreasing, and 1-I(Q)<=B(t) for every
square of tilt t<=Y. The strict a_b<y is legitimate at a common endpoint;
it prevents an unnecessarily weaker bin beginning there from lowering
an already valid bound. Dropping bins is valid only with a fresh guarantee
that the remaining closed bins cover the required interval.

Order the tilts tau_1>=...>=tau_17, let k=#{tau_i>epsilon} and
j=#{tau_i>T}. Let E be the j large-angle squares, and D the squares with
tilt <=T whose centres lie in the nine T-zone cells. Then |D|<=9, and
D and E are disjoint. Every square outside D union E has a coordinate
outside its own zone (by the wall and nesting arguments), so its integral
is >=1. Equation (1) yields

    sum_{i in D union E}(1-I(Q_i)) >= 1.

Replacing deficits by B, ignoring the zero near-axis terms and taking the
largest at most 9+j nonnegative terms proves

    sum_{m=1}^{min(k,9+j)} B(tau_m) >= 1.                   (ZB)

For a nonincreasing generator y_1,...,y_17 with y_1<=Y, put
j_star=#{y_m>T}. If sum_{m=1}^{min(17,9+j_star)} B(y_m)<1, no actual
packing satisfies tau_m<=y_m for every m. This follows from monotonicity,
j<=j_star, and nonnegativity. A tail of exactly 1/64 radians means at
most the specified number of exceptional squares, not exactly that many.
All inequalities defining the profile domain are closed; the final deficit
sum must be strictly below one.

This proves the foundation and the implication from valid bin bounds to
profile exclusion. It supplies none of those bin bounds by itself.

## Relation to FC1-RANK and admitted coverage

Each of the sixty frozen profile generators has its three largest angles
at least 9 degrees. Using pi>3 and monotonicity of cos(t)+sin(t),

    w(9 degrees) > 1+3/20-(3/20)^2/2-(3/20)^3/6
                 =18211/16000 > 9/8.

Consequently each generator satisfies

    2+1/w_1+1/w_2+1/w_3 < 14/3 < V,
    V-14/3=67/7500.

Thus FC1-RANK alone rejects none of the sixty generators; it does not
subsume any whole profile orthant. Portions near their lower boundaries
are, of course, already excluded. Nine generators have exactly four
exceptional angles with maximum <=13.5 degrees and are already excluded
by C13-T135 (indices in CHECKS.json). This is a generator comparison,
not an assertion that each entire downward orthant is covered by C13.

The ambient profile with all seventeen tilts equal to 9.5 degrees belongs
to orthant 41. The estimate

    w(9.5 degrees) > 1+19/120-(19/120)^2/2-(19/120)^3/6
                   =11872781/10368000 > 2289/2000

shows that it passes CM9, the weaker rank-count width thresholds and
FC1-RANK at L=V; k=17 puts it outside the k=3 and k=4 exclusions. This
is only a vector of angles. There are no centres and no packing witness.
It does not certify survival of every accepted geometric necessary rule,
or an increase of the globally admitted packing domain. A bin-admitted
RDZB theorem could strengthen the present pure angle restrictions, but
full RDZB and total accepted-scope comparison remain pending.
