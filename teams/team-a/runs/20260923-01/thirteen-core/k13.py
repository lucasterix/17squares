"""k13.py -- exact rational enclosure kernel of worker thirteen-core (family A-13).

Own code (Team A run 20260923-01, wave 3).  Standard library only; every
certificate quantity is a fractions.Fraction.  Nothing is imported from any
other worker, producer or auditor.

Enclosure directions (proofs):
  * pi: Euler's formula pi/4 = atan(1/2) + atan(1/3) (tan addition:
    (1/2+1/3)/(1-1/6) = 1, and both angles lie in (0, pi/4)).  For 0 < x <= 1
    the series atan x = sum_k (-1)^k x^(2k+1)/(2k+1) has terms decreasing in
    absolute value, so a partial sum ending with a positive term is an upper
    bound and one ending with a negative term is a lower bound.
  * sin, cos at an exact rational 0 <= u <= 1: Taylor polynomial plus/minus
    the Lagrange remainder |u|^m/m! (all derivatives bounded by 1).
  * An angle given in degrees, deg, lies in [deg*PI_LO/180, deg*PI_HI/180].
    On [0, pi/4]: w = cos + sin is increasing, ell_H(w) = w - H(w^2-1) is
    decreasing in w for H > 1/2 (derivative 1 - 2Hw < 0 for w >= 1), and
    sin(2t) = w^2 - 1.  Upper bounds of w are evaluated at the upper angle;
    the upper angle must not exceed pi/4 (asserted) -- for deg = 45 the bound
    SQRT2_HI >= sqrt 2 is used instead.
  * Lower bounds are rounded DOWN and upper bounds UP to the grid 10^-30
    (keeps denominators small; the direction is always the safe one).
"""
from fractions import Fraction as F

V = F(11689, 2500)            # container side for every statement (V > U)
GAMMA = V - 4                 # 1689/2500
S_CORE = F(3937, 4000)        # official core side s
D_GAP = V - 4 * S_CORE        # d = 3693/5000
H_BAND = S_CORE - D_GAP       # h = 4913/20000
D_TA1 = S_CORE + D_GAP        # D = 34457/20000
IOTA = (1 - S_CORE) / 2       # 63/8000
assert D_GAP == F(3693, 5000) and GAMMA == F(1689, 2500)
assert H_BAND == F(4913, 20000) and D_TA1 == F(34457, 20000) and IOTA == F(63, 8000)

GRID = 10 ** 30


def rdown(x):
    x = F(x)
    return F((x.numerator * GRID) // x.denominator, GRID)


def rup(x):
    x = F(x)
    return F(-((-x.numerator * GRID) // x.denominator), GRID)


def _fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def _atan_lo_hi(x, n=40):
    """Bracket of atan(x), 0 < x <= 1: alternating partial sums."""
    assert 0 < x <= 1
    s = F(0)
    lo = hi = None
    for k in range(n):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s            # last term positive -> upper bound
        else:
            lo = s            # last term negative -> lower bound
    assert lo < hi
    return lo, hi


_a2 = _atan_lo_hi(F(1, 2), 60)
_a3 = _atan_lo_hi(F(1, 3), 50)
PI_LO = rdown(4 * (_a2[0] + _a3[0]))
PI_HI = rup(4 * (_a2[1] + _a3[1]))
assert F(314159265358979, 10 ** 14) < PI_LO < PI_HI < F(314159265358980, 10 ** 14)
assert PI_HI - PI_LO < F(1, 10 ** 25)

SQRT2_LO = F(1414213562373095, 10 ** 15)
SQRT2_HI = F(1414213562373096, 10 ** 15)
assert SQRT2_LO ** 2 < 2 < SQRT2_HI ** 2


def sin_iv(u, N=12):
    """(lo, hi) with lo <= sin u <= hi, exact rational 0 <= u <= 1."""
    u = F(u)
    assert 0 <= u <= 1
    p = sum((-1) ** k * u ** (2 * k + 1) / _fact(2 * k + 1) for k in range(N + 1))
    r = u ** (2 * N + 3) / _fact(2 * N + 3)
    return rdown(p - r), rup(p + r)


def cos_iv(u, N=12):
    u = F(u)
    assert 0 <= u <= 1
    p = sum((-1) ** k * u ** (2 * k) / _fact(2 * k) for k in range(N + 1))
    r = u ** (2 * N + 2) / _fact(2 * N + 2)
    return rdown(p - r), rup(p + r)


def rad_iv(deg):
    deg = F(deg)
    assert 0 <= deg <= 45
    return rdown(deg * PI_LO / 180), rup(deg * PI_HI / 180)


def w_iv_rad(t):
    """Enclosure of w(t) = cos t + sin t at an EXACT rational angle t in [0, pi/4]."""
    t = F(t)
    assert 0 <= t and 4 * t <= PI_LO
    s = sin_iv(t)
    c = cos_iv(t)
    return s[0] + c[0], s[1] + c[1]


def w_hi_deg(deg):
    """Upper bound of w at the (irrational) angle deg*pi/180, deg <= 45.
    w is increasing on [0, pi/4]; evaluate at the upper angle enclosure."""
    deg = F(deg)
    if deg == 45:
        return SQRT2_HI
    _, thi = rad_iv(deg)
    assert 4 * thi <= PI_LO, "upper angle must stay below pi/4"
    return w_iv_rad(thi)[1]


def w_lo_deg(deg):
    deg = F(deg)
    if deg == 45:
        return SQRT2_LO
    tlo, _ = rad_iv(deg)
    return w_iv_rad(tlo)[0]


def ell(Hh, w):
    """ell_H(w) = w - H (w^2 - 1): length of the open set of offsets whose chord exceeds H
    (> H for the open version, >= H for the closed one; see THIRTEEN.txt Lemma 0.1)."""
    return w - Hh * (w * w - 1)


def e_end(Hh, w):
    """e_H(w) = 1 - w + (H/2)(w^2-1): (left endpoint of the ell_H interval) - (V - 1) bound."""
    return 1 - w + Hh * (w * w - 1) / 2


def f_gamma(w):
    return ell(GAMMA, w)


def deg(x):
    """Rational degrees from a string or number (exact)."""
    return F(x)


# one radian-exact threshold used throughout: delta = 1/64 rad
DELTA_RAD = F(1, 64)
W_DELTA_LO, W_DELTA_HI = w_iv_rad(DELTA_RAD)

# Lemma 0.2 at the official scale: ell(1/64 rad) = ell_1(w(1/64)) >= ell_1(W_DELTA_HI) > s
# (ell_1 is decreasing in w for w >= 1/2), so every square of tilt <= 1/64 rad has a core of side s.
assert ell(1, W_DELTA_HI) > S_CORE
assert ell(1, W_DELTA_HI) - S_CORE > F(2, 10 ** 6)
