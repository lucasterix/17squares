"""rd_kernel.py -- exact kernel of the rd-area worker (Team A, run 20260923-01, wave 5).

Own code; nothing is imported from other workers.  Every quantity that enters a certificate is a
fractions.Fraction.  Functions whose names start with flt_ use floats and are used ONLY to decide
where the branch and bound should split (never as evidence).

Geometry (see RD_AREA.txt, Sections 2 and 5):
  V = 11689/2500, s = 3937/4000, d = V - 4s = 3693/5000, h = s - d = 4913/20000, o = d + h/2.
  Phase cell Pi = [d,s]^2; band grid G_per = union over (i,j) in Z^2 of Pi + (is, js).
  A weight is given by an m x m array X of nonnegative rationals with sum(X) = m^2 (mean 1);
  W = (1/h^2) * X[a][b] on the sub-cell  [d + a h/m, d + (a+1) h/m] x [d + b h/m, d + (b+1) h/m]
  of Pi and its s-translates, and W = 0 elsewhere.  Then the integral of W over one period cell is
  exactly 1, and  I_W(K) := integral of W over K  is computed exactly for rational convex polygons K.
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
H = S - D
O = D + H / 2
assert D == Fr(3693, 5000) and H == Fr(4913, 20000)

# ------------------------------------------------------------------ pi, sin, cos, tan enclosures
def atan_recip_bounds(n, terms=30):
    """atan(1/n), n >= 2 integer: alternating series with strictly decreasing terms, so two
    consecutive partial sums bracket the value."""
    x = Fr(1, n)
    s0 = Fr(0)
    prev = None
    for k in range(terms):
        prev = s0
        s0 += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
    return min(prev, s0), max(prev, s0)

def _pi_bounds():
    a_lo, a_hi = atan_recip_bounds(5)
    b_lo, b_hi = atan_recip_bounds(239)
    return 16 * a_lo - 4 * b_hi, 16 * a_hi - 4 * b_lo    # Machin: pi = 16 atan(1/5) - 4 atan(1/239)

def rdown(x, den=10 ** 30):
    """largest multiple of 1/den that is <= x (outward rounding downwards)."""
    return Fr(math.floor(x * den), den)

def rup(x, den=10 ** 30):
    return Fr(math.ceil(x * den), den)

_PL, _PH = _pi_bounds()
PI_LO, PI_HI = rdown(_PL), rup(_PH)
assert Fr(3141592653589793, 10 ** 15) < PI_LO < PI_HI < Fr(3141592653589794, 10 ** 15)

def sin_bounds(x, n=14):
    """0 <= x <= 1 rational: alternating Taylor series, terms decrease in absolute value."""
    assert 0 <= x <= 1
    t = [(-1) ** k * x ** (2 * k + 1) / math.factorial(2 * k + 1) for k in range(n)]
    a = sum(t[:-1]); b = a + t[-1]
    return min(a, b), max(a, b)

def cos_bounds(x, n=14):
    assert 0 <= x <= 1
    t = [(-1) ** k * x ** (2 * k) / math.factorial(2 * k) for k in range(n)]
    a = sum(t[:-1]); b = a + t[-1]
    return min(a, b), max(a, b)

def rad_bounds(deg):
    deg = Fr(deg)
    assert deg >= 0
    return deg * PI_LO / 180, deg * PI_HI / 180

def tan_lo(deg):
    """rational lower bound of tan(deg degrees) for 0 <= deg <= 45 (tan increasing on this range;
    sin lower / cos upper at the lower radian bound; rounded down to a 1e-15 grid)."""
    lo, _ = rad_bounds(deg)
    lo = rdown(lo, 10 ** 20)
    return rdown(sin_bounds(lo)[0] / cos_bounds(lo)[1], 10 ** 15)

def tan_hi(deg):
    _, hi = rad_bounds(deg)
    hi = rup(hi, 10 ** 20)
    return rup(sin_bounds(hi)[1] / cos_bounds(hi)[0], 10 ** 15)

def w_lo(deg):
    """lower bound of w = cos t + sin t (increasing on [0,45 deg]), rounded down to 1e-15."""
    lo, _ = rad_bounds(deg)
    lo = rdown(lo, 10 ** 20)
    return rdown(cos_bounds(lo)[0] + sin_bounds(lo)[0], 10 ** 15)

def w_hi(deg):
    _, hi = rad_bounds(deg)
    hi = rup(hi, 10 ** 20)
    return rup(cos_bounds(hi)[1] + sin_bounds(hi)[1], 10 ** 15)

# ------------------------------------------------------------------ rational rotations
def rat_dir(T_target, maxden=10 ** 6):
    """rational u with tan(2 atan u) close to T_target >= 0; returns (c, sn, T) with
    c = (1-u^2)/(1+u^2), sn = 2u/(1+u^2), T = sn/c."""
    Tf = float(T_target)
    uf = Tf / (1.0 + math.sqrt(1.0 + Tf * Tf))
    u = Fr(uf).limit_denominator(maxden)
    c = (1 - u * u) / (1 + u * u)
    sn = 2 * u / (1 + u * u)
    return c, sn, sn / c

def tilt_data(m1, m2):
    """For all tilts t with tan t in [m1, m2] (0 <= m1 <= m2 <= 1): a rational direction
    (c, sn) and lam = 1/(1+TD) with R_phi(lam Q) contained in R_t Q (see RD_AREA.txt Lemma IR, Section 5.2)."""
    c, sn, T = rat_dir((m1 + m2) / 2)
    if not (m1 <= T <= m2):
        # fall back to an endpoint direction with u exact from a rational tangent mid-point
        c, sn, T = rat_dir((m1 + m2) / 2, 10 ** 9)
    assert m1 <= T <= m2
    TD = max((T - m1) / (1 + m1 * T), (m2 - T) / (1 + m2 * T))
    assert TD >= 0
    lam = 1 / (1 + TD)
    return c, sn, lam

# ------------------------------------------------------------------ polygons (exact or float)
def clip(poly, axis, val, keep_ge):
    """Sutherland-Hodgman clip of a convex polygon by the half-plane coord >= val (keep_ge) or
    coord <= val.  Works for Fractions and floats alike."""
    out = []
    n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        pin = P[axis] >= val if keep_ge else P[axis] <= val
        qin = Q[axis] >= val if keep_ge else Q[axis] <= val
        if pin:
            out.append(P)
        if pin != qin:
            t = (val - P[axis]) / (Q[axis] - P[axis])
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def area(poly):
    n = len(poly)
    if n < 3:
        return 0
    a = 0
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

def floor_div(x, y):
    return math.floor(x / y)

def weighted_integral(poly, X, s=S, d=D, h=H):
    """Exact (Fraction input) or float integral of W over the convex polygon poly, where W is the
    s-periodic weight of the m x m array X (mean 1) on the band cells, divided so that one period
    cell has integral 1.  Returns sum over sub-cells of X[a][b] * area(poly n sub-cell) / h^2."""
    m = len(X)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    tot = 0
    for i in range(floor_div(xmin - d, s) - 1, floor_div(xmax - d, s) + 2):
        bx = d + i * s
        if bx + h <= xmin or bx >= xmax:
            continue
        P1 = clip(clip(poly, 0, bx, True), 0, bx + h, False)
        if len(P1) < 3:
            continue
        for j in range(floor_div(ymin - d, s) - 1, floor_div(ymax - d, s) + 2):
            by = d + j * s
            if by + h <= ymin or by >= ymax:
                continue
            P2 = clip(clip(P1, 1, by, True), 1, by + h, False)
            if len(P2) < 3:
                continue
            px = [p[0] for p in P2]; py = [p[1] for p in P2]
            a0 = max(0, floor_div((min(px) - bx) * m, h)); a1 = min(m - 1, floor_div((max(px) - bx) * m, h))
            b0 = max(0, floor_div((min(py) - by) * m, h)); b1 = min(m - 1, floor_div((max(py) - by) * m, h))
            for a in range(a0, a1 + 1):
                if all(X[a][b] == 0 for b in range(b0, b1 + 1)):
                    continue
                Pa = clip(clip(P2, 0, bx + a * h / m, True), 0, bx + (a + 1) * h / m, False)
                if len(Pa) < 3:
                    continue
                for b in range(b0, b1 + 1):
                    if X[a][b] == 0:
                        continue
                    Pab = clip(clip(Pa, 1, by + b * h / m, True), 1, by + (b + 1) * h / m, False)
                    if len(Pab) >= 3:
                        tot += X[a][b] * area(Pab)
    return tot / (h * h)

def rect(z0, c, sn, a):
    """closed square z0 + {u n1 + v n2 : |u|,|v| <= a}, n1 = (c,sn), n2 = (-sn,c)."""
    x0, y0 = z0
    return [(x0 + a * c - a * sn, y0 + a * sn + a * c),
            (x0 - a * c - a * sn, y0 - a * sn + a * c),
            (x0 - a * c + a * sn, y0 - a * sn - a * c),
            (x0 + a * c + a * sn, y0 + a * sn - a * c)]

def inner_lb(z0, r, c, sn, lam, X, s=S, d=D, h=H):
    """Lower bound, valid for every centre z with |z - z0|_inf <= r and every tilt of the bin whose
    data is (c, sn, lam), of the W-integral of the unit square: the W-integral of the eroded
    rectangle (RD_AREA.txt Lemma IR, Section 5.2).  Returns 0 if the erosion is empty."""
    a = lam / 2 - r * (c + sn)
    if a <= 0:
        return 0
    return weighted_integral(rect(z0, c, sn, a), X, s, d, h)

def check_weight(X, require_d4=True):
    m = len(X)
    assert all(len(row) == m for row in X)
    assert all(isinstance(v, Fr) and v >= 0 for row in X for v in row)
    assert sum(sum(row) for row in X) == m * m
    if require_d4:
        for a in range(m):
            for b in range(m):
                v = X[a][b]
                for (p, q) in ((b, a), (m - 1 - a, b), (a, m - 1 - b), (m - 1 - b, a)):
                    assert X[p][q] == v, "weight not D4-symmetric"
    return True

def weight_from_orbits(m, orbit_vals):
    """orbit_vals: dict {(a,b) canonical: Fraction}; returns D4-symmetric X normalised to mean 1."""
    X = [[None] * m for _ in range(m)]
    for a in range(m):
        for b in range(m):
            imgs = []
            for (p, q) in ((a, b), (b, a)):
                for (x, y) in ((p, q), (m - 1 - p, q), (p, m - 1 - q), (m - 1 - p, m - 1 - q)):
                    imgs.append((x, y))
            X[a][b] = Fr(orbit_vals[min(imgs)])
    tot = sum(sum(r) for r in X)
    X = [[v * m * m / tot for v in r] for r in X]
    return X

def to_float_weight(X):
    return [[float(v) for v in r] for r in X]
