"""Exact replay of every numerical constant quoted in SOLUTION.tex sections
sec:fivechain .. sec:complement (lines 708-1491), ff1-manuscript-audit.

Own kernel only (kernel_ta.py).  Each check prints PASS/FAIL; floats are for the eye.
Threshold angles are checked in the SAFE direction (Correction 8): a statement
"tilt > a deg" derived from "w > W" needs w(a deg) <= W, i.e. w_hi(a) <= W.
"""
from fractions import Fraction as F
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kernel_ta import w_enc, sin_enc, cos_enc, rad_enc

L0 = F(11689, 2500)
s = F(3937, 4000)
d = L0 - 4 * s
g = L0 - 4
D = s + d
results = []


def check(name, cond, extra=''):
    results.append((name, bool(cond)))
    print('[%s] %s %s' % ('PASS' if cond else 'FAIL', name, extra))


def f_of(w):
    return w - g * (w * w - 1)


def sqrt2_gt(q):   # sqrt2 > q  (q rational >= 0)
    return q * q < 2


def sqrt2_lt(q):
    return q * q > 2


# ---- sec:fivechain --------------------------------------------------------
w745 = w_enc(F(149, 20), 'deg')
lb745 = 2 + 3 / w745[1]
check('cor:sevenfortyfive 2+3/w(7.45deg) >= 4.675658464', lb745 >= F(4675658464, 10 ** 9), '(%.12f)' % lb745)
check('cor:sevenfortyfive  > L0 with margin >= 5.8e-5', lb745 - L0 >= F(58, 10 ** 6), '(%.3e)' % float(lb745 - L0))
w746 = w_enc(F(746, 100), 'deg')
check('at 7.46deg 2+3/w < L0 (sharp for the method)', 2 + 3 / w746[0] < L0)
w117 = w_enc(F(117, 10), 'deg')
w64 = w_enc(F(1, 64), 'rad')
cnt = 2 + 2 / w117[1] + 1 / w64[1]
check('cor:count instance delta=1/64, m=2, beta=11.7deg >= 4.676767 > L0', cnt >= F(4676767, 10 ** 6) and cnt > L0, '(%.9f)' % cnt)
w6 = w_enc(6, 'deg')
w77 = w_enc(F(77, 10), 'deg')
band = w6[0] + 1 / w6[0] + 3 / w77[1]      # w+1/w increasing for w >= 1
check('all-tilted [6,7.7]deg example >= 4.675666 > L0', band >= F(4675666, 10 ** 6) and band > L0, '(%.9f)' % band)

# ---- sec:threetilted: window width at (1/64 rad, 8 deg) is in ff1_replay.py -----

# ---- sec:twotilts ---------------------------------------------------------
x = F(1, 64)
ell_lb = 1 - x - x ** 2 / 2 - x ** 3 / 6
check('cor:onesixtyfour ell lower bound = 1548095/1572864', ell_lb == F(1548095, 1572864))
check('cor:onesixtyfour ell_lb - 3937/4000 = 451/196608000', ell_lb - s == F(451, 196608000))
ell_true_lo = cos_enc(x)[0] + sin_enc(x)[0] - sin_enc(2 * x)[1]
check('own enclosure ell(1/64) >= ell_lb', ell_true_lo >= ell_lb, '(%.12f)' % ell_true_lo)
check('L0/5 = 11689/12500 < s', L0 / 5 == F(11689, 12500) and L0 / 5 < s)
check('7071^2 = 49999041 < 2*5000^2', 7071 ** 2 == 49999041 and 7071 ** 2 < 2 * 5000 ** 2)
check('9/2 < L0 < 4 + 1/sqrt2', F(9, 2) < L0 and (L0 - 4) ** 2 < F(1, 2))
check('(2L0-4-sqrt2)/4 < s  <=>  sqrt2 > 2L0-4-4s = 7071/5000', 2 * L0 - 4 - 4 * s == F(7071, 5000) and sqrt2_gt(F(7071, 5000)))
# mechanism ceiling: ell(delta) > (2L0-4-sqrt2)/4 = 0.98424661..., delta < 0.8958548 deg; cannot exceed 0.896 deg
from math import isqrt
_r = isqrt(2 * 10 ** 80)
q_lo, q_hi = F(_r, 10 ** 40), F(_r + 1, 10 ** 40)
assert sqrt2_gt(q_lo) and sqrt2_lt(q_hi)
thr_lo, thr_hi = (2 * L0 - 4 - q_hi) / 4, (2 * L0 - 4 - q_lo) / 4
check('(2L0-4-sqrt2)/4 = 0.984246609... (manuscript prints 0.98424661..., last digit ROUNDED UP)',
      F(984246609, 10 ** 9) <= thr_lo and thr_hi < F(984246610, 10 ** 9), '(%.12f)' % thr_lo)


def ell_enc_deg(a):
    xl, xh = rad_enc(a, 'deg')
    lo = cos_enc(xh)[0] + sin_enc(xl)[0] - sin_enc(2 * xh)[1]
    hi = cos_enc(xl)[1] + sin_enc(xh)[1] - sin_enc(2 * xl)[0]
    return lo, hi


check('ell(0.896deg) < threshold (mechanism cannot reach 0.896deg)', ell_enc_deg(F(896, 1000))[1] < thr_lo)
check('ell(0.8958548deg) > threshold and ell(0.8958549deg) < threshold (digits of 0.8958548...)',
      ell_enc_deg(F(8958548, 10 ** 7))[0] > thr_hi and ell_enc_deg(F(8958549, 10 ** 7))[1] < thr_lo)
# 1/64 rad in degrees: 180/(64 pi)
from kernel_ta import PI_LO, PI_HI
deg64_lo, deg64_hi = F(180) / (64 * PI_HI), F(180) / (64 * PI_LO)
check('1/64 rad = 0.8952465...deg (> 0.895)', F(8952465, 10 ** 7) < deg64_lo and deg64_hi < F(8952466, 10 ** 7) and deg64_lo > F(895, 1000))
check('manuscript "1/64 radian = 0.89525 deg" is a ROUND-UP (0.89525 > true value)', F(89525, 10 ** 5) > deg64_hi,
      '(informational: must not be read as a certified threshold)')

# ---- sec:fifteen ----------------------------------------------------------
check('d = 3693/5000, gamma = 1689/2500, D = 34457/20000', d == F(3693, 5000) and g == F(1689, 2500) and D == F(34457, 20000))
check('4 < L0 < 5, 4s < L0 < 5s, 2 gamma > 1', 4 < L0 < 5 and 4 * s < L0 < 5 * s and 2 * g > 1)
check('(gamma+d)^2 = (7071/5000)^2 < 2', g + d == F(7071, 5000) and (g + d) ** 2 < 2)
W = F(121, 100)
f0 = f_of(W)
check('cor:thirteen f0 = 22411351/25000000', f0 == F(22411351, 25000000))
check('cor:thirteen 2f0-D = 437863/6250000 > 0', 2 * f0 - D == F(437863, 6250000))
check('cor:thirteen 1/W-(D-f0) = 152221/3025000000 > 0', 1 / W - (D - f0) == F(152221, 3025000000))
# "121/100 is within 4e-5 of the largest constant": g(W) = 1/W + f(W) - D changes sign before 1.21004
check('largest W for this argument < 121/100 + 4e-5', 1 / F(121004, 100000) + f_of(F(121004, 100000)) - D < 0
      and 2 * f_of(F(121004, 100000)) > D)
# angle arcsin(121/(100 sqrt2)) - pi/4 = 13.8259955...deg; safe statement "13.8259"
check('w(13.8259955deg) < 1.21 < w(13.8259956deg)', w_enc(F(138259955, 10 ** 7), 'deg')[1] < W < w_enc(F(138259956, 10 ** 7), 'deg')[0])
check('safe: w(13.8259deg) <= 1.21', w_enc(F(138259, 10 ** 4), 'deg')[1] <= W)
check('unsafe round-up 13.826deg exceeds threshold (Correction 8 control)', w_enc(F(13826, 1000), 'deg')[0] > W)
# remark: inf (f(w)+1/w) = 3/sqrt2 - gamma exceeds 2D-2 by more than 2e-5  <=>  3/sqrt2 > 2D-2+gamma+2e-5
qq = 2 * D - 2 + g + F(2, 10 ** 5)
check('remark: 3/sqrt2 - gamma - (2D-2) > 2e-5', F(9, 2) > qq * qq, '(9/2 > %.10f)' % float(qq * qq))
check('remark: axis-parallel partner also fails first alternative: sqrt2-gamma > D-1', sqrt2_gt(D - 1 + g))

# ---- sec:samecell ---------------------------------------------------------
q = F(141421356, 10 ** 8)
check('q = 141421356/10^8 < sqrt2', sqrt2_gt(q))
check('cor:samecell f(1041/1000)+q-gamma-D = 571691/2500000000', f_of(F(1041, 1000)) + q - g - D == F(571691, 2500000000))
check('cor:samecell 2f(6311/5000)-D = 2727731/31250000000', 2 * f_of(F(6311, 5000)) - D == F(2727731, 31250000000))
check('angle 2.4000...: w(2.40deg) < 1.041 < w(2.4001deg)', w_enc(F(24, 10), 'deg')[1] < F(1041, 1000) < w_enc(F(24001, 10000), 'deg')[0])
check('angle 18.1903...: w(18.1903deg) < 1.2622 < w(18.1904deg)', w_enc(F(181903, 10000), 'deg')[1] < F(6311, 5000) < w_enc(F(181904, 10000), 'deg')[0])
check('safe: w(18.19deg) <= 1.2622 and w(2.40deg) <= 1.041', w_enc(F(1819, 100), 'deg')[1] <= F(6311, 5000) and w_enc(F(24, 10), 'deg')[1] <= F(1041, 1000))
check('lem:corner d-2+2s = 7071/10000, 2*7071^2 = 99998082 < 10^8', d - 2 + 2 * s == F(7071, 10000) and 2 * 7071 ** 2 == 99998082 < 10 ** 8)
check('lem:corner margin sqrt2-(gamma+d) in (1.3e-5, 1.4e-5)', sqrt2_gt(g + d + F(13, 10 ** 6)) and sqrt2_lt(g + d + F(14, 10 ** 6)))
for r in (1, 2):
    check('lem:corner r=%d: (r+1)s+d-1-(r+gamma) = (3-r)(1-s) > 0, (r+1)s+d-(r+2) < 0' % r,
          (r + 1) * s + d - 1 - (r + g) == (3 - r) * (1 - s) > 0 and (r + 1) * s + d - (r + 2) < 0)
check('certificate range U = 41422/10^5 > tan(pi/8) = sqrt2-1', sqrt2_lt(1 + F(41422, 10 ** 5)))


# ---- sec:complement: pair witness (own chord computation, exact) ---------
def square(c, u):
    v = (-u[1], u[0])
    return [(c[0] + a * u[0] / 2 + b * v[0] / 2, c[1] + a * u[1] / 2 + b * v[1] / 2)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def hchord(P, y):
    xs = []
    for (x1, y1), (x2, y2) in zip(P, P[1:] + P[:1]):
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return max(xs) - min(xs)


def sat_gap(P, Q, axes):
    best = None
    for n in axes:
        p = [a * n[0] + b * n[1] for a, b in P]
        qv = [a * n[0] + b * n[1] for a, b in Q]
        gap = max(min(qv) - max(p), min(p) - max(qv))
        best = gap if best is None or gap > best else best
    return best


u1 = (F(21, 29), F(20, 29))
c1 = (F(4556719, 3364000), F(112277907, 33640000))
u2 = (F(21, 29), F(-20, 29))
c2 = (L0 - c1[0], c1[1])
P1, P2 = square(c1, u1), square(c2, u2)
yy = F(59, 20)
tot = hchord(P1, yy) + hchord(P2, yy)
axes = [(F(1), F(0)), (F(0), F(1)), u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])]
check('pair witness: chords at y=59/20 sum to 511433/400000 > gamma', tot == F(511433, 400000) and tot > g)
check('pair witness: contained in [0,L0]^2 and interiors disjoint (SAT gap > 0)',
      all(0 <= t <= L0 for P in (P1, P2) for pt in P for t in pt) and sat_gap(P1, P2, axes) > 0)
C = [(k * s + d, (k + 1) * s) for k in range(4)]
check('pair witness: y=59/20 lies in C_2 (a full row only because the missing row is r=3)', C[2][0] < yy < C[2][1])

# ---- E1 description in sec:complement (FLOAT, discovery/eye only) ---------
path = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *(['..'] * 5),
                                     'archive', 'legacy_workspace', 'candidate_data.json'))
dat = json.load(open(path))
import math
tilts = sorted(round(math.degrees(min(abs(math.atan2(float(q_['sin']), float(q_['cos']))) % (math.pi / 2),
                                       math.pi / 2 - abs(math.atan2(float(q_['sin']), float(q_['cos']))) % (math.pi / 2))), 3)
               for q_ in dat['squares'])
print('E1 tilts (deg, float, eye only):', tilts)
check('E1 description: ten tilt 0, seven near 36.6/39.8 deg (float, eye)',
      tilts.count(0.0) == 10 and all(abs(t - 36.624) < 0.01 or abs(t - 39.805) < 0.01 for t in tilts if t > 0))

nfail = sum(1 for _, ok in results if not ok)
print('DONE %d checks, %d FAIL' % (len(results), nfail))
sys.exit(1 if nfail else 0)
