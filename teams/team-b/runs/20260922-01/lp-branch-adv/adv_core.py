"""Adversary's independent exact core (lp-branch-adv, round 20260922-01).

Written from scratch; does NOT import the producer's exact_core.py.
All decisions use fractions.Fraction.  Floats appear only in labelled
discovery/printing helpers.

Conventions (PROBLEM.tex): Q = [-1/2,1/2]^2, square = a + R(theta) Q,
closed squares, boundary contact allowed, interiors must be disjoint.
A rotation is given by an exact rational pair (c, s) with c^2 + s^2 = 1.
"""
from fractions import Fraction as F

V = F(11689, 2500)


def rot_from_t(t):
    """(cos theta, sin theta) for t = tan(theta/2) rational (exact)."""
    t = F(t)
    den = 1 + t * t
    return ((1 - t * t) / den, (2 * t) / den)


def is_rotation(c, s):
    return c * c + s * s == 1


def square_vertices(a, c, s):
    """Vertices of a + R Q in counter-clockwise order."""
    h = F(1, 2)
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]   # ccw for the unit square
    return [(a[0] + c * u - s * v, a[1] + s * u + c * v) for (u, v) in corners]


def inside_box(a, c, s, L):
    """Containment in [0,L]^2 decided from the four exact vertices."""
    for (x, y) in square_vertices(a, c, s):
        if x < 0 or x > L or y < 0 or y > L:
            return False
    return True


def shoelace2(poly):
    """Twice the signed area."""
    n = len(poly)
    tot = F(0)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        tot += x1 * y2 - x2 * y1
    return tot


def clip_halfplane(poly, A, B):
    """Part of convex polygon poly on the closed left side of line A->B."""
    res = []
    n = len(poly)
    if n == 0:
        return res
    def f(P):
        return (B[0] - A[0]) * (P[1] - A[1]) - (B[1] - A[1]) * (P[0] - A[0])
    vals = [f(P) for P in poly]
    for k in range(n):
        P, Qp = poly[k], poly[(k + 1) % n]
        fp, fq = vals[k], vals[(k + 1) % n]
        if fp >= 0:
            res.append(P)
        if fp * fq < 0:
            lam = fp / (fp - fq)
            res.append((P[0] + lam * (Qp[0] - P[0]), P[1] + lam * (Qp[1] - P[1])))
    return res


def overlap_area2(P, Q):
    """Twice the exact area of the intersection of two convex ccw polygons."""
    R = list(P)
    m = len(Q)
    for k in range(m):
        R = clip_halfplane(R, Q[k], Q[(k + 1) % m])
        if len(R) < 3:
            return F(0)
    return shoelace2(R)


def interiors_meet(a1, c1, s1, a2, c2, s2):
    """Exact: interiors of two closed unit squares intersect iff the
    intersection (a convex set) has positive area."""
    P = square_vertices(a1, c1, s1)
    Q = square_vertices(a2, c2, s2)
    assert shoelace2(P) > 0 and shoelace2(Q) > 0
    return overlap_area2(P, Q) > 0


def support(u, c, s):
    """h(u) of R(c,s) Q:  (|<u,e1>| + |<u,e2>|)/2 with e1=(c,s), e2=(-s,c)."""
    return (abs(u[0] * c + u[1] * s) + abs(-u[0] * s + u[1] * c)) / 2


def common_tau(c1, s1, c2, s2):
    cd = c1 * c2 + s1 * s2
    sd = c1 * s2 - s1 * c2
    return (1 + abs(cd) + abs(sd)) / 2


def branch_list(c1, s1, c2, s2):
    """The 8 signed normals sigma * e_k(theta_o)."""
    out = []
    for (c, s, o) in ((c1, s1, 1), (c2, s2, 2)):
        for k, n in ((1, (c, s)), (2, (-s, c))):
            for sg in (1, -1):
                out.append(((o, k, sg), (sg * n[0], sg * n[1])))
    return out


def sat_branches(a1, c1, s1, a2, c2, s2, check_step0=True):
    """Satisfied branches: sigma<n, a2-a1> >= h_1(n)+h_2(n), where h is computed
    from the general support formula; if check_step0, assert h_1+h_2 equals the
    common tau (Step 0 of the producer's theorem) for each normal."""
    d = (a2[0] - a1[0], a2[1] - a1[1])
    T = common_tau(c1, s1, c2, s2)
    sat = []
    for lab, n in branch_list(c1, s1, c2, s2):
        thr = support(n, c1, s1) + support(n, c2, s2)
        if check_step0:
            assert thr == T, "Step 0 failure"
        if n[0] * d[0] + n[1] * d[1] >= thr:
            sat.append(lab)
    return sat


def w_cs(c, s):
    return abs(c) + abs(s)


def fl(x):
    """float for printing only (discovery / display)."""
    return float(x)
