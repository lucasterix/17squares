#!/opt/homebrew/bin/python3
"""Independent exact re-check of the constants and thresholds of SOLUTION.tex lines 708-1491.

Resolver ff1-manuscript-audit-f0 (Team A, run 20260923-01). Own kernel; nothing is imported from the
auditor's or the producers' code. All decisions are Fraction comparisons. Transcendental quantities
are enclosed as follows (enclosure directions are stated in each helper):
  * pi: Machin's formula pi = 16 atan(1/5) - 4 atan(1/239); atan(x) for 0<x<1 is an alternating series
    with decreasing terms, so consecutive partial sums bracket it.
  * sin x, cos x for rational 0 <= x <= 1: alternating Taylor series with decreasing terms; consecutive
    partial sums bracket the value.
  * An angle of q degrees is the radian interval [q*pi_lo/180, q*pi_hi/180].
  * w(t) = cos t + sin t and sin 2t are increasing on [0, pi/4], so on a radian interval [xl, xh]
    w >= cos_lo(xl) + sin_lo(xl) and w <= cos_hi(xh) + sin_hi(xh); sin 2t <= sin_hi(2 xh).
  * ell(t) = 1 + w - w^2 is decreasing in w for w > 1/2.
All enclosures are rounded OUTWARD (lower ends down, upper ends up) to denominator 10^40.
Replay: /opt/homebrew/bin/python3 check_constants.py   (expected last line: DONE <n> checks, 0 FAIL)
"""
from fractions import Fraction as F
import math

DEN = 10**40


def down(x):
    return F(math.floor(x * DEN), DEN)


def up(x):
    return F(math.ceil(x * DEN), DEN)


def atan_bounds(x, terms=60):
    s, prev, p = F(0), None, x
    lo = hi = None
    for n in range(terms):
        t = p / (2 * n + 1)
        prev = s
        s = s + t if n % 2 == 0 else s - t
        p *= x * x
    # last two partial sums bracket the value
    lo, hi = min(prev, s), max(prev, s)
    return down(lo), up(hi)


a5 = atan_bounds(F(1, 5))
a239 = atan_bounds(F(1, 239))
PI_LO = down(16 * a5[0] - 4 * a239[1])
PI_HI = up(16 * a5[1] - 4 * a239[0])


def sin_bounds(x, terms=30):
    assert 0 <= x <= 1
    s, prev, t = F(0), F(0), x
    for n in range(terms):
        prev = s
        s = s + t if n % 2 == 0 else s - t
        t = t * x * x / ((2 * n + 2) * (2 * n + 3))
    return down(min(prev, s)), up(max(prev, s))


def cos_bounds(x, terms=30):
    assert 0 <= x <= 1
    s, prev, t = F(0), F(0), F(1)
    for n in range(terms):
        prev = s
        s = s + t if n % 2 == 0 else s - t
        t = t * x * x / ((2 * n + 1) * (2 * n + 2))
    return down(min(prev, s)), up(max(prev, s))


def deg(q):
    q = F(q)
    return down(q * PI_LO / 180), up(q * PI_HI / 180)


def w_int(X):
    xl, xh = X
    return cos_bounds(xl)[0] + sin_bounds(xl)[0], cos_bounds(xh)[1] + sin_bounds(xh)[1]


def sin2_hi(X):
    return sin_bounds(2 * X[1])[1]


def ell_int(X):
    wl, wh = w_int(X)
    return 1 + wh - wh * wh, 1 + wl - wl * wl


# sqrt2 enclosure, checked by squaring
SQ2_LO = F(1414213562373095048, 10**18)
SQ2_HI = F(1414213562373095049, 10**18)
assert SQ2_LO ** 2 < 2 < SQ2_HI ** 2

L0 = F(11689, 2500)
s = F(3937, 4000)
d = L0 - 4 * s
gamma = L0 - 4
D = s + d

N = 0
FAIL = 0


def check(name, ok, info=""):
    global N, FAIL
    N += 1
    if not ok:
        FAIL += 1
    print(("[PASS] " if ok else "[FAIL] ") + name + (("  (" + info + ")") if info else ""))


def f_(w):
    return w - gamma * (w * w - 1)


def fl(x, k=12):
    return format(float(x), "." + str(k) + "g")


check("pi enclosure width < 1e-30", PI_HI - PI_LO < F(1, 10**30), fl(PI_LO, 20))

# ---- scale constants
check("d = 3693/5000, gamma = 1689/2500, D = 34457/20000",
      d == F(3693, 5000) and gamma == F(1689, 2500) and D == F(34457, 20000))
check("4 < L0 < 5, 4s < L0 < 5s, 2 gamma > 1, s > gamma/2",
      4 < L0 < 5 and 4 * s < L0 < 5 * s and 2 * gamma > 1 and s > gamma / 2)
check("(gamma+d)^2 < 2, i.e. sqrt2 - gamma > d", (gamma + d) ** 2 < 2)

# ---- FC1: cor:sevenfortyfive
wl, wh = w_int(deg(F(149, 20)))
lb745 = 2 + 3 / wh
check("FC1: 2+3/w(7.45 deg) >= 4.675658464 > L0, margin >= 5.8e-5",
      lb745 >= F(4675658464, 10**9) and lb745 - L0 >= F(58, 10**6), fl(lb745))
wl, wh = w_int(deg(F(746, 100)))
check("FC1 sharpness: 2+3/w(7.46 deg) < L0", 2 + 3 / wl < L0, fl(2 + 3 / wl))

# ---- cor:count instance and [6,7.7] example
d64 = (F(1, 64), F(1, 64))
w64l, w64h = w_int(d64)
wbl, wbh = w_int(deg(F(117, 10)))
v = 2 + 2 / wbh + 1 / w64h
check("cor:count delta=1/64,m=2,beta=11.7deg: bound >= 4.676767 > L0", v >= F(4676767, 10**6), fl(v))
a_l, a_h = w_int(deg(6))
b_l, b_h = w_int(deg(F(77, 10)))
v = a_l + 1 / a_l + 3 / b_h
check("all-tilted [6,7.7] deg: w+1/w+3/w >= 4.675666 > L0", v >= F(4675666, 10**6), fl(v))


# ---- FF1: thm:threetilted conditions (C1)-(C3) with sigma>=b_min
def ff1(delta, b_deg):
    """delta: radian interval or None (delta=0). Returns (ok, window_width, details)."""
    if delta is None:
        sigma = F(1)
    else:
        sigma = down(1 / w_int(delta)[1])          # sigma <= 1/w(delta)
    B = deg(b_deg)
    bwl, bwh = w_int(B)
    bmin = down(1 / bwh)                           # bmin <= 1/w(b)
    rho = L0 - 4 * sigma
    z = bwl / 2 - rho * sin2_hi(B) / 2             # z_lo <= z(b) = w(b)/2 - rho sin b cos b  (rho>0)
    c1 = 2 + sigma + 2 * bmin > L0
    c2 = 5 * sigma > L0 and rho > F(1, 2)
    plo = [1 + F(j, 2) * bmin for j in (1, 3, 5)]
    phi = [L0 - 1 - F(j, 2) * bmin for j in (5, 3, 1)]
    lo = max([L0 - 1 - 3 * sigma] + [phi[k - 1] - z - k * sigma for k in (1, 2, 3)])
    hi = min([sigma] + [plo[k - 1] + z - k * sigma for k in (1, 2, 3)])
    ok = c1 and c2 and sigma >= bmin and lo < hi and z > 0
    return ok, hi - lo, (sigma, bmin, rho, z)


half = deg(F(1, 2))
for name, dl, b in [("delta=1/64 rad, b=8 deg", d64, 8),
                    ("delta=1/64 rad, b=8.031 deg", d64, F(8031, 1000)),
                    ("delta=1/2 deg, b=8.141 deg", half, F(8141, 1000)),
                    ("delta=0, b=8.289 deg", None, F(8289, 1000))]:
    ok, width, det = ff1(dl, b)
    check("FF1 (C1)-(C3), sigma>=b_min: " + name, ok, "window width " + fl(width, 4))
ok, width, _ = ff1(d64, 8)
check("FF1 window at (1/64 rad, 8 deg) is about 1.1e-3", F(105, 10**5) < width < F(115, 10**5), fl(width, 4))
ok, width, _ = ff1(d64, F(803, 100))
check("FF1 window at (1/64 rad, 8.03 deg) exactly: about 5.8e-5 (M8 remark)", ok and F(5, 10**5) < width < F(7, 10**5), fl(width, 4))

# rounding-direction controls: the next printed digit fails with the same rationals (method threshold)
for name, dl, b in [("delta=1/64 rad, b=8.032 deg", d64, F(8032, 1000)),
                    ("delta=1/2 deg, b=8.142 deg", half, F(8142, 1000)),
                    ("delta=0, b=8.290 deg", None, F(829, 100))]:
    ok, width, _ = ff1(dl, b)
    check("control (method, not a theorem): (C3) empty at " + name, not ok, "lo-hi " + fl(-width, 4))

# ---- cor:onesixtyfour
x = F(1, 64)
ell_lb = 1 - x - x * x / 2 - x ** 3 / 6
check("ell(1/64) series bound = 1548095/1572864", ell_lb == F(1548095, 1572864))
check("1548095/1572864 - 3937/4000 = 451/196608000", ell_lb - s == F(451, 196608000))
el, eh = ell_int(d64)
check("own enclosure: ell(1/64) >= 1548095/1572864", el >= ell_lb, fl(el))
check("L0/5 = 11689/12500 < s", L0 / 5 == F(11689, 12500) and L0 / 5 < s)
check("7071^2 = 49999041 < 50000000 = 2*5000^2", 7071 ** 2 == 49999041 < 2 * 5000 ** 2)
check("9/2 < L0 < 4 + 1/sqrt2", F(9, 2) < L0 and L0 - 4 < 1 / SQ2_HI)

# ---- M12 decimals
deg64_lo, deg64_hi = down(180 / (64 * PI_HI)), up(180 / (64 * PI_LO))
check("1/64 rad in degrees lies in (0.8952465, 0.8952466)", F(8952465, 10**7) < deg64_lo and deg64_hi < F(8952466, 10**7),
      fl(deg64_lo, 12))
check("M12: printed 0.89525 deg EXCEEDS 1/64 rad (round-up; not a safe lower threshold)", F(89525, 10**5) > deg64_hi)
check("0.895 deg and 0.89524 deg are safe lower roundings of 1/64 rad",
      F(895, 1000) < deg64_lo and F(89524, 10**5) < deg64_lo)
c0_lo = (2 * L0 - 4 - SQ2_HI) / 4
c0_hi = (2 * L0 - 4 - SQ2_LO) / 4
check("c0=(2L0-4-sqrt2)/4 in (0.9842466094, 0.9842466095)", F(9842466094, 10**10) < c0_lo and c0_hi < F(9842466095, 10**10),
      fl(c0_lo, 14))
check("M12: printed '0.98424661...' exceeds c0 (last digit rounded up)", F(98424661, 10**8) > c0_hi)
l1 = ell_int(deg(F(8958548, 10**7)))
l2 = ell_int(deg(F(8958549, 10**7)))
check("delta*: ell(0.8958548 deg) > c0 > ell(0.8958549 deg), so delta* = 0.8958548...deg",
      l1[0] > c0_hi and l2[1] < c0_lo)
check("ceiling remark: ell(0.896 deg) < c0 (mechanism cannot reach 0.896 deg)", ell_int(deg(F(896, 1000)))[1] < c0_lo)

# ---- cor:thirteen
W = F(121, 100)
f0 = f_(W)
check("cor:thirteen f0 = 22411351/25000000", f0 == F(22411351, 25000000))
check("2 f0 - D = 437863/6250000 > 0", 2 * f0 - D == F(437863, 6250000))
check("1/W - (D - f0) = 152221/3025000000 > 0", 1 / W - (D - f0) == F(152221, 3025000000))
check("13.8259 deg is a safe lower rounding: w(13.8259 deg) < 121/100", w_int(deg(F(138259, 10**4)))[1] < W)
check("Correction 8 control: 13.826 deg would be unsafe: w(13.826 deg) > 121/100", w_int(deg(F(13826, 1000)))[0] > W)
check("remark: 3/sqrt2 - gamma - (2D-2) > 2e-5", 3 / SQ2_HI - gamma - (2 * D - 2) > F(2, 10**5),
      fl(3 / SQ2_HI - gamma - (2 * D - 2)))

# ---- cor:samecell
q = F(141421356, 10**8)
check("q = 141421356/10^8 < sqrt2", q * q < 2)
check("f(1041/1000) + q - gamma - D = 571691/2500000000", f_(F(1041, 1000)) + q - gamma - D == F(571691, 2500000000))
check("2 f(6311/5000) - D = 2727731/31250000000", 2 * f_(F(6311, 5000)) - D == F(2727731, 31250000000))
check("f decreasing on [1,sqrt2]: f'(w)=1-2 gamma w <= 1-2 gamma < 0", 1 - 2 * gamma < 0)
check("2.40 deg safe: w(2.40 deg) < 1041/1000", w_int(deg(F(240, 100)))[1] < F(1041, 1000),
      fl(F(1041, 1000) - w_int(deg(F(240, 100)))[1], 4))
check("18.19 deg safe: w(18.19 deg) < 6311/5000", w_int(deg(F(1819, 100)))[1] < F(6311, 5000),
      fl(F(6311, 5000) - w_int(deg(F(1819, 100)))[1], 4))

# ---- lem:corner and certificate constants
check("lem:corner: d-2+2s = L0-2-2s = 7071/10000", d - 2 + 2 * s == F(7071, 10000))
check("lem:corner: 2*7071^2 = 99998082 < 10^8", 2 * 7071 ** 2 == 99998082 < 10 ** 8)
for r in (1, 2):
    check("lem:corner r=%d: (r+1)s+d-1-(r+gamma) = (3-r)(1-s) > 0 and (r+1)s+d < r+2" % r,
          (r + 1) * s + d - 1 - (r + gamma) == (3 - r) * (1 - s) > 0 and (r + 1) * s + d < r + 2)
m_lo, m_hi = SQ2_LO - (gamma + d), SQ2_HI - (gamma + d)
check("lem:corner margin sqrt2-(gamma+d) in (1.3e-5, 1.4e-5)", F(13, 10**6) < m_lo and m_hi < F(14, 10**6), fl(m_lo, 6))
check("certificate range U = 41422/10^5 > tan(pi/8) = sqrt2 - 1", F(41422, 10**5) > SQ2_HI - 1)
check("certificate: sqrt2/2 < 3/4 (Lipschitz term of W is safe)", SQ2_HI / 2 < F(3, 4))

print("DONE %d checks, %d FAIL" % (N, FAIL))
