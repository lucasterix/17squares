"""Own exact kernel for the TKPG/TA1 audit (worker chain-audit-tkpg-ta1).

Written from scratch for this audit; imports nothing from any producer.
All decisions use fractions.Fraction or exact integers.  Enclosures are
rigorous: every function returning (lo, hi) guarantees lo <= true <= hi,
with the direction argued in the docstring.
"""
from fractions import Fraction as F
from math import isqrt

# ---------------------------------------------------------------- constants
V = F(11689, 2500)          # official container side
S = F(3937, 4000)           # core side s
D_ = V - 4 * S              # d
GAMMA = V - 4               # gamma
DD = S + D_                 # D = s + d
H = S - D_                  # h = s - d
DELTA = F(1, 64)            # near-axis threshold (radians)


def sqrt_encl(q, digits=40):
    """Rational lo <= sqrt(q) <= hi for rational q >= 0.

    r = isqrt(m N^2) with m = num*den satisfies r <= sqrt(m) N < r+1, and
    sqrt(q) = sqrt(m)/den.  Both inequalities are asserted exactly.
    """
    q = F(q)
    assert q >= 0
    N = 10 ** digits
    m = q.numerator * q.denominator
    r = isqrt(m * N * N)
    lo = F(r, N * q.denominator)
    hi = F(r + 1, N * q.denominator)
    assert lo * lo <= q <= hi * hi
    return lo, hi


SQRT2_LO, SQRT2_HI = sqrt_encl(2)


def _alt_series_encl(terms):
    """Enclosure of an alternating series t0 - t1 + t2 - ... whose terms are
    positive and strictly decreasing (Leibniz): consecutive partial sums
    bracket the limit.  `terms` is the list t0..tn (n >= 1)."""
    for i in range(len(terms) - 1):
        assert terms[i] > terms[i + 1] > 0
    s = F(0)
    partial = []
    for i, t in enumerate(terms):
        s += t if i % 2 == 0 else -t
        partial.append(s)
    a, b = partial[-2], partial[-1]
    return (min(a, b), max(a, b))


def sin_encl(x, n=25):
    """Rigorous enclosure of sin x for rational 0 <= x <= 1 (Leibniz: the
    terms x^(2k+1)/(2k+1)! are positive and decreasing for 0 < x <= 1)."""
    x = F(x)
    assert 0 <= x <= 1
    if x == 0:
        return F(0), F(0)
    terms = []
    t = x
    for k in range(n):
        terms.append(t)
        t = t * x * x / ((2 * k + 2) * (2 * k + 3))
    return _alt_series_encl(terms)


def cos_encl(x, n=25):
    """Rigorous enclosure of cos x for rational 0 <= x <= 1 (Leibniz: the
    terms x^(2k)/(2k)! are decreasing for 0 < x <= 1 from k = 0 on,
    since x^2/((2k+1)(2k+2)) < 1)."""
    x = F(x)
    assert 0 <= x <= 1
    if x == 0:
        return F(1), F(1)
    terms = []
    t = F(1)
    for k in range(n):
        terms.append(t)
        t = t * x * x / ((2 * k + 1) * (2 * k + 2))
    return _alt_series_encl(terms)


def atan_encl(x, n=60):
    """Rigorous enclosure of arctan x for rational 0 < x < 1 (Leibniz)."""
    x = F(x)
    assert 0 < x < 1
    terms = []
    p = x
    for k in range(n):
        terms.append(p / (2 * k + 1))
        p = p * x * x
    return _alt_series_encl(terms)


def pi_encl():
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239)."""
    a_lo, a_hi = atan_encl(F(1, 5))
    b_lo, b_hi = atan_encl(F(1, 239))
    lo = 16 * a_lo - 4 * b_hi
    hi = 16 * a_hi - 4 * b_lo
    assert 3 < lo < hi < 4
    return lo, hi


PI_LO, PI_HI = pi_encl()


# ------------------------------------------------------- square geometry
class Sq:
    """Closed unit square with centre z=(X,Y) and rational unit frame
    u=(c,a), v=(-a,c), c^2+a^2 = 1 (exact).  Interior = strict inequalities
    |u.(p-z)| < 1/2, |v.(p-z)| < 1/2."""

    def __init__(self, X, Y, c, a):
        self.X, self.Y = F(X), F(Y)
        self.c, self.a = F(c), F(a)
        assert self.c * self.c + self.a * self.a == 1, "frame not unit"

    @property
    def w(self):  # width of the axis projections = |c|+|a|
        return abs(self.c) + abs(self.a)

    def vertices(self):
        c, a = self.c, self.a
        out = []
        for su in (F(1, 2), F(-1, 2)):
            for sv in (F(1, 2), F(-1, 2)):
                out.append((self.X + su * c - sv * a, self.Y + su * a + sv * c))
        return out

    def contains_open(self, p):
        dx, dy = F(p[0]) - self.X, F(p[1]) - self.Y
        return (abs(self.c * dx + self.a * dy) < F(1, 2)
                and abs(-self.a * dx + self.c * dy) < F(1, 2))

    def vchord(self, x):
        """Open interior vertical chord {y : (x,y) in int Q} as (lo,hi) or None.
        Constraints |c dx + a dy| < 1/2 and |-a dx + c dy| < 1/2, dx fixed."""
        dx = F(x) - self.X
        return _solve([(self.a, self.c * dx), (self.c, -self.a * dx)], self.Y)

    def hchord(self, y):
        """Open interior horizontal chord {x : (x,y) in int Q}; dy fixed."""
        dy = F(y) - self.Y
        return _solve([(self.c, self.a * dy), (-self.a, self.c * dy)], self.X)


def _solve(cons, base):
    """Solve -1/2 < coef*t + const < 1/2 for all (coef,const) in cons;
    return the open interval base+(L,U) or None if empty."""
    L, U = None, None
    for coef, const in cons:
        if coef == 0:
            if not (abs(const) < F(1, 2)):
                return None
            continue
        e1 = (F(-1, 2) - const) / coef
        e2 = (F(1, 2) - const) / coef
        l, u = min(e1, e2), max(e1, e2)
        L = l if L is None else max(L, l)
        U = u if U is None else min(U, u)
    if L is None or U is None or L >= U:
        return None
    return (base + L, base + U)


def chord_len(ch):
    return F(0) if ch is None else ch[1] - ch[0]


def sat_gap(Q1, Q2):
    """Max over the four edge normals of |n.(z1-z2)| - (h1(n)+h2(n)).
    >= 0  <=> interiors disjoint (SAT for convex polygons, closed version);
    returns (gap, normal).  All exact."""
    best = None
    for (c, a) in ((Q1.c, Q1.a), (-Q1.a, Q1.c), (Q2.c, Q2.a), (-Q2.a, Q2.c)):
        d = abs(c * (Q1.X - Q2.X) + a * (Q1.Y - Q2.Y))
        h1 = (abs(c * Q1.c + a * Q1.a) + abs(-c * Q1.a + a * Q1.c)) / 2
        h2 = (abs(c * Q2.c + a * Q2.a) + abs(-c * Q2.a + a * Q2.c)) / 2
        g = d - h1 - h2
        if best is None or g > best[0]:
            best = (g, (c, a))
    return best


def sat_gap_rect(Q, x0, x1, y0, y1):
    """Separation gap between int Q and the open rectangle (x0,x1)x(y0,y1):
    max over axes (1,0),(0,1),u,v of |n.(zQ-zR)| - hQ(n) - hR(n).
    >= 0 <=> int Q and the open rectangle are disjoint."""
    x0, x1, y0, y1 = map(F, (x0, x1, y0, y1))
    zx, zy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2, (y1 - y0) / 2
    best = None
    for (n1, n2) in ((F(1), F(0)), (F(0), F(1)), (Q.c, Q.a), (-Q.a, Q.c)):
        d = abs(n1 * (Q.X - zx) + n2 * (Q.Y - zy))
        hq = (abs(n1 * Q.c + n2 * Q.a) + abs(-n1 * Q.a + n2 * Q.c)) / 2
        hr = abs(n1) * hx + abs(n2) * hy
        g = d - hq - hr
        if best is None or g > best:
            best = g
    return best


def in_container(Q, L=V):
    return all(0 <= x <= L and 0 <= y <= L for (x, y) in Q.vertices())


def f_of_w(w, z=GAMMA):
    """Length of the open superlevel interval {chord > z} (0 <= z < 1):
    f_z = w - z (w^2 - 1)."""
    return w - z * (w * w - 1)


def pyth(m, n):
    """Primitive Pythagorean frame from integers m>n>=0: ((m^2-n^2)/(m^2+n^2),
    2mn/(m^2+n^2)); exact unit vector."""
    q = m * m + n * n
    return F(m * m - n * n, q), F(2 * m * n, q)
