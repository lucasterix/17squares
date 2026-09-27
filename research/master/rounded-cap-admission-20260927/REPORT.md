# RR-114--117: strip and partial rounded-cap admission; a new exterior-cap proof

27 September 2026. Baseline 6681bc812593b58d0615dc5f355944d7b6cf4013.
No new Team A/B delivery at intake. This finishes the earmarked B015 review
from b11d08c9459bd23dac81f1cb670b40ecacc98058, then develops one new analytic
mechanism. Bounds remain 23099/5000 < s17 <= U. No full k7 closure.

## RR-20260927-114: Z-STRIP-CAPACITY admitted

The complete original strip audit in capdef/REPORT.md and the separate
capdef-adv/AUDIT.md were read against the master proof and admitted Z-cut
geometry. The signs of both upward normals, acute angle between them,
distance h0<1/sqrt(2), containment of all centres, and closed contacts agree.
Unit separation gives (n-1)sqrt(1-w^2)<=D for n points in a width-w<1 strip.
For seventeen centres at L<=11689/2500, the cut supports give
w=h0+D sin(gamma), D<26/5. If gamma<=1/22, w<189/200, hence
16 sqrt(1-w^2)>26/5, a contradiction. The endpoint gamma=1/22 is included.
The unchanged independent exact kernel was fully read and freshly replayed;
its complete output matches the released output byte-for-byte.

Before: an independently audited master candidate. Now: admitted exclusion
of the full supporting-angle interval [0,1/22] for every chord supplied by
RESIDUAL-Z-CUT in this seventeen-square container domain. Arbitrary frames
are allowed. This is a **Teilbeweis**, with additional **Absicherung**.
It is applicable to O6/O7, but does not close the k7 class or prove residual
connectivity. The interval 1/22<gamma<pi/4 remains open. No scalar gain.
P0 scope reconciliation, P2 geometric interaction and P8 full-domain gate apply.

## RR-20260927-115: ROUNDED-CAP-PARTIAL admitted

Master read the complete CAPDEF.md, CAPDEF_v2.md, original audit and v3
erratum, and checked the unchanged independent Fractions implementation.
For a deficient cap put the apex square at Q=[-1/2,1/2]^2, let n=(c,s),
c>=s>=0, c^2+s^2=1, let 0<h<1/sqrt(2), and let R=Q+B(0,1/2).
Set H=(c+s)/2, u0=(c-s)/2, y=h-u0. The admitted reduction is

    D_cap=1/2-Delta-A_Q <= F=1/2-A_Q-h w_R/2.

Endpoint centres are outside int(R) because of their inscribed disks. The
perpendicular foot is internal because the cap base is strictly longest;
the open unit disk in R then makes the segment bracket the full section.
No conclusion about the endpoint square frames is assumed. Contacts survive.

Admitted F<1/64 scope is the UNION of:
1. theta=0 and theta=pi/4, all 0<h<1/sqrt(2);
2. 0<=theta<=pi/4, 0<h<=u0;
3. 0<theta<pi/4, u0<h<=H, h>=s-c/2 and y<=c/2.

For theta=0 the stronger F<=0 holds. In case 3, y<=c/2<1/2 ensures that
b=sqrt(1/4-y^2) exists. The source's more general intermediate two-ended
formula is admitted only with y<=1/2; do not silently extend it beyond that.
At h=H the cap-area formula and endpoint bounds remain valid directly, so
the stated closed endpoint needs no strict-region extrapolation.

The top-segment endpoint and the opposite corner-disk chord give
F<=F_M and, with S=2y, C=sqrt(1-S^2),
8cF_M=(c-s+S)(1-cC)+(c-s)sS-c^2 S^2/s.
S<=c implies C>=s. The quadratic majorant has
a0=(c-s)(1-c), a1=(1-c)+(c-s)s,
a2=-c(c-cs+s^2)/(s(1+s))<0.
Its maximum is below c/8 exactly when the stated sufficient polynomial E
is positive. The auditor constructs D^6 E directly by polynomial products,
not by interpolation; all 13 coefficients agree. The degree-12 Sturm
calculation has zero roots on [0,5/12] and positive endpoints. The latter
interval contains [0,sqrt(2)-1]. The region-I quartic is also checked by
exact Sturm arithmetic. The geometric selections and inequalities were
checked analytically; the eight exact point controls are supplementary,
not a continuum proof. The one fresh unchanged replay checks both kernels
and all rational controls, with explicit failing exceptions and PASS.

Category: **Fortschritt in Aufgabe Randkompensation**, admitted proof
ingredient; no scalar gain. It adds arbitrary-frame local information beyond
PARALLEL-CAP, but not a universal 1/64 cap bound. P1 (y>c/2), P2 (h<s-c/2)
inside region II and the still-unadmitted P3 exterior region remain outside
this admitted union. Overlap with admitted boundary points is not new scope.
The new master P3 candidate below is kept separate. O6/O7; P0/P2/P8.

The v3 sentence that the relaxation is not a square theorem is interpreted
precisely: an upper bound for F DOES imply the same bound for actual D_cap
via the proved reduction. A point with F too large does NOT imply a square
counterexample. Full validity and a nonduplicated global area allocation
are still needed. A supply of spread>=pi/8 triangles is not proved, and is
not necessary to every conceivable consumer: it is only one proposed route.
The admitted boundary/apex identities already exist; what is missing is a
complete useful allocation of their terms, not the identity itself.

## RR-20260927-116: SINGLE-SHIFT-OBSTRUCTION admitted

At t=tan(theta/2)=2/7, c=45/53, s=28/53, y=20/401,
b=399/802 and h=8937/42506, the exact best single-shift sub-body bound is
Phi=88272091/5369145390>1/64, while the actual relaxation value is
F=108417431/10738290780<1/64. The independent boundary-distance test verifies
both endpoints of R, hence that F is exact at this point.

Here is the complete scope argument, including shifts outside the two
central pieces mentioned in the audit. Let
g(rho)=len_Q(h-rho)+2sqrt(1/4-rho^2), with |rho|<=1/2 and a nonempty
Q-section. Its domain is [h-H,1/2], because h-H>-1/2 and h+H>1/2.
On [h-H,y], g'=1/(cs)-2rho/sqrt(1/4-rho^2)>0: the ratio is increasing
in rho and its value at y gives the strictly positive lower bound
48571/23940. On [y,h+u0] the Q-section is constant and rho>0, so g
decreases. On [h+u0,1/2) its derivative is -1/(cs)-2rho/sqrt(1/4-rho^2)<0.
Continuity handles both endpoints. Thus rho=y is the global maximum of g
and gives the smallest possible single-shift upper bound Phi.

Category: **nachgewiesene Methodengrenze**, master accepted, P2 gate.
This rules out proving F<=1/64 at this point solely by one such sub-body
chord lower bound, even with an optimally chosen shift. It excludes neither
two-ended constructions nor other geometric inequalities. It is not a
violation of the desired F bound, an actual packing, or an obstruction to OPT.
The P1 plan's use of b beyond y=1/2 is separately invalid as recorded in v3;
the exact point y=1971/2900 at t=2/5 demonstrates that domain issue.

## RR-20260927-117: EXTERIOR-CAP, new author proof pending independent audit

EXTERIOR_CAP.tex contains a complete new English derivation. For any
centrally symmetric planar convex body, its section length w(h) is even,
concave and nonincreasing for h>=0; moreover h w(h) is concave there.
This reduces a lower bound for h w(h) on a height interval to two endpoints.

For the rounded square, the new theorem is

    H=(c+s)/2 <= h <= 1/sqrt(2)  ==>  h w_R(h)>=1  ==> F<=0.

At the outer endpoint the unit disk suffices. At h=H, if c<=2s, two flat
boundary segments give H w(H)>=(c+s)^2/(4cs)>=1. If c>=2s, use one flat
segment and one corner disk, then sqrt(1/4-s^2)>=1/2-s. The remaining
algebra, with t=s/(1+c)<=sqrt(5)-2<1/4, is the nonnegative expression

    HW-1 = t*((1-4t)*(2-t-2*t^2)+t^5) / (2*(1+t^2)^2*(1-t^2)).

No root search, mesh or optimization is used. The resulting geometric
corollary is that every deficient cap, irrespective of square frames, has
its opposite line cutting the interior of the apex square. This would
remove the whole P3 range, with F<=0 rather than merely F<=1/64.
All geometric endpoint memberships, contacts, s=0, c=s, and product
concavity are spelled out. The tiny P3_ALGEBRA.py check verifies the full
polynomial identity by coefficient arithmetic and passes; it is not an
independent analytic audit. Cached LaTeX compilation completed cleanly.

Validity: author proof, independent audit pending. Potential contribution:
**Fortschritt in Aufgabe Randkompensation**, not a claimed global breakthrough.
This is a materially new endpoint mechanism, so a new narrow audit is
justified; it is not a repetition of B015 or a larger algebraic sweep.
P1/P2, supporting angles above 1/22, and the global allocation remain open.
O6/O7; P2 analytic mechanism and P8 admission gate.

## Decision

B015 is now fully integrated and stays closed. B016 audits EXTERIOR-CAP at
the next safe intake, with a separately bounded test of whether this same
endpoint mechanism helps P1/P2. A030 revision 1 and all older pending/deferred
reviews are unchanged. No extra spawner, repeated worker or old replay.
Current A46 receipt and new B38 receipt/start remain unconfirmed. The current
accepted bound is EXT46198, not the historical EXT461 label in B's report.
