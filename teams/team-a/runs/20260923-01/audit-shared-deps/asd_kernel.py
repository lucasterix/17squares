"""Exact kernel for the shared-dependency audit (worker audit-shared-deps).

Own code; imports nothing from any producer.  All decisions use fractions.Fraction.
Squares: Q = z + R_theta [-1/2,1/2]^2 with a rational frame (c, a) = (cos theta, sin theta),
c^2 + a^2 = 1 (Pythagorean frames), so every vertex and chord endpoint is rational.
"""
from fractions import Fraction as F
from math import isqrt

V = F(11689, 2500)
S = F(3937, 4000)
D_ = V - 4 * S            # d
GAM = V - 4               # gamma
DB = S + D_               # D = s + d
H = S - D_                # h = s - d


def sqrt_bounds(x, digits=12):
    """Rational lo < sqrt(x) < hi (x a positive Fraction, not a perfect square at this precision)."""
    scale = 10 ** digits
    n = isqrt(int(x * scale * scale))
    lo, hi = F(n, scale), F(n + 1, scale)
    assert lo * lo <= x <= hi * hi
    return lo, hi


SQ2_LO, SQ2_HI = sqrt_bounds(F(2), 15)


def frame(m):
    """Pythagorean frame from m = tan(t/2) (rational): returns (c, a) = (cos t, sin t), t in [0, pi/2)."""
    m = F(m)
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def w_of(c, a):
    return abs(c) + abs(a)


def f_of(w, z=GAM):
    """length of the open superlevel set {chord > z} (valid for 0 <= z < 1)."""
    return w - z * (w * w - 1)


class Square:
    """Closed unit square: centre (x, y), frame u = (c, a), v = (-a, c)."""

    def __init__(self, x, y, c, a):
        self.x, self.y, self.c, self.a = F(x), F(y), F(c), F(a)
        assert self.c * self.c + self.a * self.a == 1
        self.u = (self.c, self.a)
        self.v = (-self.a, self.c)

    def vertices(self):
        out = []
        for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            out.append((self.x + (su * self.u[0] + sv * self.v[0]) / 2,
                        self.y + (su * self.u[1] + sv * self.v[1]) / 2))
        return out

    def w(self):
        return w_of(self.c, self.a)

    def contains_open(self, px, py):
        dx, dy = F(px) - self.x, F(py) - self.y
        return abs(self.u[0] * dx + self.u[1] * dy) < F(1, 2) and abs(self.v[0] * dx + self.v[1] * dy) < F(1, 2)

    def contains_closed(self, px, py):
        dx, dy = F(px) - self.x, F(py) - self.y
        return abs(self.u[0] * dx + self.u[1] * dy) <= F(1, 2) and abs(self.v[0] * dx + self.v[1] * dy) <= F(1, 2)

    def _chord(self, t, vertical):
        """open interior chord on the line x = t (vertical) or y = t (horizontal): (lo, hi) or None."""
        lo, hi = None, None
        for n in (self.u, self.v):
            # constraint |n . (p - z)| < 1/2 ; p = (t, y) (vertical) or (x, t) (horizontal)
            if vertical:
                fixed, coef, z0, zf = n[0] * (F(t) - self.x), n[1], self.y, None
            else:
                fixed, coef, z0, zf = n[1] * (F(t) - self.y), n[0], self.x, None
            # -1/2 < fixed + coef*(q - z0) < 1/2
            if coef == 0:
                if not (abs(fixed) < F(1, 2)):
                    return None
                continue
            q1 = z0 + (F(-1, 2) - fixed) / coef
            q2 = z0 + (F(1, 2) - fixed) / coef
            a1, a2 = min(q1, q2), max(q1, q2)
            lo = a1 if lo is None else max(lo, a1)
            hi = a2 if hi is None else min(hi, a2)
        if lo is None:
            raise ValueError("degenerate")
        if lo >= hi:
            return None
        return (lo, hi)

    def vchord(self, x):
        return self._chord(x, True)

    def hchord(self, y):
        return self._chord(y, False)


def clen(ch):
    return F(0) if ch is None else ch[1] - ch[0]


def clip_area_open_rect(sq, x0, x1, y0, y1):
    """Area of sq intersected with the rectangle [x0,x1]x[y0,y1] (exact, Sutherland-Hodgman).
    Area > 0 iff int(sq) meets the open rectangle (both convex with nonempty interior)."""
    poly = sq.vertices()

    def clip(poly, inside, inter):
        out = []
        for i in range(len(poly)):
            P, Q = poly[i], poly[(i + 1) % len(poly)]
            ip, iq = inside(P), inside(Q)
            if ip and iq:
                out.append(Q)
            elif ip and not iq:
                out.append(inter(P, Q))
            elif (not ip) and iq:
                out.append(inter(P, Q))
                out.append(Q)
        return out

    def ix(P, Q, X):
        t = (X - P[0]) / (Q[0] - P[0])
        return (X, P[1] + t * (Q[1] - P[1]))

    def iy(P, Q, Y):
        t = (Y - P[1]) / (Q[1] - P[1])
        return (P[0] + t * (Q[0] - P[0]), Y)

    for inside, inter in ((lambda p: p[0] >= x0, lambda P, Q: ix(P, Q, x0)),
                          (lambda p: p[0] <= x1, lambda P, Q: ix(P, Q, x1)),
                          (lambda p: p[1] >= y0, lambda P, Q: iy(P, Q, y0)),
                          (lambda p: p[1] <= y1, lambda P, Q: iy(P, Q, y1))):
        poly = clip(poly, inside, inter)
        if not poly:
            return F(0), []
    area = F(0)
    for i in range(len(poly)):
        P, Q = poly[i], poly[(i + 1) % len(poly)]
        area += P[0] * Q[1] - Q[0] * P[1]
    return abs(area) / 2, poly


def bands():
    return [(k * S + D_, (k + 1) * S) for k in range(4)]


def windows_B():
    return [(i + GAM, F(i + 1)) for i in range(4)]
