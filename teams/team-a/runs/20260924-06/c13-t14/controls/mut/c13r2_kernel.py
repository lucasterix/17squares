"""c13r2_kernel.py -- exact arithmetic kernel of worker c13-residual-2 (own code; standard library only).

Everything here is exact (fractions.Fraction / integers).  Never run with python -O (assertions are part
of the checks).

* pi_bounds(): rational pi_lo < pi < pi_hi from Machin's formula with alternating-series bounds.
* tan_half_bounds(deg): rationals lo <= tan(deg*pi/360) <= hi for rational deg in (0, 90).
* Tilt: an interval of unsigned tilts {2*atan(tau): tau in [tau0, tau1]}, 0 <= tau0 <= tau1 <= tan(pi/8)
  (i.e. tilts in [0, 45 deg]); exact cos/sin at both ends (rational rotations).
* chord_lb(tilt, U): lower bound, valid for every tilt t of the interval and every offset |u| <= U, of the
  open chord of a unit square of tilt t cut by an axis-parallel line at distance u from its centre
  (Lemma CHORD of C13_RESIDUAL, re-derived in C13_RESIDUAL2.txt, Lemma K1).
* inner_rect(...): Lemma INNER (re-derived as Lemma K2): an exact rectangle contained in every unit square
  with centre in a box and signed tilt sigma*t, t in the interval.
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4 * s; h = s - d; gamma = V - 4
iota = (1 - s) / 2

def _atan_inv_bounds(n, terms=60):
    """bounds for atan(1/n), n >= 2 integer: alternating series sum (-1)^k /((2k+1) n^(2k+1))."""
    x = Fr(1, n); S = Fr(0); k = 0; term = x; sign = 1
    partial = []
    while k < terms:
        S += sign * term / (2 * k + 1)
        partial.append(S)
        k += 1; sign = -sign; term = term * x * x
    # consecutive partial sums bracket the limit (terms decrease monotonically to 0)
    a, b = partial[-2], partial[-1]
    return min(a, b), max(a, b)

def pi_bounds():
    a5lo, a5hi = _atan_inv_bounds(5)
    a239lo, a239hi = _atan_inv_bounds(239)
    lo = 16 * a5lo - 4 * a239hi
    hi = 16 * a5hi - 4 * a239lo
    assert lo < hi and Fr(314159, 100000) < lo and hi < Fr(314160, 100000)
    return lo, hi

PI_LO, PI_HI = pi_bounds()

def _sin_cos_bounds(x, terms=30):
    """x rational in [0, 1]: bounds for sin x and cos x from alternating Taylor series."""
    assert 0 <= x <= 1
    # sin: sum (-1)^k x^(2k+1)/(2k+1)!, terms decreasing for 0 <= x <= 1
    ps = []; S = Fr(0); term = x; k = 0
    while k < terms:
        S += term if k % 2 == 0 else -term
        ps.append(S); k += 1
        term = term * x * x / ((2 * k) * (2 * k + 1))
    slo, shi = min(ps[-2], ps[-1]), max(ps[-2], ps[-1])
    pc = []; C = Fr(0); term = Fr(1); k = 0
    while k < terms:
        C += term if k % 2 == 0 else -term
        pc.append(C); k += 1
        term = term * x * x / ((2 * k - 1) * (2 * k))
    clo, chi = min(pc[-2], pc[-1]), max(pc[-2], pc[-1])
    return slo, shi, clo, chi

def _round_down(x, den=2 ** 40):
    return Fr(math.floor(x * den), den)

def _round_up(x, den=2 ** 40):
    return Fr(math.ceil(x * den), den)

def tan_half_bounds(deg, den=2 ** 40):
    """rationals lo <= tan(deg*pi/360) <= hi, deg rational in (0, 90]."""
    deg = Fr(deg)
    assert 0 < deg <= 90
    xlo = deg * PI_LO / 360; xhi = deg * PI_HI / 360        # xlo <= x <= xhi, x = half angle in rad
    s1, _, _, c1 = _sin_cos_bounds(xlo)                      # sin(xlo) >= s1, cos(xlo) <= c1
    _, s2, c2, _ = _sin_cos_bounds(xhi)                      # sin(xhi) <= s2, cos(xhi) >= c2
    lo = s1 / c1                                             # <= tan(xlo) <= tan(x)
    hi = s2 / c2                                             # >= tan(xhi) >= tan(x)
    return _round_down(lo, den), _round_up(hi, den)

def rot(tau):
    tau = Fr(tau); q = 1 + tau * tau
    return (1 - tau * tau) / q, 2 * tau / q

TAN_PI8 = None
def _tan_pi8_upper():
    # tan(pi/8) = sqrt2 - 1; any tau <= 41/99 < sqrt2-1 gives a tilt < 45 deg.
    return Fr(41, 99)

class Tilt:
    """unsigned tilts t = 2 atan(tau), tau in [tau0, tau1]; requires tilt <= 45 deg (tau1 <= 41/99)."""
    __slots__ = ('tau0', 'tau1', 'c0', 's0', 'c1', 's1', 'w0', 'w1', 'invc0', 'sc1')
    def __init__(self, tau0, tau1):
        self.tau0 = Fr(tau0); self.tau1 = Fr(tau1)
        assert 0 <= self.tau0 <= self.tau1 <= _tan_pi8_upper()
        self.c0, self.s0 = rot(self.tau0); self.c1, self.s1 = rot(self.tau1)
        self.w0 = self.c0 + self.s0; self.w1 = self.c1 + self.s1
        self.invc0 = 1 / self.c0
        self.sc1 = self.s1 * self.c1
    def split(self):
        m = (self.tau0 + self.tau1) / 2
        return Tilt(self.tau0, m), Tilt(m, self.tau1)
    def __repr__(self):
        return 'Tilt(%s,%s)' % (self.tau0, self.tau1)

def chord_lb(T, U):
    """lower bound of the open chord of a unit square of tilt t in T at |offset| <= U (Lemma K1)."""
    if T.tau0 == 0:
        # t may be 0: chord is 1 for |u| < 1/2 (open), and for t>0 use the general bound with t0 -> 0;
        # the general formula with sin t1 cos t1 still bounds the sloped part; min with 1/cos t0 = 1.
        pass
    num = T.w0 / 2 - U
    if num <= 0:
        return Fr(0)
    if T.sc1 == 0:
        return T.invc0 if U < Fr(1, 2) else Fr(0)
    v = num / T.sc1
    return min(T.invc0, v)

def w_upper(T):
    return T.w1

def inner_rect(T, sigma, x0, x1, y0, y1):
    """Lemma K2 (INNER): returns (cx, cy, n1, n2, e1, e2) describing the closed rectangle
    {p : |n1.(p-c)| <= e1, |n2.(p-c)| <= e2} contained in every unit square with centre in
    [x0,x1]x[y0,y1] and signed tilt sigma*t, t in T; or None if empty.  n1, n2 are exact unit vectors."""
    taum = (T.tau0 + T.tau1) / 2
    cph, sph = rot(taum)
    tph = 2 * taum / (1 - taum * taum)                      # tan(phi)
    ta = 2 * T.tau0 / (1 - T.tau0 * T.tau0)                 # tan(t0)
    tb = 2 * T.tau1 / (1 - T.tau1 * T.tau1)                 # tan(t1)
    TD = max((tb - tph) / (1 + tb * tph), (tph - ta) / (1 + ta * tph))
    assert TD >= 0
    lam = 1 / (1 + TD)
    n1 = (cph, sigma * sph); n2 = (-sigma * sph, cph)
    rx = (x1 - x0) / 2; ry = (y1 - y0) / 2
    cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    e1 = lam / 2 - rx * abs(n1[0]) - ry * abs(n1[1])
    e2 = lam / 2 - rx * abs(n2[0]) - ry * abs(n2[1])
    if e1 <= 0 or e2 <= 0:
        return None
    return (cx, cy, n1, n2, e1, e2)

def rect_vertices(R):
    cx, cy, n1, n2, e1, e2 = R
    out = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        out.append((cx + a * e1 * n1[0] + b * e2 * n2[0], cy + a * e1 * n1[1] + b * e2 * n2[1]))
    return out

def in_open_rect(R, px, py):
    cx, cy, n1, n2, e1, e2 = R
    u = n1[0] * (px - cx) + n1[1] * (py - cy)
    v = n2[0] * (px - cx) + n2[1] * (py - cy)
    return -e1 < u < e1 and -e2 < v < e2

def rect_chord(R, c, vertical=False):
    """open chord of the open rectangle int R on the line y=c (or x=c if vertical): (lo, hi) or None."""
    cx, cy, n1, n2, e1, e2 = R
    if vertical:
        # swap coordinates
        cx, cy = cy, cx
        n1 = (n1[1], n1[0]); n2 = (n2[1], n2[0])
    # points (x, c): |n1x (x-cx) + n1y (c-cy)| < e1, |n2x (x-cx) + n2y (c-cy)| < e2
    lo = None; hi = None
    for (nx, ny, e) in ((n1[0], n1[1], e1), (n2[0], n2[1], e2)):
        off = ny * (c - cy)
        if nx == 0:
            if not (-e < off < e):
                return None
            continue
        a = (-e - off) / nx; b = (e - off) / nx
        if a > b: a, b = b, a
        a += cx; b += cx
        lo = a if lo is None else max(lo, a)
        hi = b if hi is None else min(hi, b)
    if lo is None or lo >= hi:
        return None
    return (lo, hi)

def rects_interiors_meet(R, S):
    """True iff the open rectangles int R and int S intersect (separating axis test, exact)."""
    PR = rect_vertices(R); PS = rect_vertices(S)
    for Q in (R, S):
        for n in (Q[2], Q[3]):
            a = [n[0] * x + n[1] * y for x, y in PR]
            b = [n[0] * x + n[1] * y for x, y in PS]
            if max(a) <= min(b) or max(b) <= min(a):
                return False
    return True

def lp_count(chords):
    """max number of pairwise disjoint open intervals of length >= 1 inside (0,V) minus the union of the
    given open intervals (which must lie in R): sum over free components of floor(length)."""
    ev = sorted(chords)
    cur = Fr(0); n = 0
    for a, b in ev:
        if a > cur:
            n += math.floor(min(a, V) - cur)
        cur = max(cur, b)
        if cur >= V:
            break
    if cur < V:
        n += math.floor(V - cur)
    return n
