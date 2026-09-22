"""Independent exact kernel of the adversary `dtl-audit-adv` (written from scratch;
does NOT import or copy dtl-audit's dtl_exact.py).

All decisions are exact: fractions.Fraction, int, or the field Q(sqrt2) with an exact
sign test (a + b sqrt2 has the sign decided by comparing a^2 with 2 b^2).

Geometry is done by brute force from half-planes, not from the chord formula:
  * a line  { x : <x,u> = c }  with a RATIONAL unit normal u (Pythagorean angle);
  * its OPEN chord in a convex polygon P = { x : <x,n_e> <= d_e } is the set of s with
    c<u,n_e> + s<u_perp,n_e> < d_e for all e (strict: interior), an open interval.
"""
from fractions import Fraction as Fr
from math import floor, ceil, isqrt


# ------------------------------------------------------------------ Q(sqrt 2)
class Q2:
    """a + b*sqrt(2), a, b rational."""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = Fr(a)
        self.b = Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)
    __radd__ = __add__

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q2(o) - self

    def __mul__(self, o):
        if isinstance(o, Q2):
            return Q2(self.a * o.a + 2 * self.b * o.b, self.a * o.b + self.b * o.a)
        o = Fr(o)
        return Q2(self.a * o, self.b * o)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = Fr(o)                       # division by rationals only
        return Q2(self.a / o, self.b / o)

    def sign(self):
        a, b = self.a, self.b
        if a >= 0 and b >= 0:
            return 0 if (a == 0 and b == 0) else 1
        if a <= 0 and b <= 0:
            return -1
        # opposite signs: compare a^2 with 2 b^2 (never equal unless both 0)
        if a > 0:
            return 1 if a * a > 2 * b * b else -1
        return 1 if 2 * b * b > a * a else -1

    def __lt__(self, o): return (self - o).sign() < 0
    def __le__(self, o): return (self - o).sign() <= 0
    def __gt__(self, o): return (self - o).sign() > 0
    def __ge__(self, o): return (self - o).sign() >= 0
    def __eq__(self, o): return (self - o).sign() == 0
    def __hash__(self): return hash((self.a, self.b))

    def approx(self):
        return float(self.a) + float(self.b) * 1.4142135623730951   # printing only

    def floor(self):
        r = Fr(isqrt(2 * 10 ** 40), 10 ** 20)          # r <= sqrt2 < r + 1e-20
        n = floor(self.a + self.b * r)
        while (self - n).sign() < 0:
            n -= 1
        while (self - (n + 1)).sign() >= 0:
            n += 1
        return n

    def ceil(self):
        return -((-self).floor())

    def __repr__(self):
        return f"({self.a} + {self.b}*sqrt2 ~ {self.approx():.12f})"


def sqrt2_bracket(q=10 ** 30):
    r = isqrt(2 * q * q)
    lo, hi = Fr(r, q), Fr(r + 1, q)
    assert lo * lo <= 2 < hi * hi
    return lo, hi


# ------------------------------------------------------------------ angles
def pyth(tau):
    """(cos, sin) of 2*atan(tau), exact rationals."""
    tau = Fr(tau)
    d = 1 + tau * tau
    return ((1 - tau * tau) / d, 2 * tau / d)


def rot_mul(p, q):
    """(cos, sin) of the sum of two angles."""
    return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])


def rot_neg(p):
    return (p[0], -p[1])


# ------------------------------------------------------------------ polygons
def square_halfplanes(center, cs):
    """Q = center + R_theta [-1/2,1/2]^2 as 4 half-planes <x,n> <= d."""
    c, s = cs
    x0, y0 = center
    out = []
    for n in ((c, s), (-s, c)):
        p = n[0] * x0 + n[1] * y0
        out.append((n, p + Fr(1, 2)))
        out.append(((-n[0], -n[1]), -p + Fr(1, 2)))
    return out


def square_vertices(center, cs):
    c, s = cs
    x0, y0 = center
    e1, e2 = (c, s), (-s, c)
    return [(x0 + sx * e1[0] / 2 + sy * e2[0] / 2, y0 + sx * e1[1] / 2 + sy * e2[1] / 2)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def box_halfplanes(L):
    L = Fr(L)
    return [((Fr(-1), Fr(0)), Fr(0)), ((Fr(1), Fr(0)), L),
            ((Fr(0), Fr(-1)), Fr(0)), ((Fr(0), Fr(1)), L)]


def open_chord(hps, u, c):
    """Length of { x : <x,u> = c } /\\ int P for P given by half-planes; u rational unit."""
    ux, uy = u
    assert ux * ux + uy * uy == 1
    px, py = -uy, ux
    lo, hi = None, None
    for (nx, ny), d in hps:
        a = px * nx + py * ny            # coefficient of s
        b = d - c * (ux * nx + uy * ny)  # need a s < b
        if a == 0:
            if b <= 0:
                return Fr(0)
            continue
        v = b / a
        if a > 0:
            hi = v if hi is None or v < hi else hi
        else:
            lo = v if lo is None or v > lo else lo
    assert lo is not None and hi is not None
    return max(Fr(0), hi - lo)


def support_min(verts, u):
    return min(u[0] * x + u[1] * y for x, y in verts)


# ------------------------------------------------------------------ SAT (exact)
def squares_interiors_disjoint(A, B):
    """A, B = (center, cs).  Interiors of two squares are disjoint iff some edge
    normal of A or B gives projections with disjoint interiors (convex polygons)."""
    va, vb = square_vertices(*A), square_vertices(*B)
    for cs in (A[1], B[1]):
        for n in (cs, (-cs[1], cs[0])):
            pa = [n[0] * x + n[1] * y for x, y in va]
            pb = [n[0] * x + n[1] * y for x, y in vb]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return True
    return False


def square_in_box(A, L):
    return all(0 <= x <= L and 0 <= y <= L for x, y in square_vertices(*A))


def check_packing(squares, L):
    """Exact admissibility: containment + pairwise interior disjointness."""
    for A in squares:
        assert A[1][0] ** 2 + A[1][1] ** 2 == 1, "non-exact rotation"
        if not square_in_box(A, L):
            return False, "containment"
    for i in range(len(squares)):
        for j in range(i + 1, len(squares)):
            if not squares_interiors_disjoint(squares[i], squares[j]):
                return False, f"overlap {i} {j}"
    return True, "ok"
