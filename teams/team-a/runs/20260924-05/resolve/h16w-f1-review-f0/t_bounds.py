#!/usr/bin/env python3
"""Exact (Fraction / isqrt) placement of t(21/20) relative to the decimals that
occur in the H16W release texts.  Resolver h16w-f1-review-f0, Team A run 20260924-05.

t(w) := the unique t in [0, pi/4] with cos t + sin t = w  (w in [1, sqrt 2]);
the width function w(t) = cos t + sin t = sqrt2 sin(t + pi/4) is strictly
increasing on [0, pi/4].  Hence for d in degrees with d*pi/180 in [0, pi/4]:
    w(d deg) > 21/20  <=>  t(21/20) < d,    w(d deg) < 21/20  <=>  t(21/20) > d.

Route A: enclose w(d deg) directly (pi by Machin, cos/sin by alternating Taylor).
Route B: closed form t(21/20) = 2 atan m*, m* = (20 - sqrt 359)/41, atan by
alternating series, sqrt 359 by isqrt.  No floats anywhere.
Replay: /opt/homebrew/bin/python3 t_bounds.py   (expected last line: T21_20 PASS)
"""
from fractions import Fraction as F
from math import isqrt
import json, os


def atan_bounds(x, n=60):
    """0 < x <= 1/5 or small: alternating series with decreasing terms.
    Partial sum with an odd number of terms is an upper bound, even is lower."""
    assert 0 < x < 1
    s, lo, hi = F(0), None, None
    for k in range(n):
        s += F((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s
        else:
            lo = s
    assert lo < hi
    return lo, hi


def pi_bounds():
    a_lo, a_hi = atan_bounds(F(1, 5))
    b_lo, b_hi = atan_bounds(F(1, 239))
    lo, hi = 16 * a_lo - 4 * b_hi, 16 * a_hi - 4 * b_lo
    assert F(314159, 100000) < lo < hi < F(314160, 100000)
    return lo, hi


def sin_cos_bounds(x, n=30):
    """0 < x < 1: Taylor terms strictly decreasing in modulus -> alternating bounds."""
    assert 0 < x < 1
    def series(start):
        s, lo, hi = F(0), None, None
        p = start  # exponent of first term
        for k in range(n):
            e = p + 2 * k
            fact_e = 1
            for j in range(2, e + 1):
                fact_e *= j
            s += F((-1) ** k) * x ** e / fact_e
            if k % 2 == 0:
                hi = s
            else:
                lo = s
        assert lo < hi
        return lo, hi
    return series(1), series(0)  # (sin lo,hi), (cos lo,hi)


PL, PU = pi_bounds()
W = F(21, 20)


def width_enclosure_deg(d):
    """Enclose w(d deg) using monotonicity of cos+sin on [0, pi/4]."""
    th_lo, th_hi = d * PL / 180, d * PU / 180
    assert th_hi < PL / 4
    (s_lo, _), (c_lo, _) = sin_cos_bounds(th_lo)
    (_, s_hi), (_, c_hi) = sin_cos_bounds(th_hi)
    # w increasing on [0,pi/4]: w(th) >= w(th_lo) >= s_lo(th_lo)+c_lo(th_lo); similarly upper
    return s_lo + c_lo, s_hi + c_hi


def route_B():
    S = 10 ** 40
    r = isqrt(359 * S * S)
    s_lo, s_hi = F(r, S), F(r + 1, S)
    assert s_lo * s_lo <= 359 <= s_hi * s_hi
    m_lo, m_hi = (20 - s_hi) / 41, (20 - s_lo) / 41
    # m* is a root of 41 m^2 - 40 m + 1 = 0 (checked symbolically below), and
    # 0 < m* < sqrt2 - 1 = tan(pi/8)  <=>  (m*+1)^2 < 2
    assert m_lo > 0 and (m_hi + 1) ** 2 < 2
    # sign change of q(m) = 41 m^2 - 40 m + 1 across [m_lo, m_hi] (q decreasing there since m < 40/82)
    q = lambda m: 41 * m * m - 40 * m + 1
    assert q(m_lo) > 0 > q(m_hi) and m_hi < F(40, 82)
    a_lo, _ = atan_bounds(m_lo)
    _, a_hi = atan_bounds(m_hi)
    return 360 * a_lo / PU, 360 * a_hi / PL


def symbolic_check():
    """w = (1 - m^2 + 2m)/(1 + m^2) with m = tan(t/2); w = 21/20 <=> 41 m^2 - 40 m + 1 = 0.
    Check the polynomial identity 20*(1+m^2)*(w(m) - 21/20) = -(41 m^2 - 40 m + 1) at 7 rationals
    (both sides polynomials of degree <= 2 in m after clearing denominators)."""
    for m in [F(0), F(1), F(-2), F(1, 3), F(5, 7), F(-9, 4), F(11, 13)]:
        lhs = 20 * (1 - m * m + 2 * m) - 21 * (1 + m * m)
        rhs = -(41 * m * m - 40 * m + 1)
        assert lhs == rhs


symbolic_check()
tB_lo, tB_hi = route_B()
print("route B: t(21/20) deg in (%s, %s)" % (format(float(tB_lo), '.12f'), format(float(tB_hi), '.12f')),
      "[floats printed for display only]")

tests = {  # decimal degrees -> expected relation of t(21/20) to d
    "2.94": ">", "2.9415": ">", "2.94157": ">", "2.941574": ">", "2.94157493": ">",
    "2.94157494": "<", "2.941575": "<", "2.94158": "<", "2.9416": "<",
}
results = {}
for ds, rel in tests.items():
    d = F(ds)
    w_lo, w_hi = width_enclosure_deg(d)
    if w_lo > W:
        a = "<"
    elif w_hi < W:
        a = ">"
    else:
        a = "?"
    b = ">" if tB_lo > d else ("<" if tB_hi < d else "?")
    results[ds] = {"routeA": a, "routeB": b, "expected": rel}
    print("t(21/20) %s %s deg   [A: %s  B: %s]" % (rel, ds, a, b))
    assert a == rel and b == rel, ds

# Truncated 6-decimal digit string of t(21/20): 2.941574 (so '2.941575...' is not a truncation)
assert F("2.941574") < tB_lo and tB_hi < F("2.941575")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t_bounds.json"), "w") as fh:
    json.dump({"routeB_interval_deg_str": [str(tB_lo.numerator * 10**12 // tB_lo.denominator),
                                           str(-(-tB_hi.numerator * 10**12 // tB_hi.denominator))],
               "scale": "1e-12 deg, floor/ceil", "relations": results}, fh, indent=1)
print("T21_20 PASS")
