# WB95: a restricted packing theorem

The complete fresh execution and reconciliation are recorded in REPORT.md
and REPLAY_CHECKS.json. All 2048 roots passed. This is a computer-assisted
restricted theorem, not a standalone solution of OPT or a new scalar lower bound.

**Theorem.** If seventeen closed unit squares with disjoint interiors lie
in [0,L]^2 and L<=11689/2500, at least one square has unsigned tilt strictly
greater than 19/2 degrees. Boundary contact is allowed and the number of
nonzero or exceptional angles is unrestricted. Unsigned tilt is the smallest
angle between an edge direction and a coordinate axis, in [0,45] degrees.

## Exact weight and its verified integral bound

Put s=3937/4000, d=3693/5000, h=4913/20000 and Pi=[d,s]^2. Divide Pi
into twelve by twelve equal subcells. For 0<=a,b<12 set

    alpha=min(a,11-a), beta=min(b,11-b),
    Y_ab = R_(min(alpha,beta),max(alpha,beta)),
    X_ab = 144 Y_ab / sum_(a,b) Y_ab.

The nonzero entries of R (all others are zero) are

    R00=33653/2792, R02=1346/2723, R03=6571/4766,
    R04=3139/2973, R05=19033/3336, R15=2410/4771,
    R25=2059/3546, R35=883/1335, R55=14741/4630.

On subcell (a,b) let W=X_ab/h^2, extend it s-periodically in both
coordinates and put it zero outside the translated band cells. Values on
subcell boundaries do not affect integrals. W is nonnegative, D4-invariant
about the band-cell centre, and has integral one per period cell.

The numerical lemma required here is

    integral_Q W >= 447/500                              (WB95-I)

for every unit square Q, at every centre and both signs of unsigned tilt
in the closed interval [0,19/2] degrees. This lemma is computational, not
an assumption on the actual packing. Its full finite verification is the
successful fresh execution in this package (2048 roots, 96371 exact leaves).

For precision, the verification proves a closed continuum statement. D4
and periodicity reduce centres to o+[0,s/2]^2, o=d+h/2. Use u=tan(t/2),
with rational outward endpoint enclosures proved using alternating atan
series and pi=4(atan(1/2)+atan(1/3)). Four closed degree bins
[0,6],[6,8],[8,9],[9,19/2] cover every required angle. Each is tiled by
8 angle intervals and 8 by 8 position squares, hence 2048 root domains.

At a leaf, choose a rational reference rotation (c0,s0). If TD bounds
|tan(t-t0)| throughout the leaf and centres vary by at most r in each
coordinate, an inner square of half-side

    0 < a <= 1/(2(1+TD)) - r(c0+s0)

lies in every square represented by the leaf. Its vertices are rational.
The verifier computes its W integral exactly using piecewise polynomial
antiderivatives and Green's theorem. It accepts only if that rational
integral is at least 447/500; otherwise it subdivides into closed children
covering the leaf. The successful fresh execution starts from each whole
root, accepts every eventual leaf and exhausts every stack. Thus monotonicity
of integration for W>=0 proves (WB95-I) on every root, including all endpoints.
No floating value establishes an inequality. Full source soundness and
symmetry/containment arguments are in the admitted foundation and source
review cited by REPORT.md. The wrapper forbids old checkpoints and requires
complete input-bound execution; a bare old PASS record does not prove this
lemma.

## Geometric deficit argument

The integral of W over [0,V]^2, V=11689/2500, is 16: exactly sixteen full
band cells contribute, all others meeting the container only on null
boundary sets. Disjoint interiors therefore imply

    sum_(i=1)^17 integral_(Q_i) W <= 16.                  (1)

We recall the admitted zone argument, including the relevant boundaries.
For tilt t set w=cos(t)+sin(t), ell_s(w)=w-s(w^2-1), and

    Z(t)=union_(q in Z) (qs+ell_s(w)/2-h, qs+s-ell_s(w)/2).

An interior vertical chord has length at least s at offsets
|u|<=ell_s(w)/2; at t=0 its supporting lines are excluded, a null set.
If a centre coordinate is outside Z(t), one whole band column is in that
chord-width interval. Integrating each chord over a full vertical period,
and then over the column, proves integral_Q W>=1. The same applies with
x and y interchanged. Thus every square with integral less than one has
both centre coordinates in its open zones.

Use T_z=25/2 degrees, which is larger than 19/2 degrees. The admitted
rational bound w(T_z)<M=1193/1000 gives, with g(w)=(w+ell_s(w))/2,

    g(M)-s = 3668687/8000000000 > 0,
    ell_s(M)-2h = 1140468687/4000000000 > 0,
    1-2(s+h-ell_s(M))^2
       =4709653191718096031/8000000000000000000 > 0.

Here ell_s decreases on [1,M] and g is concave with g(1)>s. Consequently
the zone hypotheses hold for every tilt under consideration and each
individual zone is contained in the T_z zone. Containment in [0,V]^2
restricts each coordinate's zone index to q=1,2,3: the q=0 zone ends at
s-ell_s(w)/2<=w/2, and the q=4 zone starts at or above V-w/2. Open zones
handle equality correctly.

There are therefore only nine possible T_z zone cells for centres of
squares with integral less than one. Each cell has diameter less than one
by the displayed bound. Centres of interior-disjoint unit squares are
at least one apart, since their open incircles of radius 1/2 are disjoint.
At most nine squares can have an integral deficit.

Suppose now that all seventeen tilts were <=19/2 degrees. By (WB95-I),
each possible deficit is at most 1-447/500=53/500. All other squares have
integral at least one. Hence

    sum_(i=1)^17 integral_(Q_i) W
       >= 17-9*(53/500) = 8023/500 > 16,

contradicting (1). The complete finite integral verification supplies (WB95-I),
so the theorem follows. The excess is exactly 23/500.

The theorem leaves the whole class with a tilt above 9.5 degrees outside
its exclusion. In particular it does not exclude the known upper-bound
construction, whose large angles are above 21 degrees. It determines
neither the optimum nor a stronger unrestricted bound for L.
