"""xa_kernel.py -- independent exact kernel of the adversary xaudit-rd-area (Team A, run 20260923-01).

Nothing here is imported from the producer (rd-area).  Written from the definitions only.

Geometry: V = 11689/2500, s = 3937/4000, d = V - 4s, h = s - d, o = d + h/2.
A band weight is given by an m x m array X >= 0 with sum m^2; on the sub-cell
[d + a h/m, d + (a+1) h/m] x [d + b h/m, d + (b+1) h/m] (and all its s-translates) the density is
X[a][b] / h^2, and it is 0 elsewhere.  The period integral is sum(X) (h/m)^2 / h^2 = 1.

Exact integral (Green): for a convex polygon K listed counter-clockwise,
    I_W(K) = (1/h^2) * sum over edges of  integral P_row(y)(x) dy,
where for a band sub-row b, P_b(x) = k R_b + C_b(x - d - k s) (k = floor((x-d)/s)) is a continuous,
piecewise linear antiderivative in x of X[.][b] (R_b = sum_a X[a][b] h/m), and P = 0 on gap rows.
On every piece of an edge between consecutive row breaks and column-break crossings, P_row(x(y))
is linear in y, so the trapezoid rule is exact.  Horizontal edges contribute 0.

Inner square (Lemma IR', own derivation, see REPORT.txt): for a cell (tangent interval [m1,m2],
centre box z0 + [-r,r]^2), T0 = (m1+m2)/2, TD = max((T0-m1)/(1+m1 T0), (m2-T0)/(1+m2 T0)),
lam = 1/(1+TD), rational qlo <= 1/sqrt(1+T0^2) <= qhi, b = qlo*(lam/2 - r(1+T0) qhi); then
K = z0 + {b (x - T0 y, T0 x + y) : |x|,|y| <= 1} lies in z + R_t Q0 for every z in the box and every
t with tan t in [m1,m2].
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
H = S - D
O = D + H / 2
assert D == Fr(3693, 5000) and H == Fr(4913, 20000) and O == Fr(34457, 40000)

# ------------------------------------------------------------------ rigorous pi and trig bounds
def _atan_inv_bracket(n, K=40):
    """atan(1/n) for integer n >= 2 lies between consecutive partial sums (alternating series with
    strictly decreasing terms)."""
    x = Fr(1, n)
    parts = []
    acc = Fr(0)
    for k in range(K):
        acc += Fr((-1) ** k, 2 * k + 1) * x ** (2 * k + 1)
        parts.append(acc)
    return min(parts[-2], parts[-1]), max(parts[-2], parts[-1])

def pi_bracket():
    a = _atan_inv_bracket(5)
    b = _atan_inv_bracket(239)
    lo = 16 * a[0] - 4 * b[1]
    hi = 16 * a[1] - 4 * b[0]
    return lo, hi

PI_LO, PI_HI = pi_bracket()
assert Fr(314159265358979, 10 ** 14) < PI_LO < PI_HI < Fr(314159265358980, 10 ** 14)

def sin_hi(x):   # 0 <= x <= 1: partial sum ending with a + term is an upper bound
    return x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040 + x ** 9 / 362880

def sin_lo(x):
    return x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040

def cos_hi(x):
    return 1 - x ** 2 / 2 + x ** 4 / 24 - x ** 6 / 720 + x ** 8 / 40320

def cos_lo(x):
    return 1 - x ** 2 / 2 + x ** 4 / 24 - x ** 6 / 720

def rad_hi(deg):
    return Fr(deg) * PI_HI / 180

def rad_lo(deg):
    return Fr(deg) * PI_LO / 180

def tan_upper(deg):
    """rational >= tan(deg degrees), 0 <= deg <= 45 (tan increasing, argument <= 0.8 < 1)."""
    x = rad_hi(deg)
    assert 0 <= x <= 1
    v = sin_hi(x) / cos_lo(x)
    return Fr(math.ceil(v * 10 ** 18), 10 ** 18)

def w_upper(deg):
    """rational >= cos t + sin t at t = deg degrees (w increasing on [0,45])."""
    x = rad_hi(deg)
    v = cos_hi(x) + sin_hi(x)
    return Fr(math.ceil(v * 10 ** 18), 10 ** 18)

# ------------------------------------------------------------------ weights
D4_MAPS = [lambda a, b, n: (a, b), lambda a, b, n: (b, a),
           lambda a, b, n: (n - a, b), lambda a, b, n: (a, n - b),
           lambda a, b, n: (n - a, n - b), lambda a, b, n: (n - b, a),
           lambda a, b, n: (b, n - a), lambda a, b, n: (n - b, n - a)]

def load_weight_json(J):
    """Build X from the orbit representation of a weight file (own code).  Every key must lie in a
    distinct D4 orbit, the orbits must cover the m x m grid, values >= 0; normalise to sum m^2."""
    m = J["m"]
    n = m - 1
    keys = [tuple(k) for k in J["keys"]]
    vals = [Fr(v) for v in J["orbit_values"]]
    assert all(v >= 0 for v in vals)
    X = [[None] * m for _ in range(m)]
    for key, v in zip(keys, vals):
        orb = set(f(key[0], key[1], n) for f in D4_MAPS)
        for (a, b) in orb:
            assert X[a][b] is None, "two keys in one orbit"
            X[a][b] = v
    assert all(X[a][b] is not None for a in range(m) for b in range(m)), "orbits do not cover"
    tot = sum(sum(r) for r in X)
    X = [[v * m * m / tot for v in r] for r in X]
    assert sum(sum(r) for r in X) == m * m
    for a in range(m):
        for b in range(m):
            for f in D4_MAPS:
                p, q = f(a, b, n)
                assert X[p][q] == X[a][b]
    return X

class Weight:
    """Precomputed row data for the Green integral; exact (Fraction) and float copies."""
    def __init__(self, X):
        self.X = X
        m = len(X)
        self.m = m
        self.hm = H / m
        # prefix[b][a] = sum_{a' < a} X[a'][b] * h/m  (a = 0..m); R[b] = prefix[b][m]
        self.prefix = [[sum((X[ap][b] for ap in range(a)), Fr(0)) * self.hm for a in range(m + 1)]
                       for b in range(m)]
        self.col = [[X[a][b] for a in range(m)] for b in range(m)]
        self.fprefix = [[float(v) for v in row] for row in self.prefix]
        self.fcol = [[float(v) for v in row] for row in self.col]
        self.fS, self.fD, self.fH, self.fhm = float(S), float(D), float(H), float(H) / m

def _P(Wt, b, x, exact):
    """antiderivative in x of row b (without the 1/h^2 factor)."""
    if exact:
        s, d, h, hm, pre, col = S, D, H, Wt.hm, Wt.prefix[b], Wt.col[b]
    else:
        s, d, h, hm, pre, col = Wt.fS, Wt.fD, Wt.fH, Wt.fhm, Wt.fprefix[b], Wt.fcol[b]
    k = math.floor((x - d) / s)
    xi = x - d - k * s
    if xi >= h:
        return k * pre[Wt.m] + pre[Wt.m]
    a = math.floor(xi / hm)
    if a >= Wt.m:
        a = Wt.m - 1
    return k * pre[Wt.m] + pre[a] + col[a] * (xi - a * hm)

def _row(Wt, y, exact):
    """sub-row index b of the band row containing y, or None in a gap row."""
    if exact:
        s, d, h, hm = S, D, H, Wt.hm
    else:
        s, d, h, hm = Wt.fS, Wt.fD, Wt.fH, Wt.fhm
    j = math.floor((y - d) / s)
    eta = y - d - j * s
    if eta >= h:
        return None
    b = math.floor(eta / hm)
    return min(b, Wt.m - 1)

def _breaks(lo, hi, Wt, exact):
    """all breakpoints d + k s + a h/m (a = 0..m) strictly inside (lo, hi)."""
    if exact:
        s, d, hm = S, D, Wt.hm
    else:
        s, d, hm = Wt.fS, Wt.fD, Wt.fhm
    out = []
    k0 = math.floor((lo - d) / s)
    k1 = math.floor((hi - d) / s)
    for k in range(k0, k1 + 1):
        base = d + k * s
        for a in range(Wt.m + 1):
            v = base + a * hm
            if lo < v < hi:
                out.append(v)
    return out

def green_integral(poly, Wt, exact=True):
    """integral of W over the convex polygon poly (counter-clockwise), exact if exact=True."""
    zero = Fr(0) if exact else 0.0
    tot = zero
    n = len(poly)
    for i in range(n):
        xA, yA = poly[i]
        xB, yB = poly[(i + 1) % n]
        if yA == yB:
            continue
        ylo, yhi = (yA, yB) if yA < yB else (yB, yA)
        ys = [ylo, yhi] + _breaks(ylo, yhi, Wt, exact)
        dxdy = (xB - xA) / (yB - yA)
        if xA != xB:
            xlo, xhi = (xA, xB) if xA < xB else (xB, xA)
            for xv in _breaks(xlo, xhi, Wt, exact):
                ys.append(yA + (xv - xA) / dxdy)
        ys.sort()
        acc = zero
        for y0, y1 in zip(ys, ys[1:]):
            if y1 <= y0:
                continue
            b = _row(Wt, (y0 + y1) / 2, exact)
            if b is None:
                continue
            x0 = xA + (y0 - yA) * dxdy
            x1 = xA + (y1 - yA) * dxdy
            acc += (_P(Wt, b, x0, exact) + _P(Wt, b, x1, exact)) * (y1 - y0)
        acc = acc / 2
        tot += acc if yB > yA else -acc
    if exact:
        assert isinstance(tot, Fr)
        return tot / (H * H)
    return tot / (Wt.fH * Wt.fH)

# ------------------------------------------------------------------ inner square (Lemma IR')
def sqrt_inv_bracket(y, den=10 ** 18):
    """rationals qlo <= 1/sqrt(y) <= qhi (y > 0 rational), verified exactly."""
    f = 1.0 / math.sqrt(float(y))
    qlo = Fr(math.floor(f * den) - 2, den)
    qhi = Fr(math.ceil(f * den) + 2, den)
    while qlo * qlo * y > 1:
        qlo -= Fr(1, den)
    while qhi * qhi * y < 1:
        qhi += Fr(1, den)
    assert qlo > 0 and qlo * qlo * y <= 1 <= qhi * qhi * y
    return qlo, qhi

def tilt_cell(m1, m2):
    """exact data (T0, lam, qlo, qhi) for the tangent interval [m1, m2], 0 <= m1 <= m2."""
    assert 0 <= m1 <= m2
    T0 = (m1 + m2) / 2
    TD = max((T0 - m1) / (1 + m1 * T0), (m2 - T0) / (1 + m2 * T0))
    lam = 1 / (1 + TD)
    qlo, qhi = sqrt_inv_bracket(1 + T0 * T0)
    return T0, lam, qlo, qhi

def inner_poly(z0, r, T0, lam, qlo, qhi):
    """counter-clockwise vertex list of K, or None if the erosion is empty."""
    b = qlo * (lam / 2 - r * (1 + T0) * qhi)
    if b <= 0:
        return None
    x0, y0 = z0
    pts = []
    for (x, y) in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        pts.append((x0 + b * (x - T0 * y), y0 + b * (T0 * x + y)))
    return pts

def inner_poly_float(z0, r, T0, lam, qlo, qhi):
    b = qlo * (lam / 2 - r * (1 + T0) * qhi)
    if b <= 0:
        return None
    x0, y0 = z0
    return [(x0 + b * (x - T0 * y), y0 + b * (T0 * x + y)) for (x, y) in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

# ------------------------------------------------------------------ independent clipping (self-check only)
def clip_half(poly, axis, val, ge):
    out = []
    n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        pin = (P[axis] >= val) if ge else (P[axis] <= val)
        qin = (Q[axis] >= val) if ge else (Q[axis] <= val)
        if pin:
            out.append(P)
        if pin != qin:
            t = (val - P[axis]) / (Q[axis] - P[axis])
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def shoelace(poly):
    n = len(poly)
    if n < 3:
        return Fr(0)
    a = 0
    for i in range(n):
        a += poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1]
    return abs(a) / 2

def brute_integral(poly, X):
    """slow reference: clip against every sub-cell of every period copy that the bbox meets."""
    m = len(X)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = Fr(0)
    for i in range(math.floor((min(xs) - D) / S) - 1, math.floor((max(xs) - D) / S) + 2):
        for j in range(math.floor((min(ys) - D) / S) - 1, math.floor((max(ys) - D) / S) + 2):
            for a in range(m):
                for b in range(m):
                    x0 = D + i * S + a * H / m; y0 = D + j * S + b * H / m
                    P = clip_half(poly, 0, x0, True)
                    P = clip_half(P, 0, x0 + H / m, False)
                    P = clip_half(P, 1, y0, True)
                    P = clip_half(P, 1, y0 + H / m, False)
                    tot += X[a][b] * shoelace(P)
    return tot / (H * H)
