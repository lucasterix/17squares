"""Exact arithmetic in Q[sqrt2] + exact separating-axis test. No floating point anywhere.

Audit a-structural. Used to (1) validate the SAT routine adversarially,
(2) rebuild the REPORT S6 sharpness construction exactly,
(3) exhibit the Lemma 1 counterexample inside that very construction.
"""
from fractions import Fraction as F


class Q2:
    """a + b*sqrt(2) with a,b in Q. Exact."""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = F(a)
        self.b = F(b)

    def __add__(s, o):
        o = q2(o)
        return Q2(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __neg__(s):
        return Q2(-s.a, -s.b)

    def __sub__(s, o):
        return s + (-q2(o))

    def __rsub__(s, o):
        return q2(o) + (-s)

    def __mul__(s, o):
        o = q2(o)
        return Q2(s.a * o.a + 2 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def sign(s):
        """Exact sign of a + b*sqrt2."""
        a, b = s.a, s.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        # opposite signs: compare a^2 with 2 b^2
        d = a * a - 2 * b * b
        if a > 0:      # b < 0 : positive iff a^2 > 2b^2
            return 1 if d > 0 else (0 if d == 0 else -1)
        else:          # a < 0, b > 0 : positive iff 2b^2 > a^2
            return 1 if d < 0 else (0 if d == 0 else -1)

    def __lt__(s, o):
        return (s - q2(o)).sign() < 0

    def __le__(s, o):
        return (s - q2(o)).sign() <= 0

    def __gt__(s, o):
        return (s - q2(o)).sign() > 0

    def __ge__(s, o):
        return (s - q2(o)).sign() >= 0

    def __eq__(s, o):
        return (s - q2(o)).sign() == 0

    def __hash__(s):
        return hash((s.a, s.b))

    def __repr__(s):
        return f"({s.a}+{s.b}r2)"

    def approx(s):
        import decimal
        decimal.getcontext().prec = 40
        r2 = decimal.Decimal(2).sqrt()
        return decimal.Decimal(s.a.numerator) / s.a.denominator + \
            (decimal.Decimal(s.b.numerator) / s.b.denominator) * r2


def q2(x):
    if isinstance(x, Q2):
        return x
    return Q2(F(x), 0)


R2 = Q2(0, 1)          # sqrt2
HALF_R2 = Q2(0, F(1, 2))  # sqrt2/2


def axis_square(x0, y0, side=1):
    """closed axis-parallel square [x0,x0+side] x [y0,y0+side], CCW vertices."""
    x0, y0, side = q2(x0), q2(y0), q2(side)
    return [(x0, y0), (x0 + side, y0), (x0 + side, y0 + side), (x0, y0 + side)]


def diamond(cx, cy, r):
    """|x-cx|+|y-cy| <= r  (a square of side r*sqrt2, tilt 45 deg)."""
    cx, cy, r = q2(cx), q2(cy), q2(r)
    return [(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)]


def edges(P):
    return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]


def normals(P):
    ns = []
    for (p, qq) in edges(P):
        dx, dy = qq[0] - p[0], qq[1] - p[1]
        ns.append((-dy, dx))       # outward/inward irrelevant for SAT
    return ns


def proj(P, n):
    vals = [n[0] * v[0] + n[1] * v[1] for v in P]
    lo = vals[0]
    hi = vals[0]
    for v in vals[1:]:
        if v < lo:
            lo = v
        if v > hi:
            hi = v
    return lo, hi


def interiors_disjoint(P, Q):
    """EXACT. True iff int(P) cap int(Q) = empty, for convex polygons P,Q.
    Uses non-strict separation on edge normals: touching counts as disjoint."""
    for n in normals(P) + normals(Q):
        if n[0] == q2(0) and n[1] == q2(0):
            continue
        aL, aH = proj(P, n)
        bL, bH = proj(Q, n)
        if aH <= bL or bH <= aL:
            return True
    return False


def contained_in_box(P, L):
    L = q2(L)
    for (x, y) in P:
        if not (q2(0) <= x and x <= L and q2(0) <= y and y <= L):
            return False
    return True


def hchord_closed(P, h):
    """Exact length of P cap {y = h} for a convex polygon P (closed chord)."""
    h = q2(h)
    xs = []
    n = len(P)
    for i in range(n):
        (x1, y1) = P[i]
        (x2, y2) = P[(i + 1) % n]
        if y1 == y2:
            if y1 == h:
                xs.append(x1)
                xs.append(x2)
            continue
        if (y1 <= h and h <= y2) or (y2 <= h and h <= y1):
            t_num = h - y1
            t_den = y2 - y1
            # x = x1 + (h-y1)/(y2-y1) * (x2-x1); do it exactly by solving in Q2
            # need division in Q[sqrt2]: (a+b r2)/(c+d r2) = (a+b r2)(c-d r2)/(c^2-2d^2)
            c, d = t_den.a, t_den.b
            den = c * c - 2 * d * d
            assert den != 0
            inv = Q2(c / den, -d / den)
            t = t_num * inv
            xs.append(x1 + t * (x2 - x1))
    if not xs:
        return q2(0)
    lo = hi = xs[0]
    for v in xs[1:]:
        if v < lo:
            lo = v
        if v > hi:
            hi = v
    return hi - lo
