#!/usr/bin/env python3
"""Exact (Fraction) checks for manuscript edit M12, SOLUTION.tex lines 1065 and 1082-1083.

Resolver: verify-manuscript-repairs-f6 (Team A, run 20260923-01).
Standard library only. No floats are used in any certificate; floats appear only in
labelled printouts. Do not run with python -O (assertions are the certificate).

Enclosures used (all rigorous, directions proved in comments):
  pi      : Machin pi = 16 atan(1/5) - 4 atan(1/239); each atan by its alternating
            Taylor series (terms strictly decreasing to 0 for 0<x<1), so consecutive
            partial sums bracket the value.
  sin,cos : alternating Taylor series; for 0 < x <= 1 the terms x^n/n! strictly
            decrease, so consecutive partial sums bracket the value.
  sqrt 2  : integer square root, lo^2 < 2 < hi^2 checked exactly.
  ell     : ell(t) = cos t + sin t - sin 2t (= w - sin 2t, w = cos + sin).
            For t in [a,b] subset (0, pi/4]: cos decreasing, sin increasing and
            2b <= pi/2, so ell(t) >= cos_lo(b) + sin_lo(a) - sin_hi(2b) and
            ell(t) <= cos_hi(a) + sin_hi(b) - sin_lo(2a).
Replay:  /opt/homebrew/bin/python3 check_m12.py
Expected last line: "SUMMARY: <n> checks, 0 FAIL".
"""
from fractions import Fraction as F
from math import isqrt
import json
import os
import sys

N_ATAN = 45           # atan(1/5) terms: tail < 5^-89 ~ 1e-62
N_TRIG = 14           # sin/cos terms at x <= 1/30: tail < (1/30)^27/27! ~ 1e-68
DEN = 10 ** 55        # outward rounding grid for pi and angle endpoints
RESULTS = []


def down(q):
    """Largest multiple of 1/DEN that is <= q (outward rounding of a lower bound)."""
    return F((q.numerator * DEN) // q.denominator, DEN)


def up(q):
    """Smallest multiple of 1/DEN that is >= q (outward rounding of an upper bound)."""
    return F(-((-q.numerator * DEN) // q.denominator), DEN)


def check(name, cond, info=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (("  [" + info + "]") if info else ""))


# ---------- enclosures ----------
def atan_encl(x, n=N_ATAN):
    """0 < x < 1 rational. Returns (lo, hi) with lo < atan(x) < hi."""
    assert 0 < x < 1
    s = F(0)
    sums = []
    for k in range(n):
        s += F((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1)
        sums.append(s)
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))


def pi_encl():
    a5 = atan_encl(F(1, 5))
    a239 = atan_encl(F(1, 239))
    lo = 16 * a5[0] - 4 * a239[1]
    hi = 16 * a5[1] - 4 * a239[0]
    return down(lo), up(hi)


def sin_encl(x, n=N_TRIG):
    """0 < x <= 1 rational. Returns (lo, hi) with lo < sin x < hi."""
    assert 0 < x <= 1
    s = F(0)
    term = x
    sums = []
    for k in range(n):
        s += term
        sums.append(s)
        term = -term * x * x / ((2 * k + 2) * (2 * k + 3))
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))


def cos_encl(x, n=N_TRIG):
    """0 < x <= 1 rational. Returns (lo, hi) with lo < cos x < hi."""
    assert 0 < x <= 1
    s = F(0)
    term = F(1)
    sums = []
    for k in range(n):
        s += term
        sums.append(s)
        term = -term * x * x / ((2 * k + 1) * (2 * k + 2))
    a, b = sums[-2], sums[-1]
    return (min(a, b), max(a, b))


def sqrt2_encl(digits=60):
    m = 10 ** digits
    r = isqrt(2 * m * m)
    lo, hi = F(r, m), F(r + 1, m)
    assert lo * lo < 2 < hi * hi
    return lo, hi


PI_LO, PI_HI = pi_encl()
S2_LO, S2_HI = sqrt2_encl()


def rad_interval_of_degrees(deg):
    """deg rational > 0; returns [a,b] containing deg*pi/180."""
    return down(deg * PI_LO / 180), up(deg * PI_HI / 180)


def ell_bounds_on(a, b):
    """Bounds for ell on [a,b] subset (0, pi/4], valid for every t in [a,b]."""
    assert 0 < a <= b and 4 * b < PI_LO   # b < pi/4, so 2b < pi/2 and all terms monotone
    assert 30 * 2 * b <= 1                # x <= 1/30: series brackets valid, tails tiny
    lo = cos_encl(b)[0] + sin_encl(a)[0] - sin_encl(2 * b)[1]
    hi = cos_encl(a)[1] + sin_encl(b)[1] - sin_encl(2 * a)[0]
    return lo, hi


def ell_bounds_deg(deg):
    a, b = rad_interval_of_degrees(deg)
    return ell_bounds_on(a, b)


def dec(x, k=14):
    """Labelled float-free decimal printout (truncated) for information only."""
    sign = "-" if x < 0 else ""
    x = abs(x)
    q = (x.numerator * 10 ** k) // x.denominator
    s = str(q).rjust(k + 1, "0")
    return sign + s[:-k] + "." + s[-k:]


# ---------- constants of the manuscript ----------
L0 = F(11689, 2500)
C0_LO = (2 * L0 - 4 - S2_HI) / 4   # c0 = (2 L0 - 4 - sqrt2)/4 ; sqrt2 enters with minus sign
C0_HI = (2 * L0 - 4 - S2_LO) / 4

print("# enclosure widths (exact rationals, printed truncated)")
print("pi   in [", dec(PI_LO, 45), ",", dec(PI_HI, 45), "]")
print("c0   in [", dec(C0_LO, 20), ",", dec(C0_HI, 20), "]")

check("E0 pi enclosure contains 3.14159265358979 and has width < 1e-40",
      PI_LO < PI_HI and PI_HI - PI_LO < F(1, 10 ** 40)
      and PI_LO < F(314159265358980, 10 ** 14) and PI_HI > F(314159265358979, 10 ** 14))

# ---------- theorem twotilts applicability at L0 ----------
check("T1 9/2 <= L0", F(9, 2) <= L0)
# L0 < 4 + 1/sqrt2  <=>  (L0-4) sqrt2 < 1 ; use sqrt2 upper bound
check("T2 L0 < 4 + 1/sqrt2 (via (L0-4)*sqrt2_hi < 1)", (L0 - 4) * S2_HI < 1)
check("T3 L0/5 < c0 (so the max in thm:twotilts is c0 at L=L0)", L0 / 5 < C0_LO,
      "L0/5 = " + dec(L0 / 5, 6))

# ---------- line 1082: value of c0 ----------
check("C1 c0 in (0.9842466094, 0.9842466095): '0.9842466094...' is a correct truncation",
      F(9842466094, 10 ** 10) < C0_LO and C0_HI < F(9842466095, 10 ** 10))
check("C2 c0 < 0.98424661: printed '0.98424661...' is not a truncation of c0 (round-up)",
      C0_HI < F(98424661, 10 ** 8))

# ---------- existence / uniqueness of delta* ----------
# ell(0) = 1 > c0 ; ell(pi/4) = sqrt2 - 1 < c0 ; ell strictly decreasing on [0,pi/4) (proof in REPORT)
check("U1 ell(0) = 1 > c0", C0_HI < 1)
check("U2 ell(pi/4) = sqrt2 - 1 < c0", S2_HI - 1 < C0_LO)

# ---------- delta* enclosure ----------
lo548 = ell_bounds_deg(F(8958548, 10 ** 7))
lo549 = ell_bounds_deg(F(8958549, 10 ** 7))
lo896 = ell_bounds_deg(F(896, 1000))
check("D1 ell(0.8958548 deg) > c0 (so delta* > 0.8958548 deg)", lo548[0] > C0_HI,
      "margin >= " + dec(lo548[0] - C0_HI, 14))
check("D2 ell(0.8958549 deg) < c0 (so delta* < 0.8958549 deg)", lo549[1] < C0_LO,
      "margin >= " + dec(C0_LO - lo549[1], 14))
check("D3 ell(0.896 deg) < c0 (ceiling sentence of line 1083)", lo896[1] < C0_LO,
      "margin >= " + dec(C0_LO - lo896[1], 14))

# ---------- certified counterexample to the literal sentence at line 1082 ----------
# delta0 = 0.8958548 deg: hypothesis of thm:twotilts at L = L0 holds (T1-T3, D1),
# delta0 in [0, pi/4), but 'delta0 < 0.8958548 deg' is false.
d0a, d0b = rad_interval_of_degrees(F(8958548, 10 ** 7))
check("X1 delta0 = 0.8958548 deg lies in [0, pi/4)", 0 <= d0a and 4 * d0b < PI_LO)
check("X2 delta0 satisfies ell(delta0) > max(L0/5, c0) (hypothesis of thm:twotilts at L0)",
      lo548[0] > max(L0 / 5, C0_HI))
check("X3 but NOT (delta0 < 0.8958548 deg): literal 'forces delta < 0.8958548 deg' is false",
      not (F(8958548, 10 ** 7) < F(8958548, 10 ** 7)))

# ---------- bisection: tighter certified enclosure of delta* (information) ----------
lo_deg, hi_deg = F(8958548, 10 ** 7), F(8958549, 10 ** 7)   # ell(lo)>c0>ell(hi) certified
for _ in range(24):
    mid = (lo_deg + hi_deg) / 2
    b = ell_bounds_deg(mid)
    if b[0] > C0_HI:
        lo_deg = mid
    elif b[1] < C0_LO:
        hi_deg = mid
    else:
        break
check("B1 bisection keeps a certified bracket ell(lo)>c0>ell(hi)",
      ell_bounds_deg(lo_deg)[0] > C0_HI and ell_bounds_deg(hi_deg)[1] < C0_LO,
      "delta* in (" + dec(lo_deg, 13) + ", " + dec(hi_deg, 13) + ") deg")

# second counterexample, to the literal 'forces ell(delta) > 0.98424661': a delta with
# c0 < ell(delta) < 0.98424661 (exists since c0 < 0.98424661; take delta = lo_deg).
bl = ell_bounds_deg(lo_deg)
check("X4 delta1 = lo_deg satisfies c0 < ell(delta1) < 0.98424661",
      bl[0] > C0_HI and bl[1] < F(98424661, 10 ** 8),
      "delta1 = " + dec(lo_deg, 13) + " deg")

# ---------- line 1065: 1/64 radian in degrees = 45/(16 pi) ----------
deg64_lo = F(45, 16) / PI_HI
deg64_hi = F(45, 16) / PI_LO
print("1/64 rad in degrees in [", dec(deg64_lo, 12), ",", dec(deg64_hi, 12), "]")
check("R1 1/64 rad in (0.8952465, 0.8952466) deg",
      F(8952465, 10 ** 7) < deg64_lo and deg64_hi < F(8952466, 10 ** 7))
check("R2 1/64 rad < 0.89525 deg: printed '= 0.89525 deg' is false (a round-up)",
      deg64_hi < F(89525, 10 ** 5))
check("R3 1/64 rad in (0.89524655, 0.89524656) deg: '=0.8952465...' and '=0.89524655...' are truncations",
      F(89524655, 10 ** 8) < deg64_lo and deg64_hi < F(89524656, 10 ** 8))
check("R4 1/64 rad < 0.8952466 deg: '~0.8952466' is rounded UP (Correction 8 direction)",
      deg64_hi < F(8952466, 10 ** 7))
check("R5 1/64 rad > 0.895 deg (lines 667, 1085, 1469-1473, 1829 are safe)",
      deg64_lo > F(895, 1000))

# ---------- consistency with the corollary's own rational chain ----------
check("K1 1548095/1572864 - 3937/4000 = 451/196608000",
      F(1548095, 1572864) - F(3937, 4000) == F(451, 196608000))
check("K2 3937/4000 > c0 and L0/5 = 11689/12500 < 3937/4000",
      F(3937, 4000) > C0_HI and L0 / 5 == F(11689, 12500) and F(11689, 12500) < F(3937, 4000))
e64 = ell_bounds_on(F(1, 64), F(1, 64))
check("K3 ell(1/64) > c0 directly, and 1/64 rad < delta* (0.8952466 < 0.8958548 deg)",
      e64[0] > C0_HI and deg64_hi < F(8958548, 10 ** 7))
check("K4 corollary's Taylor lower bound: ell(1/64) >= 1548095/1572864",
      e64[0] >= F(1548095, 1572864))

# ---------- E1 negative control (information; no exclusion is claimed here) ----------
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.abspath(os.path.join(here, *[".."] * 6))
e1p = os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")
try:
    d = json.load(open(e1p))
    Lu = F(d["L"])
    s64 = sin_encl(F(1, 64))
    big = 0
    for sq in d["squares"]:
        c, s = abs(F(sq["cos"])), abs(F(sq["sin"]))
        m = min(c, s)
        # sin(tilt) = min(|cos|,|sin|)/sqrt(c^2+s^2); tilt > 1/64 iff m^2 > sin(1/64)^2 (c^2+s^2)
        if m * m > s64[1] ** 2 * (c * c + s * s):
            big += 1
    check("N1 E1: U < V = 11689/2500 and E1 has >= 2 tilts > 1/64 rad (cor:onesixtyfour consistent)",
          Lu < L0 and big >= 2, "tilts > 1/64 rad: " + str(big) + ", U = " + dec(Lu, 10))
except (OSError, KeyError, ValueError) as exc:
    check("N1 E1 control file readable", False, repr(exc))

nf = sum(1 for _, ok in RESULTS if not ok)
print("SUMMARY: %d checks, %d FAIL" % (len(RESULTS), nf))
sys.exit(1 if nf else 0)
