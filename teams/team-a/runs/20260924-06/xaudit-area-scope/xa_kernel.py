"""xa_kernel.py -- independent exact enclosure kernel for xaudit-area-scope (auditor's own code; nothing imported
from the producer).  Every function returns Fractions (lo, hi) with lo <= true value <= hi.

Proof of the enclosure directions:
 * pi: Euler's identity pi/4 = atan(1/2) + atan(1/3).  For 0 < x < 1 the series atan x = sum (-1)^k x^(2k+1)/(2k+1)
   is alternating with strictly decreasing terms, so consecutive partial sums bracket atan x.
 * sin, cos on [0, 1]: Taylor polynomial of degree n plus the Lagrange remainder bound |R| <= x^(n+1)/(n+1)!
   (|sin^(n+1)|, |cos^(n+1)| <= 1).  This does not use the alternating property (different from the producer).
 * w(t) = cos t + sin t is increasing on [0, pi/4] (w' = cos t - sin t >= 0).  For a degree value t in [0, 45)
   we verify hi_rad < pi_lo/4 <= pi/4 before using w(hi_rad) as an upper bound; for t = 45 exactly we use a
   rational bracket of sqrt(2).  Lower bounds use w(lo_rad) with lo_rad <= t_rad.
 * sqrt(2): integer square roots, R2LO^2 < 2 < R2HI^2 asserted.
"""
from fractions import Fraction as Fr
from math import isqrt

V = Fr(11689, 2500)
PREC = 10 ** 45


def _atan_bracket(x, terms=80):
    s = Fr(0)
    prev = None
    for k in range(terms):
        prev = s
        s += Fr((-1) ** k) * x ** (2 * k + 1) / (2 * k + 1)
    return (min(prev, s), max(prev, s))


def _pi_bracket():
    a = _atan_bracket(Fr(1, 2)); b = _atan_bracket(Fr(1, 3))
    lo, hi = 4 * (a[0] + b[0]), 4 * (a[1] + b[1])
    # round outward to keep numbers small
    return Fr((lo.numerator * PREC) // lo.denominator, PREC), Fr(-((-hi.numerator * PREC) // hi.denominator), PREC)


PI_LO, PI_HI = _pi_bracket()
assert PI_HI - PI_LO < Fr(1, 10 ** 30), float(PI_HI - PI_LO)
assert Fr(314159265358979323846, 10 ** 20) < PI_HI and PI_LO < Fr(314159265358979323847, 10 ** 20)

_N = 10 ** 40
R2LO = Fr(isqrt(2 * _N * _N), _N)
R2HI = R2LO + Fr(1, _N)
assert R2LO * R2LO < 2 < R2HI * R2HI
IR2LO, IR2HI = R2LO / 2, R2HI / 2          # brackets of 1/sqrt2


def _fact(n):
    f = 1
    for i in range(2, n + 1):
        f *= i
    return f


def _round_out(lo, hi):
    return Fr((lo.numerator * PREC) // lo.denominator, PREC), Fr(-((-hi.numerator * PREC) // hi.denominator), PREC)


def sin_b(x, n=31):
    """bracket of sin x for rational x in [0,1]: Taylor to degree n plus Lagrange remainder."""
    assert 0 <= x <= 1
    s = Fr(0)
    for k in range(0, n + 1):
        if k % 2 == 1:
            s += Fr((-1) ** ((k - 1) // 2)) * x ** k / _fact(k)
    r = x ** (n + 1) / _fact(n + 1)
    return _round_out(s - r, s + r)


def cos_b(x, n=31):
    assert 0 <= x <= 1
    s = Fr(0)
    for k in range(0, n + 1):
        if k % 2 == 0:
            s += Fr((-1) ** (k // 2)) * x ** k / _fact(k)
    r = x ** (n + 1) / _fact(n + 1)
    return _round_out(s - r, s + r)


def rad_of_deg(d):
    d = Fr(d)
    assert d >= 0
    return d * PI_LO / 180, d * PI_HI / 180


def w_deg(d):
    """bracket of w(t) = cos t + sin t for t = d degrees, 0 <= d <= 45."""
    d = Fr(d)
    assert 0 <= d <= 45
    if d == 45:
        return R2LO, R2HI
    lo, hi = rad_of_deg(d)
    assert hi < PI_LO / 4                     # so [lo, hi] lies inside [0, pi/4] where w increases
    wl = sin_b(lo)[0] + cos_b(lo)[0]
    wh = sin_b(hi)[1] + cos_b(hi)[1]
    return wl, wh


def w_rad(r):
    """bracket of w at an exact rational radian value r in [0, 1/2] (used for 1/64 rad)."""
    r = Fr(r)
    assert 0 <= r <= Fr(1, 2)
    return sin_b(r)[0] + cos_b(r)[0], sin_b(r)[1] + cos_b(r)[1]


def tan_deg(d):
    """bracket of tan(d deg), 0 <= d < 45 (monotone)."""
    lo, hi = rad_of_deg(d)
    assert hi < PI_LO / 4
    return sin_b(lo)[0] / cos_b(lo)[1], sin_b(hi)[1] / cos_b(hi)[0]


if __name__ == '__main__':
    print('pi bracket width', float(PI_HI - PI_LO))
    for d in (0, Fr(1, 2), 6, 9, Fr(29, 5), Fr(89, 2), 45):
        a, b = w_deg(d)
        print('w(%s deg) in [%.15f, %.15f] width %.1e' % (d, float(a), float(b), float(b - a)))
    print('w(1/64 rad) in', [float(x) for x in w_rad(Fr(1, 64))])
    print('XA KERNEL SELFTEST PASS')
