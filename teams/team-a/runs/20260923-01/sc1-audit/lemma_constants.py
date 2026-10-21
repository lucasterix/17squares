"""sc1-audit: exact checks of every numerical fact used by SAME_CELL.tex Lemmas 1-2, the theorem's regime split
and the corollary (thresholds and the direction of their decimal rounding).  Fractions only; trig and pi by
alternating-series enclosures (partial sums of alternating series with decreasing terms bracket the value).
Replay: /opt/homebrew/bin/python3 lemma_constants.py      (prints PASS/FAIL per item, writes out/lemma_constants.json)
"""
import json, os
from fractions import Fraction as Fr
from math import isqrt

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4 * s; gam = V - 4; D = s + d; h = s - d
res = {}


def chk(name, cond, val=None):
    res[name] = {'pass': bool(cond), 'value': (str(val) if val is not None else None)}
    print(('PASS ' if cond else 'FAIL ') + name + ('' if val is None else ' : ' + str(val)))


def f(w):
    return w - gam * (w * w - 1)


# ---- sqrt2 bracket
N = 10 ** 40
SQ2_LO = Fr(isqrt(2 * N * N), N); SQ2_HI = SQ2_LO + Fr(1, N)
assert SQ2_LO ** 2 < 2 < SQ2_HI ** 2


# ---- pi enclosure via Machin: pi = 16 atan(1/5) - 4 atan(1/239); atan partial sums alternate.
def atan_bounds(x, terms=40):
    S = Fr(0); lo = hi = None
    parts = []
    for n in range(terms):
        S += (-1) ** n * x ** (2 * n + 1) / (2 * n + 1)
        parts.append(S)
    a, b = parts[-1], parts[-2]
    return min(a, b), max(a, b)


a5 = atan_bounds(Fr(1, 5)); a239 = atan_bounds(Fr(1, 239))
PI_LO = 16 * a5[0] - 4 * a239[1]; PI_HI = 16 * a5[1] - 4 * a239[0]
assert PI_LO < PI_HI and PI_HI - PI_LO < Fr(1, 10 ** 30)


def sin_bounds(x, terms=30):   # 0 <= x <= 1
    S = Fr(0); parts = []
    for n in range(terms):
        S += (-1) ** n * x ** (2 * n + 1) / _fact(2 * n + 1); parts.append(S)
    return min(parts[-1], parts[-2]), max(parts[-1], parts[-2])


def cos_bounds(x, terms=30):
    S = Fr(0); parts = []
    for n in range(terms):
        S += (-1) ** n * x ** (2 * n) / _fact(2 * n); parts.append(S)
    return min(parts[-1], parts[-2]), max(parts[-1], parts[-2])


def _fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def w_upper_at_degrees(deg):
    """rigorous upper bound of w(t)=cos t + sin t at t = deg degrees (0 <= t <= 45 deg); w increasing there,
    so evaluate the Taylor upper bounds at an upper bound of t."""
    t_hi = Fr(deg) * PI_HI / 180
    assert t_hi <= 1
    return cos_bounds(t_hi)[1] + sin_bounds(t_hi)[1]


def w_lower_at_degrees(deg):
    t_lo = Fr(deg) * PI_LO / 180
    return cos_bounds(t_lo)[0] + sin_bounds(t_lo)[0]


# ---- basic constants
chk('d = 3693/5000, gamma = 1689/2500, D = 34457/20000, h = 4913/20000',
    d == Fr(3693, 5000) and gam == Fr(1689, 2500) and D == Fr(34457, 20000) and h == Fr(4913, 20000))
chk('gamma + d = 7071/5000 < sqrt2  (7071^2 < 2*5000^2)', gam + d == Fr(7071, 5000) and 7071 ** 2 < 2 * 5000 ** 2)
chk('eps := sqrt2 - gamma - d > 0, lower bound', SQ2_LO - gam - d > 0, SQ2_LO - gam - d)
chk('f decreasing on [1,sqrt2]: 2*gamma > 1', 2 * gam > 1)
chk('min f = f(sqrt2) = sqrt2-gamma > d (every fat interval longer than every gap)', SQ2_LO - gam > d)
chk('gamma/2 < s (Lemma 1 reach)', gam / 2 < s)
chk('4<V<5, 4s<V<5s, d<s, s<=1', 4 < V < 5 and 4 * s < V < 5 * s and d < s and s <= 1)
# cor:packing scale condition (upstream, TKPG): l(1/64) >= 1 - t - t^2/2 - t^3/6 > s
t = Fr(1, 64)
chk('l(1/64) >= 1-t-t^2/2-t^3/6 = 1548095/1572864 > s (upstream scale condition)',
    1 - t - t * t / 2 - t ** 3 / 6 == Fr(1548095, 1572864) and Fr(1548095, 1572864) > s, Fr(1548095, 1572864) - s)
# band/window identities
for j in range(4):
    chk('C_%d subset B_%d: js+d-(j+gamma) = (4-j)(1-s) > 0 and (j+1)s <= j+1' % (j, j),
        j * s + d - (j + gam) == (4 - j) * (1 - s) and (j + 1) * s <= j + 1)
for r in (1, 2):
    chk('Lemma 2 window, r=%d: (r+1)s+d-1-(r+gamma) = (3-r)(1-s) > 0' % r,
        (r + 1) * s + d - 1 - (r + gam) == (3 - r) * (1 - s) and (3 - r) * (1 - s) > 0)
    chk('Lemma 2 window, r=%d: (r+1)s+d-(r+2) < 0' % r, (r + 1) * s + d - (r + 2) < 0)
chk('Lemma 2 final: V-2-2s = d-2+2s = 7071/10000', V - 2 - 2 * s == Fr(7071, 10000) and d - 2 + 2 * s == Fr(7071, 10000))
chk('Lemma 2 final: sqrt2 * 7071/10000 < 1  (2*7071^2 = 99998082 < 10^8)', 2 * 7071 ** 2 == 99998082 and 2 * 7071 ** 2 < 10 ** 8)
chk('Lemma 2 margin 1 - sqrt2*7071/10000 > 0 (lower bound)', 1 - SQ2_HI * Fr(7071, 10000) > 0, 1 - SQ2_HI * Fr(7071, 10000))
# TA1 same-band step: min(h,f1-d)+min(h,f2-d) > h whenever f1+f2 > D and f_i > d  (algebra: f1+f2-2d > D-2d = h)
chk('TA1 step: D - 2d = h', D - 2 * d == h)
# Lemma 1: sum of fat lengths > D = |[ks,(k+1)s+d]| forces intersection; union length > d
chk('Lemma 1: |[ks,(k+1)s+d]| = D', ((1 * s + s + d) - s) == D)

# ---- corollary
q2 = Fr(141421356, 10 ** 8)
W1 = Fr(1041, 1000); W2 = Fr(6311, 5000)
chk('Cor (a): f(1041/1000) + q2 - gamma - D = 571691/2500000000 > 0 (q2 < sqrt2)',
    q2 ** 2 < 2 and f(W1) + q2 - gam - D == Fr(571691, 2500000000) and f(W1) + q2 - gam - D > 0, f(W1) + q2 - gam - D)
chk('Cor (b): 2 f(6311/5000) - D = 2727731/31250000000 > 0', 2 * f(W2) - D == Fr(2727731, 31250000000) and 2 * f(W2) - D > 0,
    2 * f(W2) - D)
chk('Cor (b) improves cor:thirteen: 6311/5000 > 121/100', W2 > Fr(121, 100))
# optimal widths (enclosures): w* solves f(w) = D - (sqrt2 - gamma); w** solves f(w) = D/2.
def root_bracket(target):
    lo, hi = Fr(1), Fr(141421357, 10 ** 8)          # f decreasing: f(lo) >= target >= f(hi) required
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(mid) > target:
            lo = mid
        else:
            hi = mid
    return lo, hi
ws = root_bracket(D - (SQ2_HI - gam))      # target lower than true -> root larger; use as upper enclosure side
ws2 = root_bracket(D - (SQ2_LO - gam))
wss = root_bracket(D / 2)
chk('Cor (a) is below the optimum: 1041/1000 < w* (w* in [%.8f, %.8f])' % (float(ws2[0]), float(ws[1])), W1 < ws2[0])
chk('Cor (b) is below the optimum: 6311/5000 < w** (w** in [%.8f, %.8f])' % (float(wss[0]), float(wss[1])), W2 < wss[0])
# angle conversions: tilt > T deg  follows from  w > W  iff  w(T deg) <= W  (w increasing on [0,45 deg])
wu240 = w_upper_at_degrees(Fr(240, 100)); wu1819 = w_upper_at_degrees(Fr(1819, 100))
chk('Cor (a) degrees: w(2.40 deg) <= 1041/1000 (so tilt > 2.40 deg is rounded DOWN)', wu240 <= W1, float(W1 - wu240))
chk('Cor (b) degrees: w(18.19 deg) <= 6311/5000 (so tilt > 18.19 deg is rounded DOWN)', wu1819 <= W2, float(W2 - wu1819))
# how close are the stated decimals to the thresholds actually proved?  bracket the exact angle of W1, W2
def deg_of_width(W):
    lo, hi = Fr(0), Fr(45)
    for _ in range(60):
        mid = (lo + hi) / 2
        if w_upper_at_degrees(mid) <= W:
            lo = mid                 # w(mid) <= W  => angle(W) >= mid
        elif w_lower_at_degrees(mid) > W:
            hi = mid
        else:
            break
    return lo, hi
a1 = deg_of_width(W1); a2 = deg_of_width(W2)
chk('angle(1041/1000) in [%.6f, %.6f] deg; next decimal 2.41 would be an overclaim' % (float(a1[0]), float(a1[1])),
    a1[1] < Fr(241, 100) and a1[0] >= Fr(240, 100))
chk('angle(6311/5000) in [%.6f, %.6f] deg; next decimal 18.20 would be an overclaim' % (float(a2[0]), float(a2[1])),
    a2[1] < Fr(1820, 100) and a2[0] >= Fr(1819, 100))
# the report's comment in corollary_constants.py says "about 18.17 deg" and "about 2.41 deg" (comments only); record
chk('producer comment "(about 2.41 deg)" for W1 is an overstatement of the angle (true < 2.41)', a1[1] < Fr(241, 100))

os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'), exist_ok=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'lemma_constants.json'), 'w'), indent=1)
print('LEMMA CONSTANTS:', 'PASS' if all(v['pass'] for v in res.values()) else 'FAIL', '(%d items)' % len(res))
