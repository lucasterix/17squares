"""Exact kernel for the band-grid area (BGA) certificates of c14-hole-placement.

Own code (no producer code imported).  Everything that enters a certificate is
fractions.Fraction; floats appear only in functions whose name starts with flt_
and are used only to steer the branch-and-bound (never as evidence).

Constants: V = 11689/2500, s = 3937/4000, d = V - 4s, h = s - d.
Periodic band grid G_per = union over k,l in Z of (ks+d,(k+1)s) x (ls+d,(l+1)s).
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D_ = V - 4 * S            # d = 3693/5000
H = S - D_                # h = 4913/20000
GAMMA = V - 4
assert D_ == Fr(3693, 5000) and H == Fr(4913, 20000) and GAMMA == Fr(1689, 2500)

# ---------------------------------------------------------------- pi and trig bounds
def _atan_inv_bounds(n, terms=40):
    """Enclosure of atan(1/n) for integer n >= 2 by the alternating series
    sum (-1)^k /((2k+1) n^(2k+1)); terms decrease, so consecutive partial sums bracket."""
    x = Fr(1, n)
    s_ = Fr(0)
    parts = []
    for k in range(terms):
        s_ += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        parts.append(s_)
    lo, hi = min(parts[-1], parts[-2]), max(parts[-1], parts[-2])
    return lo, hi

def pi_bounds():
    """Machin: pi = 16 atan(1/5) - 4 atan(1/239)."""
    a_lo, a_hi = _atan_inv_bounds(5)
    b_lo, b_hi = _atan_inv_bounds(239)
    return 16 * a_lo - 4 * b_hi, 16 * a_hi - 4 * b_lo

PI_LO, PI_HI = pi_bounds()
assert Fr(314159265358979, 10 ** 14) < PI_LO < PI_HI < Fr(314159265358980, 10 ** 14)

def sin_bounds(x, n=12):
    """Enclosure of sin x for rational 0 <= x <= 1: alternating Taylor series with
    decreasing terms; partial sums ending in a negative term are lower bounds."""
    assert 0 <= x <= 1
    terms = [(-1) ** k * x ** (2 * k + 1) / math.factorial(2 * k + 1) for k in range(n)]
    s1 = sum(terms[:-1]); s2 = s1 + terms[-1]
    return min(s1, s2), max(s1, s2)

def cos_bounds(x, n=12):
    assert 0 <= x <= 1
    terms = [(-1) ** k * x ** (2 * k) / math.factorial(2 * k) for k in range(n)]
    s1 = sum(terms[:-1]); s2 = s1 + terms[-1]
    return min(s1, s2), max(s1, s2)

def rad_bounds(deg):
    deg = Fr(deg)
    return deg * PI_LO / 180, deg * PI_HI / 180

def tan_lo_deg(deg):
    """Rational lower bound of tan(deg degrees), 0 <= deg <= 45 (tan increasing)."""
    tlo, _ = rad_bounds(deg)
    slo, _ = sin_bounds(tlo); _, chi = cos_bounds(tlo)
    return slo / chi

def tan_hi_deg(deg):
    _, thi = rad_bounds(deg)
    _, shi = sin_bounds(thi); clo, _ = cos_bounds(thi)
    return shi / clo

def w_bounds_deg(deg):
    """w = cos t + sin t is increasing on [0,pi/4]."""
    tlo, thi = rad_bounds(deg)
    return cos_bounds(tlo)[0] + sin_bounds(tlo)[0], cos_bounds(thi)[1] + sin_bounds(thi)[1]

# ---------------------------------------------------------------- polygons
def clip(poly, axis, val, keep_ge):
    """Sutherland-Hodgman clip of a convex polygon (list of (x,y)) by an axis line."""
    out = []
    n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        pin = (P[axis] >= val) if keep_ge else (P[axis] <= val)
        qin = (Q[axis] >= val) if keep_ge else (Q[axis] <= val)
        if pin:
            out.append(P)
        if pin != qin:
            t = (val - P[axis]) / (Q[axis] - P[axis])
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def area(poly):
    if len(poly) < 3:
        return 0
    a = 0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

def floor_div(a, b):
    """floor(a/b) for Fractions/ints (exact)."""
    q = Fr(a) / Fr(b)
    return q.numerator // q.denominator

def grid_area(poly, s=S, d=D_):
    """Exact area of poly cap G_per (poly convex, Fraction vertices)."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    k0 = floor_div(min(xs) - s, s); k1 = floor_div(max(xs), s)
    l0 = floor_div(min(ys) - s, s); l1 = floor_div(max(ys), s)
    tot = Fr(0)
    for k in range(k0, k1 + 1):
        Q = clip(clip(poly, 0, k * s + d, True), 0, (k + 1) * s, False)
        if len(Q) < 3:
            continue
        for l in range(l0, l1 + 1):
            R = clip(clip(Q, 1, l * s + d, True), 1, (l + 1) * s, False)
            if len(R) >= 3:
                tot += area(R)
    return tot

def flt_grid_area(poly, s=float(S), d=float(D_)):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    k0 = math.floor((min(xs) - s) / s); k1 = math.floor(max(xs) / s)
    l0 = math.floor((min(ys) - s) / s); l1 = math.floor(max(ys) / s)
    tot = 0.0
    for k in range(k0, k1 + 1):
        Q = clip(clip(poly, 0, k * s + d, True), 0, (k + 1) * s, False)
        if len(Q) < 3:
            continue
        for l in range(l0, l1 + 1):
            R = clip(clip(Q, 1, l * s + d, True), 1, (l + 1) * s, False)
            if len(R) >= 3:
                tot += area(R)
    return tot

# ---------------------------------------------------------------- inner rectangle
def pyth_dir(u):
    """Rational unit vector (cos phi, sin phi) with tan(phi/2) = u."""
    u = Fr(u)
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)

def tilt_cell_data(m1, m2, u):
    """For tilts t with tan t in [m1,m2] (0 <= m1 <= m2 <= 1) and the rational direction
    phi (tan(phi/2)=u, tan phi in [m1,m2] required): returns (c, sn, lam) with
    lam = 1/(1+TD), TD >= tan|t-phi| for all such t (tan(t-phi) is monotone in tan t)."""
    c, sn = pyth_dir(u)
    T = sn / c
    assert m1 <= T <= m2, "direction outside tilt cell"
    TD = max((T - m1) / (1 + m1 * T), (m2 - T) / (1 + m2 * T))
    lam = 1 / (1 + TD)
    return c, sn, lam

def inner_rect(cx, cy, rx, ry, c, sn, lam):
    """K = intersection over centres z in [cx-rx,cx+rx]x[cy-ry,cy+ry] of z + R_phi(lam*Q).
    Returns vertex list, or None if empty.  Half-widths along n1=(c,sn), n2=(-sn,c)."""
    a1 = lam / 2 - (rx * abs(c) + ry * abs(sn))
    a2 = lam / 2 - (rx * abs(sn) + ry * abs(c))
    if a1 <= 0 or a2 <= 0:
        return None
    n1 = (c, sn); n2 = (-sn, c)
    return [(cx + e1 * a1 * n1[0] + e2 * a2 * n2[0], cy + e1 * a1 * n1[1] + e2 * a2 * n2[1])
            for (e1, e2) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def box_areas(poly, s=S, d=D_):
    """Exact dict {(k,l): area(poly cap box_kl)} over boxes with positive area."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    k0 = floor_div(min(xs) - s, s); k1 = floor_div(max(xs), s)
    l0 = floor_div(min(ys) - s, s); l1 = floor_div(max(ys), s)
    out = {}
    for k in range(k0, k1 + 1):
        Q = clip(clip(poly, 0, k * s + d, True), 0, (k + 1) * s, False)
        if len(Q) < 3:
            continue
        for l in range(l0, l1 + 1):
            R = clip(clip(Q, 1, l * s + d, True), 1, (l + 1) * s, False)
            if len(R) >= 3:
                a = area(R)
                if a > 0:
                    out[(k, l)] = a
    return out

def flt_box_areas(poly, s=float(S), d=float(D_)):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    out = {}
    for k in range(math.floor((min(xs) - s) / s), math.floor(max(xs) / s) + 1):
        Q = clip(clip(poly, 0, k * s + d, True), 0, (k + 1) * s, False)
        if len(Q) < 3:
            continue
        for l in range(math.floor((min(ys) - s) / s), math.floor(max(ys) / s) + 1):
            R = clip(clip(Q, 1, l * s + d, True), 1, (l + 1) * s, False)
            if len(R) >= 3:
                a = area(R)
                if a > 1e-15:
                    out[(k, l)] = a
    return out

def in_diag_pair(S_):
    """S_ (set of boxes) is contained in a single box or in a diagonal / anti-diagonal pair."""
    if len(S_) <= 1:
        return True
    if len(S_) > 2:
        return False
    (a, b), (c, e) = sorted(S_)
    return abs(a - c) == 1 and abs(b - e) == 1

def in_line(S_):
    """S_ contained in one row or one column of boxes."""
    return len({k for k, l in S_}) <= 1 or len({l for k, l in S_}) <= 1
