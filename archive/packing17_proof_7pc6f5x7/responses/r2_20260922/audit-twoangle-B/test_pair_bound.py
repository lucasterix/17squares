"""Exact adversarial test of item (2): SAT-disjoint interiors  ==>  ||z1-z2||_inf >= p12.
Random rational rotations (Pythagorean), random rational centres pushed to near/at contact.
Every arithmetic decision is a Fraction comparison. Also tests the claimed tight case."""
import random
from fractions import Fraction as F
from sat_exact import *

random.seed(20260922)
rots = pyth_rotations(30)
rots = [r for r in rots if r[0] > 0 and r[1] >= 0]   # first quadrant representatives suffice (tilt/w invariant)
print("rotations:", len(rots))

def rand_frac(lo, hi, den=1000):
    return F(random.randint(int(lo*den), int(hi*den)), den)

viol = 0; tested = 0; touching = 0; min_ratio = None
for trial in range(20000):
    r1 = random.choice(rots); r2 = random.choice(rots)
    Q1 = mk(0, 0, r1[0], r1[1])
    # random direction for the displacement, then scale it to exact contact along the best axis
    dx, dy = rand_frac(-2, 2), rand_frac(-2, 2)
    if dx == 0 and dy == 0:
        continue
    Q2 = mk(dx, dy, r2[0], r2[1])
    # scale factor lambda>0 so that Q2 at lambda*(dx,dy) is exactly touching: max over axes of gap = 0
    # gap_n(lambda) = lambda*|n.d| - h1 - h2 ; touching when lambda = min over axes n with n.d != 0 of (h1+h2)/|n.d|... careful:
    # we need the LARGEST lambda such that ... no: separation holds iff exists n with lambda|n.d| >= h1+h2, i.e. lambda >= min_n (h1+h2)/|n.d|.
    lam = None
    for n in normals(Q1) + normals(Q2):
        nd = abs(n[0]*dx + n[1]*dy)
        if nd == 0:
            continue
        cand = (halfwidth(Q1, n) + halfwidth(Q2, n)) / nd
        lam = cand if lam is None else min(lam, cand)
    for scale in (lam, lam*F(1001,1000), lam*F(999,1000)):
        Q2 = mk(scale*dx, scale*dy, r2[0], r2[1])
        ok, ax = disjoint_interiors(Q1, Q2)
        if not ok:
            continue
        tested += 1
        if scale == lam:
            touching += 1
        inf = max(abs(Q2[0]-Q1[0]), abs(Q2[1]-Q1[1]))
        p = p12(Q1, Q2)
        ratio = inf / p
        if min_ratio is None or ratio < min_ratio:
            min_ratio = ratio
        if inf < p:
            viol += 1
            print("VIOLATION", Q1, Q2, inf, p)
print("tested disjoint pairs:", tested, " of which exactly touching:", touching)
print("violations of ||dz||_inf >= p12:", viol)
print("minimum ratio ||dz||_inf / p12 observed:", min_ratio, float(min_ratio))

# The tight case: same rotation (c,s) with c,s>0, displacement t*(1,1) with t*w = 1 -> touching along u, and ||dz||_inf = t = 1/w = p12.
c, s = F(3,5), F(4,5)   # w = 7/5
Q1 = mk(0, 0, c, s); t = 1/(c+s); Q2 = mk(t, t, c, s)
ok, ax = disjoint_interiors(Q1, Q2)
print("tight case: disjoint", ok, "axis", ax, " ||dz||_inf =", t, " p12 =", p12(Q1, Q2), " equal:", t == p12(Q1, Q2))
Q2b = mk(t*F(999,1000), t*F(999,1000), c, s)
print("tight case shrunk by 0.1%: disjoint", disjoint_interiors(Q1, Q2b)[0])
print("DONE 20000/20000 trials")
