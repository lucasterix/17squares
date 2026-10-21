"""rdz_kernel.py -- exact kernel of worker rd-zone-2 (Team A, run 20260923-03).

Own code (written from the definitions in RD_ZONE2.md; nothing imported from other workers).
Everything that enters a certificate is a fractions.Fraction or an int.

Contents
  constants V, S, D, H, O (RD_ZONE2.md Section 1)
  outward enclosures of pi, sin, cos, tan, w = cos + sin at rational degree arguments
  rational rotations from a half-angle tangent u: (c, sn) = ((1-u^2)/(1+u^2), 2u/(1+u^2))
  exact polygon clipping / area; exact band-weight integral I_W of a rational convex polygon
  exact probe count n_t(y) of Lemma PF for a rational rotation
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
H = S - D
O = D + H / 2
assert D == Fr(3693, 5000) and H == Fr(4913, 20000)

# ----------------------------------------------------------------- enclosures (outward)
def _atan_inv(n, terms=40):
    """bracket of atan(1/n) (n >= 2): alternating series with decreasing terms."""
    x = Fr(1, n); a = Fr(0); b = Fr(0)
    for k in range(terms):
        a = b
        b = b + (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
    return min(a, b), max(a, b)

def _down(x, den):
    return Fr(math.floor(x * den), den)

def _up(x, den):
    return Fr(math.ceil(x * den), den)

_a5 = _atan_inv(5); _a239 = _atan_inv(239)
PI_LO = _down(16 * _a5[0] - 4 * _a239[1], 10 ** 40)
PI_HI = _up(16 * _a5[1] - 4 * _a239[0], 10 ** 40)
assert Fr(314159265358979323846, 10 ** 20) < PI_LO < PI_HI < Fr(314159265358979323847, 10 ** 20)

def _series(x, even, n=18):
    """bracket of sin (even=False) or cos (even=True) at rational 0 <= x <= 1 (alternating,
    decreasing terms)."""
    assert 0 <= x <= 1
    a = Fr(0); b = Fr(0)
    for k in range(n):
        e = 2 * k + (0 if even else 1)
        a = b
        b = b + (-1) ** k * x ** e / math.factorial(e)
    return min(a, b), max(a, b)

def rad_bracket(deg):
    deg = Fr(deg); assert 0 <= deg <= 45
    return deg * PI_LO / 180, deg * PI_HI / 180

def tan_lo(deg):
    """rational <= tan(deg degrees), 0 <= deg <= 45."""
    lo = _down(rad_bracket(deg)[0], 10 ** 30)
    return _down(_series(lo, False)[0] / _series(lo, True)[1], 10 ** 20)

def tan_hi(deg):
    hi = _up(rad_bracket(deg)[1], 10 ** 30)
    return _up(_series(hi, False)[1] / _series(hi, True)[0], 10 ** 20)

def w_hi(deg):
    """rational >= cos t + sin t (increasing on [0, 45 deg])."""
    hi = _up(rad_bracket(deg)[1], 10 ** 30)
    return _up(_series(hi, True)[1] + _series(hi, False)[1], 10 ** 20)

def w_lo(deg):
    lo = _down(rad_bracket(deg)[0], 10 ** 30)
    return _down(_series(lo, True)[0] + _series(lo, False)[0], 10 ** 20)

# ----------------------------------------------------------------- rational rotations
def rot_from_u(u):
    """exact (cos, sin) of the angle 2 atan(u)."""
    u = Fr(u)
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)

def u_near_tan(T, maxden=10 ** 7):
    """rational half-angle tangent u >= 0 with tan(2 atan u) close to T >= 0 (float guidance only;
    the caller verifies what it needs exactly)."""
    Tf = float(T)
    uf = Tf / (1.0 + math.sqrt(1.0 + Tf * Tf))
    return Fr(uf).limit_denominator(maxden)

# ----------------------------------------------------------------- polygons
def clip(poly, axis, val, keep_ge):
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
    n = len(poly)
    if n < 3:
        return Fr(0)
    a = 0
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2

def square_poly(cx, cy, c, sn, a=Fr(1, 2)):
    """closed square {centre + x n1 + y n2 : |x|,|y| <= a}, n1 = (c, sn), n2 = (-sn, c)."""
    return [(cx + a * c - a * sn, cy + a * sn + a * c), (cx - a * c - a * sn, cy - a * sn + a * c),
            (cx - a * c + a * sn, cy - a * sn - a * c), (cx + a * c + a * sn, cy + a * sn - a * c)]

def band_integral(poly, X):
    """exact sum over band cells [D + iS, (i+1)S] x [D + jS, (j+1)S] (all integers i,j) and their
    m x m sub-cells of X[a][b] * area(poly n sub-cell) / H^2.  X: m x m nonnegative Fractions with
    mean 1, so one full band cell has integral 1 (a band weight in the sense of RD_AREA.txt)."""
    m = len(X)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = Fr(0)
    for i in range(math.floor((min(xs) - D) / S) - 1, math.floor((max(xs) - D) / S) + 1):
        bx = D + i * S
        if bx + H <= min(xs) or bx >= max(xs):
            continue
        P1 = clip(clip(poly, 0, bx, True), 0, bx + H, False)
        if len(P1) < 3:
            continue
        for j in range(math.floor((min(ys) - D) / S) - 1, math.floor((max(ys) - D) / S) + 1):
            by = D + j * S
            if by + H <= min(ys) or by >= max(ys):
                continue
            P2 = clip(clip(P1, 1, by, True), 1, by + H, False)
            if len(P2) < 3:
                continue
            for a in range(m):
                xa = bx + a * H / m
                Pa = clip(clip(P2, 0, xa, True), 0, xa + H / m, False)
                if len(Pa) < 3:
                    continue
                for b in range(m):
                    if X[a][b] == 0:
                        continue
                    yb = by + b * H / m
                    Pab = clip(clip(Pa, 1, yb, True), 1, yb + H / m, False)
                    if len(Pab) >= 3:
                        tot += X[a][b] * area(Pab)
    return tot / (H * H)

# ----------------------------------------------------------------- probe count n_t (Lemma PF)
GAMMA_NEAR = [(Fr(2 * i + 1, 2) * S, Fr(2 * j + 1, 2) * S) for i in (-2, -1, 0, 1) for j in (-2, -1, 0, 1)]

def n_count(y, c, sn):
    """n_t(y) = #{L in Gamma : y - L in int R_t Q0} for |y|_inf <= 1/2 (only the 16 lattice points
    listed can then contribute: any other L has |y - L|_inf >= 5S/2 - 1/2 > 1)."""
    yx, yy = y
    assert abs(yx) <= Fr(1, 2) and abs(yy) <= Fr(1, 2)
    cnt = 0
    for (Lx, Ly) in GAMMA_NEAR:
        a = yx - Lx; b = yy - Ly
        if abs(a * c + b * sn) < Fr(1, 2) and abs(-a * sn + b * c) < Fr(1, 2):
            cnt += 1
    return cnt
