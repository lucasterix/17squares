"""cons-check-cons-infl: independent reconstruction of numeric originals (not the producer's exporter).

For a numeric record (floats as 17-digit strings; each string is read as the EXACT binary64 value it
denotes, because the runner computed with that double):
  * angles: theta reduced modulo pi/2 exactly (pi to 90 digits by Machin's formula, Decimal arithmetic),
    then t = tan(r/2) rationalised (denominator <= 10^24), cos = (1-t^2)/(1+t^2), sin = 2t/(1+t^2)
    (exact rational rotation);
  * centres and L0 exact rationals (unit-container records: centre/side and L0 = 1/side);
  * the MINIMAL uniform dilation k* >= 1 (centres and L scaled by k, squares unchanged) that makes the
    rational configuration admissible, in closed form:
        walls: k >= h/x, k >= h/(L0-x) (same for y),  h = (|cos|+|sin|)/2;
        pairs: k >= min over the four edge normals n of (h_i(n)+h_j(n)) / |n.(c_j-c_i)|;
  * L* = k* L0, the dilated configuration re-checked by own_exact_check.check_squares, and L* compared
    with U by own_exact_check.compare_U.
This decides the reconstructed rational configuration only; it is not a statement about nearby packings.
"""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
import json
import own_exact_check as C

getcontext().prec = 90


def _atan_inv(x):  # arctan(1/x), Decimal
    x = D(x); x2 = x * x; term = 1 / x; s = term; k = 1; sign = -1
    eps = D(10) ** (-(getcontext().prec + 2))
    while True:
        term = term / x2
        t = term / (2 * k + 1)
        if t < eps:
            break
        s += sign * t; sign = -sign; k += 1
    return s


PI = 4 * (4 * _atan_inv(5) - _atan_inv(239))
HALF_PI = PI / 2


def dec_of_double(sv):
    fr = F(float(sv))  # exact binary64 value
    return D(fr.numerator) / D(fr.denominator), fr


def sin_cos(r):
    s = D(0); c = D(0); term = D(1); k = 0
    eps = D(10) ** (-(getcontext().prec + 2))
    # c = sum (-1)^k r^(2k)/(2k)!, s = sum (-1)^k r^(2k+1)/(2k+1)!
    tc = D(1); ts = r
    while abs(tc) > eps or abs(ts) > eps:
        c += tc; s += ts
        tc = -tc * r * r / ((2 * k + 1) * (2 * k + 2))
        ts = -ts * r * r / ((2 * k + 2) * (2 * k + 3))
        k += 1
    return s, c


def rational_rotation(theta_str):
    th, _ = dec_of_double(theta_str)
    q = (th / HALF_PI).to_integral_value()
    r = th - q * HALF_PI
    s, c = sin_cos(r)
    t = s / (1 + c)  # tan(r/2)
    tr = F(t).limit_denominator(10 ** 24)
    den = 1 + tr * tr
    return (1 - tr * tr) / den, 2 * tr / den, float(r)


def min_dilation(L0, sq):
    k = F(1)
    for (x, y, c, s) in sq:
        h = (abs(c) + abs(s)) / 2
        for m in (x, y, L0 - x, L0 - y):
            if m <= 0:
                raise ValueError('centre outside')
            if h / m > k:
                k = h / m
    for i in range(len(sq)):
        xi, yi, ci, si = sq[i]
        for j in range(i + 1, len(sq)):
            xj, yj, cj, sj = sq[j]
            dx, dy = xj - xi, yj - yi
            best = None
            for n in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                p = abs(n[0] * dx + n[1] * dy)
                need = C._half_extent(n, ci, si) + C._half_extent(n, cj, sj)
                if p == 0:
                    continue
                kk = need / p
                if best is None or kk < best:
                    best = kk
            if best is None:
                raise ValueError('coincident centres')
            if best > k:
                k = best
    return k


def decide(L0, sq):
    k = min_dilation(L0, sq)
    Ls = k * L0
    dil = [(k * x, k * y, c, s) for (x, y, c, s) in sq]
    chk = C.check_squares(Ls, dil)
    cmp = C.compare_U(Ls) if chk['geometry'] == 'PASS' else None
    return {'k_minus_1': float(k - 1), 'L0_float': float(L0), 'Lstar': Ls, 'Lstar_float': float(Ls),
            'geometry_after': chk['geometry'], 'min_pair_after': float(chk['min_pair']),
            'min_wall_after': float(chk['min_wall']), 'cmpU': cmp}


def from_raw_container(rc):
    side = F(float(rc['side']))
    L0 = 1 / side
    sq = []
    maxabs = 0.0
    for q in rc['squares']:
        c, s, r = rational_rotation(q['theta'])
        maxabs = max(maxabs, abs(float(q['theta'])))
        sq.append((F(float(q['x'])) / side, F(float(q['y'])) / side, c, s))
    return L0, sq, maxabs


def from_L_config(cfg):
    L0 = F(float(cfg['L']))
    sq = []
    maxabs = 0.0
    for q in cfg['squares']:
        c, s, r = rational_rotation(q['theta'])
        maxabs = max(maxabs, abs(float(q['theta'])))
        sq.append((F(float(q['x'])), F(float(q['y'])), c, s))
    return L0, sq, maxabs
