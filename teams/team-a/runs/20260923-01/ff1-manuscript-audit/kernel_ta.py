"""Own exact enclosure kernel (ff1-manuscript-audit, Team A run 20260923-01).

Written from scratch; imports nothing from family-F or its auditor.
Differences from the producer's kernel (deliberate, for independence):
  * pi from Euler's formula pi/4 = atan(1/2) + atan(1/3) (producer: Machin),
  * sin/cos from Taylor polynomials with the Lagrange remainder bound
    |R_n| <= |x|^(n+1)/(n+1)!  (producer: alternating partial-sum brackets),
  * sin*cos enclosed as sin(2x)/2 (producer: product of two enclosures).
Every returned pair (lo, hi) satisfies lo <= true value <= hi.  Fractions only.
"""
from fractions import Fraction as F

_DEN = 10 ** 45


def rdown(x):
    return F((x.numerator * _DEN) // x.denominator, _DEN)


def rup(x):
    return -rdown(-x)


def _atan_inv(n, terms=120):
    """atan(1/n) for integer n >= 2: alternating series with strictly decreasing
    terms, so consecutive partial sums bracket the limit."""
    x = F(1, n)
    s_prev, s = F(0), F(0)
    for k in range(terms):
        s_prev = s
        s = s + F((-1) ** k, 2 * k + 1) * x ** (2 * k + 1)
    return min(s, s_prev), max(s, s_prev)


def _pi():
    a2 = _atan_inv(2)
    a3 = _atan_inv(3)
    lo = rdown(4 * (a2[0] + a3[0]))
    hi = rup(4 * (a2[1] + a3[1]))
    return lo, hi


PI_LO, PI_HI = _pi()
# sanity anchor (a known 16-digit bracket of pi; used only as a self-test)
assert F(3141592653589793, 10 ** 15) < PI_LO <= PI_HI < F(3141592653589794, 10 ** 15)
assert PI_HI - PI_LO < F(1, 10 ** 40)


def _fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def sin_enc(x, n=41):
    """x rational, 0 <= x <= 2.  Taylor polynomial of degree n (n odd) plus
    Lagrange remainder bound x^(n+2)/(n+2)! (the degree-(n+1) term vanishes)."""
    x = F(x)
    assert 0 <= x <= 2 and n % 2 == 1
    s = F(0)
    for k in range(0, (n - 1) // 2 + 1):
        s += F((-1) ** k) * x ** (2 * k + 1) / _fact(2 * k + 1)
    r = x ** (n + 2) / _fact(n + 2)
    return rdown(s - r), rup(s + r)


def cos_enc(x, n=40):
    x = F(x)
    assert 0 <= x <= 2 and n % 2 == 0
    s = F(0)
    for k in range(0, n // 2 + 1):
        s += F((-1) ** k) * x ** (2 * k) / _fact(2 * k)
    r = x ** (n + 2) / _fact(n + 2)
    return rdown(s - r), rup(s + r)


def rad_enc(value, unit):
    """Enclosure (xlo, xhi) of the angle in radians."""
    v = F(value)
    assert v >= 0
    if unit == 'rad':
        return v, v
    assert unit == 'deg'
    return rdown(v * PI_LO / 180), rup(v * PI_HI / 180)


def w_enc(value, unit):
    """w(t) = cos t + sin t for 0 <= t <= pi/4 (w is increasing there)."""
    xlo, xhi = rad_enc(value, unit)
    assert xhi < F(7853981, 10 ** 7)  # below pi/4
    lo = cos_enc(xlo)[0] + sin_enc(xlo)[0]
    hi = cos_enc(xhi)[1] + sin_enc(xhi)[1]
    return lo, hi


def sc_enc(value, unit):
    """sin t cos t = sin(2t)/2, increasing for 0 <= t <= pi/4."""
    xlo, xhi = rad_enc(value, unit)
    assert xhi < F(7853981, 10 ** 7)
    return sin_enc(2 * xlo)[0] / 2, sin_enc(2 * xhi)[1] / 2


if __name__ == '__main__':
    print('pi in [%s..., %s...]' % (str(float(PI_LO)), str(float(PI_HI))))
    for a, u in ((0, 'deg'), (F(1, 64), 'rad'), (F(1, 2), 'deg'), (8, 'deg'), (F(803, 100), 'deg')):
        lo, hi = w_enc(a, u)
        print('w(%s %s) in [%.15f, %.15f], width %.1e' % (a, u, lo, hi, float(hi - lo)))
