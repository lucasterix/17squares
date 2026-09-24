"""xa_geom.py -- independent exact geometry for the xaudit of worker `interaction` (run 20260924-08).

Auditor's own code (non-author).  Standard library, fractions.Fraction only.  Nothing is imported from the
audited worker's files.  Conventions re-derived from the problem statement and from the C14X verifier
(`c14x_verify.tilt`): a square with half-angle tangent m = tan(t/2) and sign g has
    c = (1-m^2)/(1+m^2),  a = 2m/(1+m^2),  frame u = (c, g a),  v = (-g a, c),
    Q = z + {al u + be v : |al|, |be| <= 1/2}      (rotation by g*t, closed square).
A chord is the OPEN set  line  cap  int Q.

Two chord routines of different construction:
  chord_hp   : lower/upper envelopes of the four half-planes (max of lower bounds, min of upper bounds);
  chord_edge : intersection of the line with the four closed edges, open segment between the extremes,
               empty unless the line passes strictly between the extreme vertex coordinates.
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S                      # 3693/5000
GAM = V - 4                        # 1689/2500
IOTA = (1 - S) / 2                 # 63/8000
SIG0 = 1 - D / 64
EPS = Fr(1, 64)
HALF = Fr(1, 2)

assert D == Fr(3693, 5000) and GAM == Fr(1689, 2500)


class Square:
    __slots__ = ("x", "y", "c", "a", "name")

    def __init__(self, x, y, c, a, name=""):
        self.x, self.y, self.c, self.a = Fr(x), Fr(y), Fr(c), Fr(a)
        if self.c * self.c + self.a * self.a != 1:
            raise ValueError("rotation data not exactly orthonormal")
        self.name = name

    @classmethod
    def from_half_tan(cls, x, y, m, g, name=""):
        m = Fr(m)
        den = 1 + m * m
        return cls(x, y, (1 - m * m) / den, g * 2 * m / den, name)

    def u(self):
        return (self.c, self.a)

    def v(self):
        return (-self.a, self.c)

    def corners(self):
        u, v = self.u(), self.v()
        out = []
        for al, be in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)):
            out.append((self.x + al * u[0] + be * v[0], self.y + al * u[1] + be * v[1]))
        return out

    def width(self):
        return abs(self.c) + abs(self.a)


def _halfplanes(q):
    """The four closed half-planes n . (P - z) <= 1/2 with n in {u, -u, v, -v}."""
    u, v = q.u(), q.v()
    return [u, (-u[0], -u[1]), v, (-v[0], -v[1])]


def chord_hp(q, axis, t):
    """Open chord of int q on the line {x = t} (axis 'v', returns a y-interval) or {y = t} (axis 'h',
    returns an x-interval); None if empty.  Envelope method."""
    t = Fr(t)
    lo, hi = None, None
    for n in _halfplanes(q):
        # constraint: n0 (X - x) + n1 (Y - y) < 1/2 for the open interior
        if axis == 'v':
            fixed, var, k, base = n[0] * (t - q.x), n[1], None, q.y
        else:
            fixed, var, k, base = n[1] * (t - q.y), n[0], None, q.x
        rhs = HALF - fixed               # var * W < rhs, W = free coordinate - base
        if var == 0:
            if rhs <= 0:
                return None
            continue
        bound = rhs / var + base
        if var > 0:                      # W < rhs/var  -> upper bound
            hi = bound if hi is None or bound < hi else hi
        else:                            # W > rhs/var  -> lower bound
            lo = bound if lo is None or bound > lo else lo
    if lo is None or hi is None or lo >= hi:
        return None
    return (lo, hi)


def chord_edge(q, axis, t):
    """Independent edge-intersection routine (closed edges), same output convention."""
    t = Fr(t)
    P = q.corners()
    i0, i1 = (0, 1) if axis == 'v' else (1, 0)
    coords = [p[i0] for p in P]
    if not (min(coords) < t < max(coords)):
        return None
    vals = []
    for j in range(4):
        A, B = P[j], P[(j + 1) % 4]
        a0, b0 = A[i0], B[i0]
        if (a0 - t) * (b0 - t) > 0:
            continue
        if a0 == b0:
            continue                     # edge parallel to the line: cannot happen strictly inside
        lam = (t - a0) / (b0 - a0)
        vals.append(A[i1] + lam * (B[i1] - A[i1]))
    lo, hi = min(vals), max(vals)
    if lo >= hi:
        return None
    return (lo, hi)


def chord(q, axis, t):
    a = chord_hp(q, axis, t)
    b = chord_edge(q, axis, t)
    if a != b:
        raise AssertionError(("chord routines disagree", q.name, axis, t, a, b))
    return a


def separated(P, Q):
    """Exact separating-axis test for two closed squares; True iff some edge normal of P or Q
    separates them weakly (touching allowed), i.e. the interiors are disjoint."""
    cp, cq = P.corners(), Q.corners()
    for R in (P, Q):
        for n in (R.u(), R.v()):
            a = [n[0] * x + n[1] * y for (x, y) in cp]
            b = [n[0] * x + n[1] * y for (x, y) in cq]
            if max(a) <= min(b) or max(b) <= min(a):
                return True
    return False


def inside_container(q, L=V):
    return all(0 <= x <= L and 0 <= y <= L for (x, y) in q.corners())


def axis_square(cx, cy, side, name=""):
    """Closed axis-parallel square of given side (for cores): returned as (x0, x1, y0, y1)."""
    h = Fr(side) / 2
    return (Fr(cx) - h, Fr(cx) + h, Fr(cy) - h, Fr(cy) + h)


def separated_from_axis_box(P, box):
    """Exact SAT between the closed square P and a closed axis-parallel box (x0,x1,y0,y1); True iff the
    interiors are disjoint (touching allowed).  Normals: the box axes and P's edge normals."""
    x0, x1, y0, y1 = box
    bc = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    cp = P.corners()
    for n in ((Fr(1), Fr(0)), (Fr(0), Fr(1)), P.u(), P.v()):
        a = [n[0] * x + n[1] * y for (x, y) in cp]
        b = [n[0] * x + n[1] * y for (x, y) in bc]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False
