"""mom_lib.py -- own exact library of the non-author MOM audit (Team A run 20260924-02, worker mom-audit).

Written from the definitions only.  Nothing is imported from the producer's moment_probe.py or
replay_moment.py (they were read only to learn the JSON formats).  Standard library, Fractions only.

Method differences from the producer (deliberate):
  * Legendre polynomials from Rodrigues' formula (producer: three-term recursion), with an exact
    orthogonality self-test.
  * Square integrals by Green's theorem on the four boundary edges of the square mapped to the
    normalised coordinates X = 2x/V - 1, Y = 2y/V - 1 (producer: interior expansion / interior
    tensor quadrature).  Exact for every polynomial degree.
  * Container norm by exact monomial integration of p^2 on [-1,1]^2, cross-checked against the
    orthogonality formula and against the Green integral of p^2 over the container polygon.
  * Derivative bound from the COMBINED monomial coefficients of p_X, p_Y (a different valid bound).
"""
import hashlib
import os
import subprocess
from fractions import Fraction as F
from math import comb, factorial

GIT = '/Library/Developer/CommandLineTools/usr/bin/git'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))

V = F(11689, 2500)
S_CORE = F(3937, 4000)
EPS = F(1, 64)
PKG = '1184c11'
PKGDIR = 'research/master/new-routes-20260924'


def need(cond, msg):
    if not cond:
        raise RuntimeError('CHECK FAILED: ' + msg)


def git_bytes(commit, path):
    r = subprocess.run([GIT, 'show', '%s:%s' % (commit, path)], cwd=ROOT, capture_output=True, check=True)
    return r.stdout


def sha256(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- Legendre (Rodrigues)
def legendre(k):
    """Coefficient list (index = power) of P_k = (2^k k!)^-1 d^k/dx^k (x^2-1)^k."""
    c = [0] * (2 * k + 1)
    for j in range(k + 1):
        c[2 * j] = comb(k, j) * (-1) ** (k - j)
    for _ in range(k):
        c = [i * c[i] for i in range(1, len(c))]
    den = 2 ** k * factorial(k)
    return [F(x, den) for x in c]


def int_m11(a):
    """Integral of X^a over [-1,1]."""
    return F(2, a + 1) if a % 2 == 0 else F(0)


def legendre_selftest(dmax):
    P = [legendre(k) for k in range(dmax + 1)]
    for k in range(dmax + 1):
        need(sum(P[k]) == 1, 'P_k(1)=1')
        for l in range(dmax + 1):
            v = sum(P[k][i] * P[l][j] * int_m11(i + j) for i in range(len(P[k])) for j in range(len(P[l])))
            need(v == (F(2, 2 * k + 1) if k == l else 0), 'Legendre orthogonality')
    return P


# ---------------------------------------------------------------- bivariate polynomials in (X,Y)
def from_legendre(coeff):
    """coeff: dict (k,l) -> c.  Returns monomial dict (a,b) -> g of sum c P_k(X) P_l(Y)."""
    dmax = max(max(k, l) for k, l in coeff) if coeff else 0
    P = [legendre(k) for k in range(dmax + 1)]
    g = {}
    for (k, l), c in coeff.items():
        if c == 0:
            continue
        for a, pa in enumerate(P[k]):
            if pa == 0:
                continue
            for b, pb in enumerate(P[l]):
                if pb == 0:
                    continue
                g[(a, b)] = g.get((a, b), 0) + c * pa * pb
    return {ab: v for ab, v in g.items() if v != 0}


def pmul(g, h):
    out = {}
    for (a, b), u in g.items():
        for (c, d), w in h.items():
            out[(a + c, b + d)] = out.get((a + c, b + d), 0) + u * w
    return {k: v for k, v in out.items() if v != 0}


def int_box(g):
    """Exact integral of monomial polynomial g over [-1,1]^2."""
    return sum(v * int_m11(a) * int_m11(b) for (a, b), v in g.items())


# ---------------------------------------------------------------- polygons and Green's theorem
def square_vertices(x, y, c, t, b):
    """Counter-clockwise vertices of the closed square of side b, centre (x,y), frame u=(c,t), v=(-t,c)."""
    h = b / 2
    out = []
    for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        out.append((x + h * (s1 * c - s2 * t), y + h * (s1 * t + s2 * c)))
    return out


def shoelace(P):
    return sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2


def _lin_pows(a0, da, n):
    """Coefficient lists (in tau) of (a0 + tau*da)^j for j=0..n."""
    out = [[F(1)]]
    for _ in range(n):
        prev = out[-1]
        nxt = [F(0)] * (len(prev) + 1)
        for i, q in enumerate(prev):
            nxt[i] += q * a0
            nxt[i + 1] += q * da
        out.append(nxt)
    return out


def green_monomials(P, dmax):
    """Exact integrals I[(a,b)] = int_polygon X^a Y^b dX dY for a+b<=dmax (polygon CCW, vertices P).
    Green: int int X^a Y^b = contour integral of X^(a+1) Y^b/(a+1) dY."""
    I = {}
    n = len(P)
    edges = []
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
        edges.append((_lin_pows(x0, x1 - x0, dmax + 1), _lin_pows(y0, y1 - y0, dmax), y1 - y0))
    for a in range(dmax + 1):
        for b in range(dmax + 1 - a):
            tot = F(0)
            for PX, PY, dy in edges:
                if dy == 0:
                    continue
                px, py = PX[a + 1], PY[b]
                tot += dy * sum(u * w / (i + j + 1) for i, u in enumerate(px) if u for j, w in enumerate(py) if w)
            I[(a, b)] = tot / (a + 1)
    return I


def to_unit_coords(P, L):
    return [(2 * x / L - 1, 2 * y / L - 1) for x, y in P]


def piece_monomial_integrals(piece, L, dmax):
    """piece=(x,y,c,t,b).  Returns dict (a,b)-> int_piece X^a Y^b dx dy (physical area element)."""
    x, y, c, t, b = piece
    need(c * c + t * t == 1, 'unit frame')
    Pn = to_unit_coords(square_vertices(x, y, c, t, b), L)
    need(shoelace(Pn) == (2 / L) ** 2 * b * b, 'CCW orientation / area')
    I = green_monomials(Pn, dmax)
    J = (L / 2) ** 2
    return {k: J * v for k, v in I.items()}


def normalised_moment(piece, L, g, dmax, cache=None):
    """A^(-1/2) * int_piece p, p given by monomial dict g in (X,Y)."""
    I = piece_monomial_integrals(piece, L, dmax) if cache is None else cache
    return sum(v * I[ab] for ab, v in g.items()) / piece[4]


# ---------------------------------------------------------------- exact geometry of squares
def normals(piece):
    x, y, c, t, b = piece
    return [(c, t), (-t, c)]


def halfwidth(piece, n):
    x, y, c, t, b = piece
    return b * (abs(n[0] * c + n[1] * t) + abs(-n[0] * t + n[1] * c)) / 2


def sat_slack(p, q):
    """max over the 4 edge normals of |n.(zq-zp)| - h_p(n) - h_q(n).  >=0 implies disjoint interiors
    (the open projections are disjoint).  Normals are exact unit vectors."""
    best = None
    d = (q[0] - p[0], q[1] - p[1])
    for n in normals(p) + normals(q):
        v = abs(n[0] * d[0] + n[1] * d[1]) - halfwidth(p, n) - halfwidth(q, n)
        best = v if best is None or v > best else best
    return best


def contained(piece, L):
    x, y, c, t, b = piece
    h = b * (abs(c) + abs(t)) / 2
    return h <= x <= L - h and h <= y <= L - h


def clip(poly, a, b, c):
    """Keep the part of convex polygon poly with a*x+b*y <= c (Sutherland-Hodgman, exact)."""
    out = []
    n = len(poly)
    for i in range(n):
        P, Q = poly[i], poly[(i + 1) % n]
        fp, fq = a * P[0] + b * P[1] - c, a * Q[0] + b * Q[1] - c
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            s = fp / (fp - fq)
            out.append((P[0] + s * (Q[0] - P[0]), P[1] + s * (Q[1] - P[1])))
    return out


def overlap_area(p, q):
    """Exact area of the intersection of two closed squares."""
    if sat_slack(p, q) >= 0:
        return F(0)
    poly = square_vertices(*p)
    x, y, c, t, b = q
    for n in normals(q):
        m = n[0] * x + n[1] * y
        h = b / 2
        poly = clip(poly, n[0], n[1], m + h)
        if not poly:
            return F(0)
        poly = clip(poly, -n[0], -n[1], -(m - h))
        if not poly:
            return F(0)
    return shoelace(poly) if len(poly) >= 3 else F(0)


def s1_value(zi, zj, eps=EPS):
    dx, dy = abs(zi[0] - zj[0]), abs(zi[1] - zj[1])
    return max(dx + eps * dy, dy + eps * dx)


# ---------------------------------------------------------------- exact PSD test
def ldl_psd(A):
    """Exact symmetric elimination.  Returns ('PD', min pivot) if all pivots > 0,
    ('NOT_PSD', k, pivot) at the first negative pivot (leading principal minor < 0),
    ('ZERO_PIVOT', k) otherwise (undecided)."""
    n = len(A)
    M = [row[:] for row in A]
    piv = []
    for k in range(n):
        d = M[k][k]
        if d < 0:
            return ('NOT_PSD', k, d)
        if d == 0:
            return ('ZERO_PIVOT', k)
        piv.append(d)
        for i in range(k + 1, n):
            f = M[i][k] / d
            if f:
                for j in range(k + 1, n):
                    M[i][j] -= f * M[k][j]
    return ('PD', min(piv))


def basis(d):
    return [(k, l) for k in range(d + 1) for l in range(d + 1 - k)]
