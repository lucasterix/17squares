"""Forced-overlap test for two unit squares given by classes (exact rational version).

Square i: centre in box B_i = [x0,x1]x[y0,y1], orientation theta_i with tan(|theta_i|/2) in
[ta_i, tb_i] and sign in signs_i (theta in (-45,45] deg; the square is invariant under 90 deg).
Two closed unit squares have disjoint interiors iff some edge normal n of one of them
separates them: |d.n| >= h_1(n) + h_2(n) with d the centre difference and h_i(n) the support
half-width, h_i(n) = (|cos(phi - theta_i)| + |sin(phi - theta_i)|)/2 for n = (cos phi, sin phi).
For phi = theta_1 (+90) the own half-width is 1/2.  We bound, for each of the two axis families
(normals of square 1, normals of square 2), sup(|d.n| - 1/2 - h_other) over the whole parameter
box by independent interval bounds (a relaxation, hence sound for the claim).  If the bound is
< 0 for both families, every choice of parameters gives overlapping interiors: the two squares
cannot both be present.  All arithmetic is exact (Fractions); trigonometric values enter only
through the rational half-angle parametrisation cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2), which
is monotone on [0, 45 deg] (t in [0, tan(pi/8)] subset [0, THI])."""
from fractions import Fraction as F


def cs(t):
    t = F(t); d = 1 + t * t
    return (1 - t * t) / d, 2 * t / d


def angle_boxes(ta, tb, signs):
    """list of (cos range, sin range) for theta in the class (per sign), exact boxes."""
    ca, sa = cs(ta); cb, sb = cs(tb)          # theta in [a, b] within [0, 45]: cos decreasing, sin increasing
    out = []
    for sg in signs:
        if sg > 0:
            out.append(((cb, ca), (sa, sb)))
        else:
            out.append(((cb, ca), (-sb, -sa)))
    return out


def imul(a, b):
    ps = [a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]]
    return (min(ps), max(ps))


def iadd(a, b):
    return (a[0] + b[0], a[1] + b[1])


def ineg(a):
    return (-a[1], -a[0])


def iabs_hi(a):
    return max(abs(a[0]), abs(a[1]))


def iabs_lo(a):
    if a[0] <= 0 <= a[1]:
        return F(0)
    return min(abs(a[0]), abs(a[1]))


def family_sup(dx, dy, ang1, ang2):
    """sup over params of |d.n| - 1/2 - h2(n) for n an edge normal of square 1 (both normals)."""
    best = None
    for (c1, s1) in ang1:
        for (c2, s2) in ang2:
            for (nc, ns) in ((c1, s1), (ineg(s1), c1)):          # phi = theta1 and theta1 + 90
                dn = iadd(imul(dx, nc), imul(dy, ns))
                # psi = phi - theta2: cos psi = nc c2 + ns s2, sin psi = ns c2 - nc s2
                cp = iadd(imul(nc, c2), imul(ns, s2))
                sp = iadd(imul(ns, c2), ineg(imul(nc, s2)))
                h2lo = (iabs_lo(cp) + iabs_lo(sp)) / 2
                h2lo = max(h2lo, F(1, 2))                            # |cos|+|sin| >= 1 always
                v = iabs_hi(dn) - F(1, 2) - h2lo
                best = v if best is None else max(best, v)
    return best


def forced_overlap(box1, ta1, tb1, signs1, box2, ta2, tb2, signs2):
    x0, x1, y0, y1 = (F(v) for v in box1)
    u0, u1, v0, v1 = (F(v) for v in box2)
    dx = (u0 - x1, u1 - x0); dy = (v0 - y1, v1 - y0)
    a1 = angle_boxes(ta1, tb1, signs1); a2 = angle_boxes(ta2, tb2, signs2)
    f1 = family_sup(dx, dy, a1, a2)
    if f1 >= 0:
        return False, f1
    f2 = family_sup(ineg(dx), ineg(dy), a2, a1)
    return f2 < 0, max(f1, f2)


def float_forced_overlap(fb1, t1, fb2, t2, signs1, signs2):
    """fast float pre-test (same bound in floats with a small safety margin)."""
    import math
    def fcs(t):
        d = 1 + t * t
        return (1 - t * t) / d, 2 * t / d
    def ab(ta, tb, signs):
        ca, sa = fcs(ta); cb, sb = fcs(tb)
        return [((cb, ca), (sa, sb)) if sg > 0 else ((cb, ca), (-sb, -sa)) for sg in signs]
    def fm(a, b):
        ps = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1]); return (min(ps), max(ps))
    def fa(a, b):
        return (a[0] + b[0], a[1] + b[1])
    def fn(a):
        return (-a[1], -a[0])
    def hi(a):
        return max(abs(a[0]), abs(a[1]))
    def lo(a):
        return 0.0 if a[0] <= 0 <= a[1] else min(abs(a[0]), abs(a[1]))
    def fam(dx, dy, A1, A2):
        best = -1e9
        for (c1, s1) in A1:
            for (c2, s2) in A2:
                for (nc, ns) in ((c1, s1), (fn(s1), c1)):
                    dn = fa(fm(dx, nc), fm(dy, ns))
                    cp = fa(fm(nc, c2), fm(ns, c2 if False else s2))
                    sp = fa(fm(ns, c2), fn(fm(nc, s2)))
                    h2 = max((lo(cp) + lo(sp)) / 2, 0.5)
                    best = max(best, hi(dn) - 0.5 - h2)
        return best
    dx = (fb2[0] - fb1[1], fb2[1] - fb1[0]); dy = (fb2[2] - fb1[3], fb2[3] - fb1[2])
    A1 = ab(t1[0], t1[1], signs1); A2 = ab(t2[0], t2[1], signs2)
    f1 = fam(dx, dy, A1, A2)
    if f1 >= -1e-9:
        return False
    f2 = fam(fn(dx), fn(dy), A2, A1)
    return f2 < -1e-9
