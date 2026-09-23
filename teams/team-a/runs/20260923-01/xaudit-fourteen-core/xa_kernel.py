"""xaudit-fourteen-core: own exact enclosure kernel (Fraction only).

Independent of the producer's c14common.py (different pi enclosure and
different sin/cos remainder bounds).

pi:  Machin, pi = 16 atan(1/5) - 4 atan(1/239).  For 0 < x <= 1 the series
     atan x = sum (-1)^k x^(2k+1)/(2k+1) has terms decreasing in absolute
     value, so partial sums ending with a + term are upper bounds and ending
     with a - term are lower bounds.  pi_lo = 16*atan_lo(1/5) - 4*atan_hi(1/239),
     pi_hi = 16*atan_hi(1/5) - 4*atan_lo(1/239).
sin, cos at exact rational 0 <= u <= 1: Taylor polynomial of degree 2N+1
     (resp. 2N) plus/minus the Lagrange remainder bound |u|^(m)/m! with
     m = 2N+3 (resp. 2N+2); |sin^(m)|,|cos^(m)| <= 1.
w(t) = cos t + sin t is increasing on [0,pi/4]; ell(t) = w - 2 sin t cos t is
decreasing on [0,pi/4] (ell' = (cos t - sin t)(1 - 2w) <= 0, re-derived);
f(w) = w - gamma (w^2 - 1) is decreasing for w >= 1/(2 gamma) (~0.74).
"""
from fractions import Fraction as F

V = F(11689, 2500)
S = F(3937, 4000)
d = V - 4 * S
GAMMA = V - 4
h = S - d
DD = S + d
IOTA = (1 - S) / 2
assert d == F(3693, 5000) and GAMMA == F(1689, 2500) and h == F(4913, 20000)
assert DD == F(34457, 20000) and IOTA == F(63, 8000)


def _fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def atan_bounds(x, terms=40):
    assert 0 < x <= 1
    s = F(0)
    lo = hi = None
    for k in range(terms):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s
        else:
            lo = s
    assert lo < hi
    return lo, hi


_a5 = atan_bounds(F(1, 5))
_a239 = atan_bounds(F(1, 239), terms=10)
PI_LO = 16 * _a5[0] - 4 * _a239[1]
PI_HI = 16 * _a5[1] - 4 * _a239[0]
assert F(314159265358979, 10 ** 14) < PI_LO < PI_HI < F(314159265358980, 10 ** 14)


def sin_b(u, N=8):
    assert 0 <= u <= 1
    s = sum((-1) ** k * u ** (2 * k + 1) / _fact(2 * k + 1) for k in range(N + 1))
    r = u ** (2 * N + 3) / _fact(2 * N + 3)
    return s - r, s + r


def cos_b(u, N=8):
    assert 0 <= u <= 1
    s = sum((-1) ** k * u ** (2 * k) / _fact(2 * k) for k in range(N + 1))
    r = u ** (2 * N + 2) / _fact(2 * N + 2)
    return s - r, s + r


def rad(deg):
    deg = F(deg)
    return deg * PI_LO / 180, deg * PI_HI / 180


def w_hi_deg(deg):
    """upper bound of w(deg degrees) (w increasing, evaluate at upper angle)."""
    _, u = rad(deg)
    return cos_b(u)[1] + sin_b(u)[1]


def w_lo_deg(deg):
    u, _ = rad(deg)
    return cos_b(u)[0] + sin_b(u)[0]


def w_hi_rad(u):
    return cos_b(u)[1] + sin_b(u)[1]


def ell_lo_deg(deg):
    """lower bound of ell(tau) for tau = deg degrees: ell decreasing, so
    ell(tau) >= ell(u_hi); at u_hi use lower bounds of cos, sin and upper
    bounds of sin*cos (all positive)."""
    _, u = rad(deg)
    cl, ch = cos_b(u)
    sl, sh = sin_b(u)
    assert cl > 0 and sl >= 0
    return cl + sl - 2 * sh * ch


def f(w, lev=GAMMA):
    return w - lev * (w * w - 1)
