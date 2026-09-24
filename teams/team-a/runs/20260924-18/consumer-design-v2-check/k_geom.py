"""k_geom.py -- exact geometry for the NON-AUTHOR check consumer-design-v2-check (Team A run 20260924-18).

Own code, Python standard library only.  Nothing is imported from the author directory or any other worker directory.
Constants are re-derived from the sources:
  MASTER_LEMMAS.tex (C14-FOUND, accepted at 7acccd2): V, s, d; a constant column index k  <=>  core corner p in
      [ks, ks+d]; the core is the concentric open axis square of side s, so the token centre x lies in
      [ks + s/2, ks + d + s/2], and containment (width >= 1) gives x in [1/2, L - 1/2].
  atcbox77-admission inputs/atc-pilot/PROOF.txt (accepted evidence for ATCBOX77): cell-0102 typing rows
      x - f/2 >= s, x + f/2 <= EX, y - f/2 >= 2s, y + f/2 <= EY, f = w - gamma (w^2 - 1), gamma = V - 4,
      EX = 172481/64000, EY = 147339/40000; I_j = [M0 - 1/32 + j/256, + 1/256], M0 = 497689/1280000.
Conventions: squares are closed; admissible = interiors disjoint; boundary contact allowed.
A square with half-angle parameter m (= tan(t/2)) and sign sg has exact rational unit frame (c, sg*a),
c = (1-m^2)/(1+m^2), a = 2m/(1+m^2); unsigned tilt t, width w = c + a (t <= pi/4).
"""
from fractions import Fraction as F
from math import isqrt

V = F(11689, 2500)
s = F(3937, 4000)
d = V - 4 * s
gam = V - 4
EX = F(172481, 64000)
EY = F(147339, 40000)
M0 = F(497689, 1280000)
eps = F(1, 64)
L0 = F(4675, 1000)
HOLES = frozenset({(0, 1), (1, 2)})
TOKS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
HALF = F(1, 2)

assert d == F(3693, 5000)


def Ibox(j):
    lo = M0 - F(1, 32) + F(j, 256)
    return lo, lo + F(1, 256)


def frame(m, sg=1):
    m = F(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    assert c * c + a * a == 1
    return c, sg * a


def width(m):
    c, a = frame(m)
    return c + a


def ftype(m):
    w = width(m)
    return w - gam * (w * w - 1)


def fixr(k, L):
    """Fix centre range of token index k at container side L (tilt-0 width 1 used for the wall clamp)."""
    lo = max(k * s + s / 2, HALF)
    hi = min(k * s + d + s / 2, L - HALF)
    assert lo < hi
    return lo, hi


def fixbox(t, L):
    return fixr(t[0], L), fixr(t[1], L)


def zbox(j):
    """Lemma TY centre box Z(I_j): f is minimal at the top of the box (w increasing for m < sqrt2-1, f decreasing in w)."""
    lo, hi = Ibox(j)
    assert (hi + 1) ** 2 < 2
    fl = ftype(hi)
    return (s + fl / 2, EX - fl / 2), (2 * s + fl / 2, EY - fl / 2)


# ---------- polygons with explicit unit normals (all normals used are exact rational unit vectors)
class Poly:
    def __init__(self, verts, normals):
        self.v = verts
        self.n = normals


def square(cx, cy, c, sn, side=F(1)):
    h = F(side) / 2
    ux, uy = c, sn          # first edge normal (unit)
    vx, vy = -sn, c         # second edge normal (unit)
    verts = [(cx + p * ux + q * vx, cy + p * uy + q * vy) for (p, q) in ((h, h), (-h, h), (-h, -h), (h, -h))]
    return Poly(verts, [(ux, uy), (vx, vy)])


def rect(x0, x1, y0, y1):
    return Poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(F(1), F(0)), (F(0), F(1))])


def gap(P, Q):
    """max over the unit edge normals of P and Q of the separation gap (Euclidean, exact).
    >= 0 iff interiors disjoint (convex polygons with nonempty interior); < 0: -gap is the SAT penetration depth."""
    best = None
    for (nx, ny) in P.n + Q.n:
        a = [nx * x + ny * y for (x, y) in P.v]
        b = [nx * x + ny * y for (x, y) in Q.v]
        g = max(min(b) - max(a), min(a) - max(b))
        if best is None or g > best:
            best = g
    return best


def inside(P, L):
    return all(0 <= x <= L and 0 <= y <= L for (x, y) in P.v)


# ---------- XR rectangles (Lemma XR of run 16), rebuilt from its statement
def anchor(l):
    return l * s + d, (l + 1) * s


def xr_rects(holes=HOLES, L=V):
    out = []
    for ax in ('v', 'h'):
        for k in range(4):
            members = [l for l in range(4) if ((k, l) if ax == 'v' else (l, k)) not in holes]
            n = len(members)
            E = [F(0)] * (n + 1)
            for j in range(1, n + 1):
                E[j] = max(E[j - 1] + 1, anchor(members[j - 1])[1])
            S_ = [F(0)] * (n + 1)
            S_[n] = L
            for j in range(n, 0, -1):
                S_[j - 1] = min(S_[j] - 1, anchor(members[j - 1])[0])
            b0, b1 = anchor(k)
            for j in range(1, n + 1):
                l = members[j - 1]
                tok = (k, l) if ax == 'v' else (l, k)
                if ax == 'v':
                    out.append((tok, ax, (b0, b1), (S_[j - 1], E[j]), anchor(l)))
                else:
                    out.append((tok, ax, (S_[j - 1], E[j]), (b0, b1), anchor(l)))
    return out


# ---------- rational square-root bounds
def sqrt_down(X, den=10 ** 9):
    X = F(X)
    assert X >= 0
    q = F(isqrt(X.numerator * den * den // X.denominator), den)
    assert q * q <= X
    return q


def sqrt_up(X, den=10 ** 9):
    q = sqrt_down(X, den) + F(1, den)
    assert q * q >= X
    return q


def wlow_tok(m):
    """Rational lower bound of w(t - 1/64) for t = 2atan(m) in (1/64, pi/4): my own bound.
    w(t-e) = cos(t-e) + sin(t-e) = (c+a) cos e + (a-c) sin e.  With c > a: (a-c) sin e >= (a-c) e (sin e <= e),
    and cos e >= 1 - e^2/2."""
    c, a = frame(m)
    assert c > a > 0
    return (c + a) * (1 - eps * eps / 2) + (a - c) * eps


def R2_tok(m):
    R = (1 + wlow_tok(m)) / 2
    return R * R


def maxd2(b1, b2):
    (x0, x1), (y0, y1) = b1
    (u0, u1), (v0, v1) = b2
    dx = max(x1 - u0, u1 - x0)
    dy = max(y1 - v0, v1 - y0)
    return dx * dx + dy * dy


def mind2(b1, b2):
    (x0, x1), (y0, y1) = b1
    (u0, u1), (v0, v1) = b2
    dx = max(F(0), u0 - x1, x0 - u1)
    dy = max(F(0), v0 - y1, y0 - v1)
    return dx * dx + dy * dy


def quarter(b):
    (x0, x1), (y0, y1) = b
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    return [((x0, xm), (y0, ym)), ((xm, x1), (y0, ym)), ((x0, xm), (ym, y1)), ((xm, x1), (ym, y1))]


def bbox(cells):
    return ((min(c[0][0] for c in cells), max(c[0][1] for c in cells)),
            (min(c[1][0] for c in cells), max(c[1][1] for c in cells)))


def pt(z):
    return ((z[0], z[0]), (z[1], z[1]))
