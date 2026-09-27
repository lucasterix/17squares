# C14-SI4-CENTRE-CAP: an analytic candidate, awaiting non-author audit

This is a complete author argument for a scoped necessary restriction.
It is not yet admitted and is not a proof of SI4 or of optimality.

## General lemma

Let d<C and let a family of unit squares have centres in rectangles of the
form

    |x-x0| <= (C-f)/2,  |y-y0| <= (f-d)/2,

with the same x0,y0,C,d, and with d<=f<=b<=C. The parameter f may differ
between squares; their orientations are arbitrary. If

    max((C-d)^2, (C-b)^2+(b-d)^2) < 1,

then the family contains at most one square with pairwise disjoint interiors.

Proof. For two centres, put t=(f1+f2)/2. The two coordinate differences
have absolute values at most C-t and t-d. Hence their squared distance is
at most Q(t)=(C-t)^2+(t-d)^2. This is a convex quadratic, so its maximum
on [d,b] occurs at an endpoint and is strictly below one by hypothesis.
Both unit squares contain their open radius-1/2 centre disks. Those disks
overlap when the centres have distance less than one, a contradiction.
This proof retains the same averaged parameter in both coordinate bounds;
maximizing the coordinates independently would lose that information.

## Exact SI4 application

Use the admitted C14-FOUND and C14-MOVING-INTERFACE, exactly three tilts above
1/64, L<=11689/2500 and canonical moving pattern si=4. Consider the unsigned
typed cell h=(0,e11,1,e12). Put

    s=3937/4000, d=3693/5000, gamma=1689/2500,
    e=172481/64000, C=e-s=109489/64000.

For a square of either sign and any allowed unsigned tilt theta, define
w=cos(theta)+sin(theta) and f=w-gamma(w^2-1). Here 1<=w<=sqrt(2).
Since 1-2gamma*w<0 on this interval, f<=f(1)=1. In fact f>0, but no
separate positive lower estimate is needed below.

The same admitted central-section and label bounds used by the kernels give

    s+f/2 <= x <= e-f/2,
    2s+d-f/2 <= y <= 2s+f/2.

The first upper bound uses containment in the SI4 x-component ending at e;
the first lower bound uses the e11 label. The e12 label supplies both y
bounds. Thus f>=d whenever this centre domain is nonempty. These are precisely
the lemma's rectangles, with

    x0=(s+e)/2, y0=2s+d/2, b=1<C.

Exact endpoint calculation yields

    Q(d) = 96778854649/102400000000,
    Q(1) = 58728215929/102400000000,
    1-max(Q(d),Q(1)) = 5621145351/102400000000 > 0.

Therefore at most one of the three exceptional squares can have unsigned
cell h, regardless of signs and angles. No single-angle F-domain,
certificate partition, pair tree or relation between the square frames is
used by this author argument. Boundaries and contacts remain allowed; the
strict rational distance margin supplies the contradiction.

## Size of the consequence

In the existing 2600 signed SI4 multiset targets, exactly 70 contain this
unsigned cell at least twice. If independently admitted, this rule covers
those targets directly. Keeping every other assignment unchanged removes
only three distinct direct certificate jobs from the current sufficient
ledger: the hh signs mm, mp and pp. All 24 partial-single inputs are retained
conservatively for the other jobs. The dependency count would decrease from
222 to 219. This is a modest, exact simplification, not a large computational
gain or an exclusion of the complete SI4 pattern.

The remaining 2530 targets are untouched by this rule. No conclusion about
k>=4, k=7 or the unrestricted bound follows. The generic lemma may guide
other label-domain tests, but no wider application is claimed or authorized
as a scan here. Non-author audit must check especially the common rectangle
centres, the two e-label implications, f<=1, and both endpoint inequalities.
