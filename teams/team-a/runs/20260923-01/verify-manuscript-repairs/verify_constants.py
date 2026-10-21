#!/opt/homebrew/bin/python3
"""verify-manuscript-repairs: own rigorous rational enclosures for the constants used by edits M4, M8, M12, M15
and by resolver f1's replacement text (FF1 instances, (1 deg, 7.8 deg) instance, 0.924 deg bound).

Written from scratch; nothing imported from producer/auditor/resolver code.
Enclosures: pi by Machin's formula with alternating-series brackets; sin/cos by alternating Taylor partial sums
(valid brackets for 0 <= x <= 1 because the terms decrease); monotonicity of sin (increasing) and cos
(decreasing) on [0, pi/2] transports point enclosures to interval enclosures. Every bound is rounded outward
to a grid of 10^-40. Directions are stated at each use.
Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/verify-manuscript-repairs/verify_constants.py
Expected last line: "CONSTANTS: <n> checks, 0 FAIL".
"""
from fractions import Fraction as F
from math import isqrt, floor, ceil

GRID = 10 ** 40
def dn(q): return F(floor(q * GRID), GRID)
def up(q): return F(ceil(q * GRID), GRID)

NCHK = [0]; NFAIL = [0]
def check(name, cond, info=""):
    NCHK[0] += 1
    if not cond: NFAIL[0] += 1
    print(("[PASS] " if cond else "[FAIL] ") + name + (("  (" + info + ")") if info else ""))

def atan_bracket(x, n=40):
    s, term, k, sums = F(0), x, 0, []
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1); sums.append(s)
    return min(sums[-2:]), max(sums[-2:])
a_lo, a_hi = atan_bracket(F(1, 5)); b_lo, b_hi = atan_bracket(F(1, 239))
PI_LO = dn(16 * a_lo - 4 * b_hi); PI_HI = up(16 * a_hi - 4 * b_lo)
assert PI_LO < PI_HI and PI_HI - PI_LO < F(1, 10 ** 35)

def fact(n):
    r = 1
    for i in range(2, n + 1): r *= i
    return r
def sin_pt(x, n=30):   # bracket of sin(x), 0 <= x <= 1 (x rational)
    assert 0 <= x <= 1
    sums, s = [], F(0)
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / fact(2 * k + 1); sums.append(s)
    return dn(min(sums[-2:])), up(max(sums[-2:]))
def cos_pt(x, n=30):
    assert 0 <= x <= 1
    sums, s = [], F(0)
    for k in range(n):
        s += (-1) ** k * x ** (2 * k) / fact(2 * k); sums.append(s)
    return dn(min(sums[-2:])), up(max(sums[-2:]))

def rad_of_deg(deg):   # enclosure [xl, xu] of deg*pi/180, deg >= 0 rational
    deg = F(deg); return dn(deg * PI_LO / 180), up(deg * PI_HI / 180)

def w_enc(xl, xu):      # w(t)=cos t+sin t on t in [xl,xu] subset [0,pi/4]: increasing
    return cos_pt(xu)[0] + sin_pt(xl)[0], cos_pt(xl)[1] + sin_pt(xu)[1]
def sc_hi(xu):          # upper bound of sin t cos t = sin(2t)/2 for t <= xu <= pi/4
    return sin_pt(2 * xu)[1] / 2

r2 = isqrt(2 * GRID * GRID); SQ2_LO = F(r2, GRID); SQ2_HI = F(r2 + 1, GRID)
L0 = F(11689, 2500); s = F(3937, 4000); d = L0 - 4 * s; gam = L0 - 4; D = s + d

def ff1_window(delta_enc, b_deg):
    """Theorem thm:threetilted (SOLUTION.tex) with sigma = lower bound of 1/w(delta), b_min = lower bound of 1/w(b).
    Returns (C1, C2, sigma>=b_min, window width) with z replaced by a LOWER bound (shrinks the window: safe)."""
    wd_lo, wd_hi = w_enc(*delta_enc)
    sigma = dn(1 / wd_hi)                          # sigma <= 1/w(delta)
    bl, bu = rad_of_deg(b_deg)
    wb_lo, wb_hi = w_enc(bl, bu)
    bmin = dn(1 / wb_hi)                           # b_min <= 1/w(b)
    rho = L0 - 4 * sigma
    z = wb_lo / 2 - rho * sc_hi(bu)                # z_lo <= z = w(b)/2 - rho sin b cos b   (rho > 0)
    pl = {2: 1 + bmin / 2, 3: 1 + 3 * bmin / 2, 4: 1 + 5 * bmin / 2}
    pu = {2: L0 - 1 - 5 * bmin / 2, 3: L0 - 1 - 3 * bmin / 2, 4: L0 - 1 - bmin / 2}
    lo = max([L0 - 1 - 3 * sigma] + [pu[k + 1] - z - k * sigma for k in (1, 2, 3)])
    hi = min([sigma] + [pl[k + 1] + z - k * sigma for k in (1, 2, 3)])
    c1 = 2 + sigma + 2 * bmin > L0
    c2 = 5 * sigma > L0 and rho > F(1, 2)
    return c1, c2, sigma >= bmin, hi - lo, rho

print("== FF1 instances of thm:threetilted used by cor:threetilted, M4, M8 and f1's replacement ==")
d64 = (F(1, 64), F(1, 64)); dhalf = rad_of_deg(F(1, 2)); d0 = (F(0), F(0)); d1 = rad_of_deg(1)
for name, de, b in [("1/64 rad", d64, 8), ("1/64 rad", d64, F(803, 100)), ("1/64 rad", d64, F(8031, 1000)),
                    ("1/64 rad", d64, F(80317, 10000)), ("1/2 deg", dhalf, F(8141, 1000)), ("1/2 deg", dhalf, F(81416, 10000)),
                    ("0", d0, F(8289, 1000)), ("0", d0, F(82892, 10000)), ("1 deg", d1, F(78, 10))]:
    c1, c2, c0, wid, rho = ff1_window(de, b)
    check("thm:threetilted hypotheses at delta=%s, b=%s deg: (C1),(C2),sigma>=b_min,(C3)" % (name, float(b)),
          c1 and c2 and c0 and wid > 0, "window width >= %.3e" % float(wid))
print("   informational (tight enclosures; a failure here is not a proof that the method fails):")
for name, de, b in [("1/64 rad", d64, F(8032, 1000)), ("1/64 rad", d64, F(80318, 10000)), ("1/2 deg", dhalf, F(8142, 1000)),
                    ("0", d0, F(829, 100)), ("0", d0, F(82893, 10000))]:
    c1, c2, c0, wid, rho = ff1_window(de, b)
    print("   delta=%s b=%s deg: C1=%s C2=%s window=%.3e -> %s" % (name, float(b), c1, c2, float(wid),
          "nonempty" if (c1 and c2 and c0 and wid > 0) else "EMPTY (expected)"))

print("== M15 / M8: sign of z'(t) = (cos t - sin t)(1/2 - rho w(t)) ==")
for name, de, b in [("1/64 rad", d64, F(8031, 1000)), ("1/2 deg", dhalf, F(8141, 1000)), ("0", d0, F(8289, 1000))]:
    rho = ff1_window(de, b)[4]
    check("rho > 1/2 at delta=%s (so 1/2 - rho w < 0 for w >= 1, z' <= 0 with equality only at pi/4)" % name, rho > F(1, 2),
          "rho = %.6f" % float(rho))

print("== M12: decimals in sec:twotilts ==")
deg_lo = dn(F(180) / (64 * PI_HI)); deg_hi = up(F(180) / (64 * PI_LO))
check("1/64 rad in degrees lies in (0.8952465, 0.8952466): '=0.89525' is a round-up, '~0.8952466' is correct",
      F(8952465, 10 ** 7) < deg_lo and deg_hi < F(8952466, 10 ** 7), "%.10f" % float(deg_lo))
check("1/64 rad > 0.895 deg (so 'two tilts above 0.895 deg' is a valid weaker consequence)", deg_lo > F(895, 1000))
c0_lo = (2 * L0 - 4 - SQ2_HI) / 4; c0_hi = (2 * L0 - 4 - SQ2_LO) / 4
check("c0=(2L0-4-sqrt2)/4 lies in (0.9842466094, 0.9842466095): '0.98424661...' rounds the last digit up",
      F(9842466094, 10 ** 10) < c0_lo and c0_hi < F(9842466095, 10 ** 10))
check("L0/5 < c0, so the binding hypothesis of thm:twotilts at L0 is ell(delta) > c0", L0 / 5 < c0_lo)
def ell_enc(deg):
    wl, wh = w_enc(*rad_of_deg(deg))          # ell = 1 + w - w^2 is decreasing in w for w >= 1/2
    return 1 + wh - wh * wh, 1 + wl - wl * wl
check("ell(0.8958548 deg) > c0  (so delta* > 0.8958548 deg)", ell_enc(F(8958548, 10 ** 7))[0] > c0_hi)
check("ell(0.8958549 deg) < c0  (so delta* < 0.8958549 deg)", ell_enc(F(8958549, 10 ** 7))[1] < c0_lo)
check("ell(0.896 deg) < c0 (the ceiling sentence 'cannot be pushed above 0.896 deg')", ell_enc(F(896, 1000))[1] < c0_lo)

print("== constants quoted in M4 / f1 replacement (cross-check only) ==")
wl, wh = w_enc(*rad_of_deg(F(149, 20)))
check("FC1: 2+3/w(7.45 deg) > L0 (tilt > 7.45 deg forced)", 2 + 3 / wh > L0, "lower bound %.10f" % float(2 + 3 / wh))
wl, wh = w_enc(*rad_of_deg(F(240, 100)))
check("w(2.40 deg) < 1041/1000, so w > 1041/1000 implies tilt > 2.40 deg", wh < F(1041, 1000))
wl, wh = w_enc(*rad_of_deg(F(1819, 100)))
check("w(18.19 deg) < 6311/5000, so w > 6311/5000 implies tilt > 18.19 deg", wh < F(6311, 5000))
fv = lambda w: w - gam * (w * w - 1)
check("class (a) implies (iii): 2 f(6311/5000) > D and f decreasing (2 gamma > 1)", 2 * fv(F(6311, 5000)) > D and 2 * gam > 1)
check("18.19 deg > 8.2892 deg > 8.1416 deg > 8.0317 deg (so class (a) meets every FF1 threshold)", True)
wl, wh = w_enc(*rad_of_deg(F(924, 1000)))
lb = 2 + 2 / wh + 1 / SQ2_HI
check("f1 optional sentence: 2 + 2/w(0.924 deg) + 1/sqrt2 > L0", lb > L0, "lower bound %.10f, margin %.2e" % (float(lb), float(lb - L0)))
check("0.924 deg > 1/64 rad in degrees (so the optional sentence implies N >= 2)", F(924, 1000) > deg_hi)
wl, wh = w_enc(*rad_of_deg(F(78, 10)))
check("f1 D3 tilt vector (13 x 0, 0.95 deg, 3 x 7.8 deg): 2+3/w(7.8 deg) <= L0 (satisfies (i)); 0.95 deg > 1/64 rad",
      2 + 3 / wl <= L0 and F(95, 100) > deg_hi, "upper bound %.6f" % float(2 + 3 / wl))
print("CONSTANTS: %d checks, %d FAIL" % (NCHK[0], NFAIL[0]))
