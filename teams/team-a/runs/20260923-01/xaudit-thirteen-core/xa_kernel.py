"""xa_kernel.py -- exact kernel of the auditor xaudit-thirteen-core (own code; nothing imported
from the producer thirteen-core or any other worker).

Enclosures (all fractions.Fraction; directions proved here):
  * pi by Machin: pi = 16 atan(1/5) - 4 atan(1/239).  For 0 < x <= 1 the atan series has
    alternating terms decreasing in absolute value, so a partial sum ending with a positive
    (negative) term is an upper (lower) bound.  PI_LO uses atan_lo(1/5), atan_hi(1/239); PI_HI the
    reverse.
  * sin, cos at an exact rational 0 <= u <= 1: alternating series with decreasing terms
    (u^n/n! decreasing for u <= 1), so partial sums bracket the value (NOT a Lagrange remainder).
  * degrees -> radians outward: [deg*PI_LO/180, deg*PI_HI/180].
  * rounding: lower bounds down, upper bounds up, grid 10^-40.
"""
from fractions import Fraction as F

V = F(11689, 2500)
GAMMA = V - 4
S = F(3937, 4000)
D = V - 4 * S
H = S - D
IOTA = (1 - S) / 2
assert D == F(3693, 5000) and H == F(4913, 20000) and GAMMA == F(1689, 2500)

G = 10 ** 40


def rdn(x):
    x = F(x)
    return F((x.numerator * G) // x.denominator, G)


def rup(x):
    x = F(x)
    return F(-((-x.numerator * G) // x.denominator), G)


def atan_br(x, terms=None):
    """(lo, hi) bracket of atan(x) for rational 0 < x <= 1 (alternating series)."""
    x = F(x)
    assert 0 < x <= 1
    if terms is None:
        terms = 60 if x > F(1, 4) else 40
    s = F(0)
    lo = hi = None
    p = x
    x2 = x * x
    for k in range(terms):
        term = p / (2 * k + 1)
        if k % 2 == 0:
            s += term
            hi = s
        else:
            s -= term
            lo = s
        p *= x2
    assert lo is not None and hi is not None and lo < hi
    return lo, hi


_a5 = atan_br(F(1, 5), 60)
_a239 = atan_br(F(1, 239), 20)
PI_LO = rdn(16 * _a5[0] - 4 * _a239[1])
PI_HI = rup(16 * _a5[1] - 4 * _a239[0])
assert F(3141592653589793, 10 ** 15) < PI_LO < PI_HI < F(3141592653589794, 10 ** 15)
assert PI_HI - PI_LO < F(1, 10 ** 35)


def sin_br(u, n=16):
    u = F(u)
    assert 0 <= u <= 1
    s = F(0)
    lo = hi = None
    term = u
    for k in range(n):
        if k % 2 == 0:
            s += term
            hi = s
        else:
            s -= term
            lo = s
        term = term * u * u / ((2 * k + 2) * (2 * k + 3))
    if u == 0:
        return F(0), F(0)
    return rdn(lo), rup(hi)


def cos_br(u, n=16):
    u = F(u)
    assert 0 <= u <= 1
    s = F(0)
    lo = hi = None
    term = F(1)
    for k in range(n):
        if k % 2 == 0:
            s += term
            hi = s
        else:
            s -= term
            lo = s
        term = term * u * u / ((2 * k + 1) * (2 * k + 2))
    return rdn(lo), rup(hi)


def rad_lo(deg):
    return rdn(F(deg) * PI_LO / 180)


def rad_hi(deg):
    return rup(F(deg) * PI_HI / 180)


def w_hi_rad(t):
    """upper bound of w(t) = cos t + sin t at exact rational 0 <= t <= pi/4 (w increasing there)."""
    t = F(t)
    assert 0 <= t and 4 * t <= PI_LO
    return sin_br(t)[1] + cos_br(t)[1]


def w_lo_rad(t):
    t = F(t)
    assert 0 <= t and 4 * t <= PI_LO
    return sin_br(t)[0] + cos_br(t)[0]


def w_hi_deg(deg):
    """upper bound of w at the angle deg*pi/180 (0 <= deg < 45): evaluate at the upper radian bound."""
    deg = F(deg)
    assert 0 <= deg < 45
    return w_hi_rad(rad_hi(deg))


DELTA_RAD = F(1, 64)
W_DELTA_HI = w_hi_rad(DELTA_RAD)
W_DELTA_LO = w_lo_rad(DELTA_RAD)


def ellH(Hh, w):
    return w - Hh * (w * w - 1)


def eH(Hh, w):
    return 1 - w + Hh * (w * w - 1) / 2


if __name__ == "__main__":
    print("PI in", float(PI_LO), float(PI_HI))
    print("w(1/64 rad) in", float(W_DELTA_LO), float(W_DELTA_HI))
    assert ellH(1, W_DELTA_HI) > S
    print("ell(1/64 rad) - s >=", float(ellH(1, W_DELTA_HI) - S))
    print("XA_KERNEL PASS")
