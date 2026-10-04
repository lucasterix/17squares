"""Exact (Fraction) geometry kernel for the adversarial audit of TEAM-B-R01-VOIDBUDGET.

Written independently by struct-void-adv; does NOT import the producer's vb_geom.py.
All decisions are exact rational arithmetic.  Squares are given by centre and a
rational rotation (c, s) with c^2 + s^2 = 1 (checked).
"""
from fractions import Fraction as F


def rot_from_half_tan(u):
    """Rational rotation (cos, sin) of angle 2*atan(u)."""
    u = F(u)
    d = 1 + u * u
    return (1 - u * u) / d, 2 * u / d


def square(cx, cy, c, s):
    """Closed unit square, vertices counter-clockwise."""
    cx, cy, c, s = F(cx), F(cy), F(c), F(s)
    assert c * c + s * s == 1, "rotation not exact"
    ux, uy = c / 2, s / 2
    vx, vy = -s / 2, c / 2
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy),
            (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def tilt_SC(c, s):
    """(sin t, cos t) of the tilt t = dist(theta, (pi/2)Z)."""
    a, b = abs(F(c)), abs(F(s))
    return (min(a, b), max(a, b))


def area(P):
    n = len(P)
    if n < 3:
        return F(0)
    a = F(0)
    for i in range(n):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def ccw(P):
    n = len(P)
    a = F(0)
    for i in range(n):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return P if a > 0 else list(reversed(P))


def clip_halfplane(P, a, b, c0):
    """Keep {a x + b y <= c0}."""
    out = []
    n = len(P)
    for i in range(n):
        p = P[i]
        q = P[(i + 1) % n]
        fp = a * p[0] + b * p[1] - c0
        fq = a * q[0] + b * q[1] - c0
        if fp <= 0:
            out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    # remove consecutive duplicates
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def clip_convex(P, Q):
    """P intersect Q, Q convex (any orientation)."""
    if len(Q) < 3 or len(P) < 3 or area(Q) == 0:
        return []
    Q = ccw(Q)
    R = list(P)
    n = len(Q)
    for i in range(n):
        if len(R) == 0:
            return []
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % n]
        # interior on the left of edge: cross(q2-q1, p-q1) >= 0
        # -(y2-y1)*(x-x1) + (x2-x1)*(y-y1) >= 0  <=>  (y2-y1) x - (x2-x1) y <= (y2-y1) x1 - (x2-x1) y1
        a = y2 - y1
        b = -(x2 - x1)
        c0 = a * x1 + b * y1
        R = clip_halfplane(R, a, b, c0)
    return R


def inter_area(P, Q):
    return area(clip_convex(P, Q))


def _axes(P):
    n = len(P)
    for i in range(n):
        x1, y1 = P[i]
        x2, y2 = P[(i + 1) % n]
        yield (y2 - y1, -(x2 - x1))


def interiors_disjoint(P, Q):
    """Exact SAT for convex polygons with nonempty interior."""
    for ax in list(_axes(P)) + list(_axes(Q)):
        pa = [ax[0] * x + ax[1] * y for x, y in P]
        qa = [ax[0] * x + ax[1] * y for x, y in Q]
        if max(pa) <= min(qa) or max(qa) <= min(pa):
            return True
    return False


def meets_interior(P, Q):
    """True iff int P meets int Q (both convex, nonempty interior)."""
    return not interiors_disjoint(P, Q)


def inside(P, poly):
    """Closed containment of point P in convex polygon."""
    Q = ccw(poly)
    n = len(Q)
    for i in range(n):
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % n]
        if (x2 - x1) * (P[1] - y1) - (y2 - y1) * (P[0] - x1) < 0:
            return False
    return True


def chord(P, h):
    """x-interval of convex polygon P on the line y = h, or None."""
    xs = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if y1 == h:
            xs.append(x1)
        if (y1 < h < y2) or (y2 < h < y1):
            xs.append(x1 + (h - y1) * (x2 - x1) / (y2 - y1))
    if not xs:
        return None
    return (min(xs), max(xs))


def rot_dir(d, p, q, sign):
    """Rotate vector d by angle with tan = p/q (q>0), ccw if sign>0 else cw; scaled by q."""
    x, y = d
    if sign > 0:
        return (q * x - p * y, p * x + q * y)
    return (q * x + p * y, -p * x + q * y)


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def line_inter(A, dA, B, dB):
    den = cross(dA, dB)
    assert den != 0
    lam = cross((B[0] - A[0], B[1] - A[1]), dB) / den
    return (A[0] + lam * dA[0], A[1] + lam * dA[1])


def corner_triangle(X, i):
    """Delta(X, e) for edge e = (X[i], X[i+1]) of the ccw square X (standard frame).
    Returns (A, B, O)."""
    A = X[i]
    B = X[(i + 1) % 4]
    for O in ((A[0], B[1]), (B[0], A[1])):
        if cross((B[0] - A[0], B[1] - A[1]), (O[0] - A[0], O[1] - A[1])) < 0:
            return (A, B, O)
    raise ValueError("axis-parallel edge")


def shrunk_triangle(A, B, O, p=1, q=64):
    """Delta^-: base angles of triangle ABO (right angle at O) reduced by tau, tan tau = p/q."""
    dA = (O[0] - A[0], O[1] - A[1])
    AB = (B[0] - A[0], B[1] - A[1])
    sA = 1 if cross(dA, AB) > 0 else -1
    dA2 = rot_dir(dA, F(p), F(q), sA)
    dB = (O[0] - B[0], O[1] - B[1])
    BA = (A[0] - B[0], A[1] - B[1])
    sB = 1 if cross(dB, BA) > 0 else -1
    dB2 = rot_dir(dB, F(p), F(q), sB)
    apex = line_inter(A, dA2, B, dB2)
    return (A, B, apex)


def frame_triangle(A, B, X_center, c, s):
    """Right triangle on hypotenuse AB with legs parallel to the frame (c,s),(-s,c), on the
    side of AB opposite to X_center.  Returns (A, B, O) or None if a leg would be parallel to AB."""
    u = (c, s)
    v = (-s, c)
    AB = (B[0] - A[0], B[1] - A[1])
    if cross(u, AB) == 0 or cross(v, AB) == 0:
        return None
    sideX = cross(AB, (X_center[0] - A[0], X_center[1] - A[1]))
    for d1, d2 in ((u, v), (v, u)):
        O = line_inter(A, d1, B, d2)
        so = cross(AB, (O[0] - A[0], O[1] - A[1]))
        if so * sideX < 0:
            return (A, B, O)
    return None
