"""Auditor's own exact kernel (xaudit-c14-hole-placement).  Written independently of the producer's
bga_kernel.py (not imported).  Certificates use fractions.Fraction only; floats appear only in
functions named flt_* and only steer the subdivision (acceptance is always exact).

Inner body (different from the producer's lambda-square): for a tan-interval [ma,mb] and a rational
T in it, with TD >= max|tan(t - atan T)| (rounded UP to a dyadic) and R <= sqrt(1+T^2) (rounded DOWN),
the octagon  O = { y : |l1| + TD|l2| <= R/2,  TD|l1| + |l2| <= R/2 },  l1 = y.(1,T), l2 = y.(-T,1),
is contained in R_t[-1/2,1/2]^2 for every t with tan t in [ma,mb]  (proof in REPORT.txt, Sec. B2).
Eroding each of the 8 half-planes g.y <= R/2 by the centre box [-r,r]^2 (support r(|g_x|+|g_y|))
gives a polygon K contained in T(t,z) for all (t,z) of the cell.
"""
from fractions import Fraction as Fr
from math import isqrt, floor, ceil, factorial
import math

V = Fr(11689, 2500); S = Fr(3937, 4000); D = V - 4 * S; H = S - D; GAM = V - 4
assert D == Fr(3693, 5000) and H == Fr(4913, 20000)
H2 = H * H

# ------------------------------------------------ pi via Euler: pi/4 = atan(1/2) + atan(1/3)
def _atan_recip(n, N=60):
    """atan(1/n) = sum_{k<N} (-1)^k/((2k+1) n^(2k+1)) + E, |E| <= 1/((2N+1) n^(2N+1))."""
    x = Fr(1, n); tot = Fr(0)
    for k in range(N):
        tot += Fr((-1) ** k, (2 * k + 1)) * x ** (2 * k + 1)
    err = x ** (2 * N + 1) / (2 * N + 1)
    return tot - err, tot + err

def _pi():
    a = _atan_recip(2); b = _atan_recip(3)
    return 4 * (a[0] + b[0]), 4 * (a[1] + b[1])
PI_LO, PI_HI = _pi()
assert Fr(3141592653589793, 10 ** 15) < PI_LO < PI_HI < Fr(3141592653589794, 10 ** 15)

def _sin_cos(x, N=16):
    """0 <= x <= 1: Taylor polynomials with Lagrange remainder |R| <= x^(m)/m! (m = next degree)."""
    assert 0 <= x <= 1
    ssum = sum(Fr((-1) ** k, factorial(2 * k + 1)) * x ** (2 * k + 1) for k in range(N))
    csum = sum(Fr((-1) ** k, factorial(2 * k)) * x ** (2 * k) for k in range(N))
    es = x ** (2 * N + 1) / factorial(2 * N + 1)
    ec = x ** (2 * N) / factorial(2 * N)
    return (ssum - es, ssum + es), (csum - ec, csum + ec)

def tan_lo_deg(deg):
    th = Fr(deg) * PI_LO / 180
    (sl, sh), (cl, ch) = _sin_cos(th)
    assert cl > 0 and sl >= 0
    return sl / ch

def tan_hi_deg(deg):
    th = Fr(deg) * PI_HI / 180
    (sl, sh), (cl, ch) = _sin_cos(th)
    assert cl > 0
    return sh / cl

def tan_range_deg(a, b, bits=44):
    """Rational [m1,m2] with m1 <= tan(a deg), m2 >= tan(b deg), dyadic (outward rounding)."""
    q = 1 << bits
    m1 = Fr(0) if Fr(a) == 0 else Fr(floor(tan_lo_deg(a) * q), q)
    m2 = Fr(ceil(tan_hi_deg(b) * q), q)
    return m1, m2

# ------------------------------------------------ tilt-cell data
def pick_T(ma, mb):
    mid = (ma + mb) / 2
    Q = 16
    while True:
        T = mid.limit_denominator(Q)
        if ma <= T <= mb:
            return T
        Q *= 4

def cell_data(ma, mb, bits=40):
    """Returns (T, TD, R) Fractions with ma<=T<=mb, TD >= max_{tan t in [ma,mb]} |tan(t-atan T)|,
    0 < R <= sqrt(1+T^2)."""
    T = pick_T(ma, mb)
    tdx = max((T - ma) / (1 + ma * T), (mb - T) / (1 + mb * T))
    q = 1 << bits
    TD = Fr(ceil(tdx * q), q)
    assert TD >= tdx >= 0
    X = 1 + T * T
    R = Fr(isqrt((X.numerator << (2 * bits)) // X.denominator), q)
    assert R > 0 and R * R <= X
    return T, TD, R

def octagon_normals(T, TD):
    """The 8 vectors g = alpha*(1,T) + beta*(-T,1)."""
    out = []
    for al, be in ((1, TD), (1, -TD), (-1, TD), (-1, -TD), (TD, 1), (-TD, 1), (TD, -1), (-TD, -1)):
        out.append((al - be * T, al * T + be))
    return out

def clip_half(P, g, rhs):
    """Keep {x : g.x <= rhs} of convex polygon P (exact if inputs are Fractions)."""
    out = []; n = len(P)
    if n == 0: return out
    vals = [g[0] * p[0] + g[1] * p[1] - rhs for p in P]
    for i in range(n):
        p = P[i]; q = P[(i + 1) % n]; fp = vals[i]; fq = vals[(i + 1) % n]
        if fp <= 0: out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    return out

def inner_body(cx, cy, r, T, TD, R, normals=None):
    """K = { x : g.(x-c) <= R/2 - r(|g_x|+|g_y|) for the 8 g }, as a vertex list (possibly empty)."""
    if normals is None: normals = octagon_normals(T, TD)
    P = [(cx - 1, cy - 1), (cx + 1, cy - 1), (cx + 1, cy + 1), (cx - 1, cy + 1)]
    for g in normals:
        e = R / 2 - r * (abs(g[0]) + abs(g[1]))
        P = clip_half(P, g, g[0] * cx + g[1] * cy + e)
        if len(P) < 3: return []
    return P

def clip_axis(P, ax, v, keep_ge):
    out = []; n = len(P)
    for i in range(n):
        p = P[i]; q = P[(i + 1) % n]
        fp = (v - p[ax]) if keep_ge else (p[ax] - v)   # keep when f <= 0
        fq = (v - q[ax]) if keep_ge else (q[ax] - v)
        if fp <= 0: out.append(p)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((p[0] + lam * (q[0] - p[0]), p[1] + lam * (q[1] - p[1])))
    return out

def shoelace(P):
    n = len(P)
    if n < 3: return 0
    a = 0
    for i in range(n):
        a += P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1]
    return abs(a) / 2

def box_areas(P, s=S, d=D, flo=math.floor):
    """{(k,l): area(P cap (ks+d,(k+1)s) x (ls+d,(l+1)s))} for all boxes with positive area."""
    out = {}
    if len(P) < 3: return out
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for k in range(flo(min(xs) / s) - 1, flo(max(xs) / s) + 1):
        Q = clip_axis(clip_axis(P, 0, k * s + d, True), 0, (k + 1) * s, False)
        if len(Q) < 3: continue
        for l in range(flo(min(ys) / s) - 1, flo(max(ys) / s) + 1):
            Rr = clip_axis(clip_axis(Q, 1, l * s + d, True), 1, (l + 1) * s, False)
            a = shoelace(Rr)
            if a > 0: out[(k, l)] = a
    return out

def in_one_or_diag(B):
    ks = sorted(B)
    if len(ks) <= 1: return True
    if len(ks) != 2: return False
    (a, b), (c, e) = ks
    return abs(a - c) == 1 and abs(b - e) == 1

def in_one_line(B):
    return len({k for k, _ in B}) <= 1 or len({l for _, l in B}) <= 1

# ------------------------------------------------ float mirror (steering only)
def flt_inner_body(cx, cy, r, T, TD, R):
    T = float(T); TD = float(TD); R = float(R)
    P = [(cx - 1, cy - 1), (cx + 1, cy - 1), (cx + 1, cy + 1), (cx - 1, cy + 1)]
    for al, be in ((1, TD), (1, -TD), (-1, TD), (-1, -TD), (TD, 1), (-TD, 1), (TD, -1), (-TD, -1)):
        g = (al - be * T, al * T + be)
        e = R / 2 - r * (abs(g[0]) + abs(g[1]))
        P = clip_half(P, g, g[0] * cx + g[1] * cy + e)
        if len(P) < 3: return []
    return P

def flt_box_areas(P):
    return {k: v for k, v in box_areas(P, float(S), float(D)).items() if v > 1e-12}
