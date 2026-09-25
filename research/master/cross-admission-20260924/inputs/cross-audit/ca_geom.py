"""ca_geom.py -- exact planar geometry for the cross-audit worker (Team A run 20260924-15).

Own code, Python standard library only; every decision uses fractions.Fraction.  No producer, master or
auditor code is imported.  Never run with python -O (assertions are certificates).

Conventions: closed rectangles (squares are rectangles with equal sides), interiors disjoint means the
open sets do not meet, boundary contact is allowed.  A rectangle is (centre p, unit frame u, half-widths
hu along u and hv along Ju), J(x,y) = (-y,x).

Separation is tested by VERTEX PROJECTIONS (not by a support-function formula): for a unit direction n
    gap_n(A,B) = min_{q vertex of B} <n,q> - max_{p vertex of A} <n,p>.
gap_n(A,B) >= 0 means the closed half-planes {<n,.> <= max_A} and {<n,.> >= min_B} separate A and B, so the
interiors are disjoint (sufficient for every n).  For two convex polygons the interiors are disjoint iff
gap_n >= 0 for some n among the directed edge normals of either polygon (separating axis theorem; the
argument is written in REPORT.txt).  sat(A,B) = max over those 8 directed normals of gap_n(A,B).
"""
from fractions import Fraction as Fr

HALF = Fr(1, 2)


def J(v):
    return (-v[1], v[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def neg(v):
    return (-v[0], -v[1])


def sgn(x):
    return (x > 0) - (x < 0)


class Rect:
    __slots__ = ("p", "u", "hu", "hv")

    def __init__(self, p, u, hu, hv):
        self.p = (Fr(p[0]), Fr(p[1]))
        self.u = (Fr(u[0]), Fr(u[1]))
        if self.u[0] * self.u[0] + self.u[1] * self.u[1] != 1:
            raise ValueError("frame is not a unit vector")
        self.hu = Fr(hu)
        self.hv = Fr(hv)

    def verts(self):
        u, v = self.u, J(self.u)
        out = []
        for a in (1, -1):
            for b in (1, -1):
                out.append((self.p[0] + a * self.hu * u[0] + b * self.hv * v[0],
                            self.p[1] + a * self.hu * u[1] + b * self.hv * v[1]))
        return out

    def axes(self):
        return [self.u, J(self.u)]

    def moved(self, dp=(0, 0), u=None):
        return Rect((self.p[0] + dp[0], self.p[1] + dp[1]), self.u if u is None else u, self.hu, self.hv)


def unit_square(p, u):
    return Rect(p, u, HALF, HALF)


def gap(n, A, B):
    """directed gap along n from A to B, by vertex projections."""
    return min(dot(n, q) for q in B.verts()) - max(dot(n, p) for p in A.verts())


def sat(A, B):
    """(best gap, n) over the 8 directed edge normals of A and B."""
    best = None
    for n in A.axes() + B.axes():
        for m in (n, neg(n)):
            g = gap(m, A, B)
            if best is None or g > best[0]:
                best = (g, m)
    return best


def wall_margin(R, L):
    xs = [v[0] for v in R.verts()]
    ys = [v[1] for v in R.verts()]
    return min(min(xs), min(ys), L - max(xs), L - max(ys))


def frame_m(m, sign=1):
    """rational unit frame (cos, sin) of the angle 2*atan(m), times the sign of the sine."""
    m = Fr(m)
    return ((1 - m * m) / (1 + m * m), sign * 2 * m / (1 + m * m))


def interior_chord_vertical(R, t):
    """open chord {y : (t,y) in int R} as (lo, hi) or None; exact (R has unit frame)."""
    lo, hi = None, None
    for n, h in ((R.u, R.hu), (J(R.u), R.hv)):
        # |<n,(t,y)-p>| < h  <=>  -h < n_x (t-px) + n_y (y-py) < h
        base = n[0] * (t - R.p[0])
        if n[1] == 0:
            if not (-h < base < h):
                return None
            continue
        a = (-h - base) / n[1] + R.p[1]
        b = (h - base) / n[1] + R.p[1]
        a, b = min(a, b), max(a, b)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    if lo is None:
        raise ValueError("degenerate")
    return (lo, hi) if lo < hi else None


def interior_chord_horizontal(R, t):
    """open chord {x : (x,t) in int R}."""
    lo, hi = None, None
    for n, h in ((R.u, R.hu), (J(R.u), R.hv)):
        base = n[1] * (t - R.p[1])
        if n[0] == 0:
            if not (-h < base < h):
                return None
            continue
        a = (-h - base) / n[0] + R.p[0]
        b = (h - base) / n[0] + R.p[0]
        a, b = min(a, b), max(a, b)
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    return (lo, hi) if lo < hi else None


def clip_convex(poly, n, c):
    """Sutherland-Hodgman: keep {z : <n,z> <= c} of a convex polygon (list of vertices, exact)."""
    out = []
    k = len(poly)
    for i in range(k):
        P, Q = poly[i], poly[(i + 1) % k]
        fp, fq = dot(n, P) - c, dot(n, Q) - c
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
    return out


def ccw_verts(R):
    u, v = R.u, J(R.u)
    out = []
    for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        out.append((R.p[0] + a * R.hu * u[0] + b * R.hv * v[0], R.p[1] + a * R.hu * u[1] + b * R.hv * v[1]))
    return out


def intersection_polygon(A, B):
    """closed convex polygon A cap B (exact)."""
    poly = ccw_verts(A)
    for n, h in ((B.u, B.hu), (J(B.u), B.hv)):
        for m in (n, neg(n)):
            poly = clip_convex(poly, m, dot(m, B.p) + h)
            if not poly:
                return []
    return poly
