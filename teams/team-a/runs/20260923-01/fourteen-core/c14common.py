"""Exact constants and helpers for family A-14 (fourteen-core).

All certificate arithmetic is fractions.Fraction.  Trigonometric values are
enclosed by alternating Taylor series with explicit remainder bounds (proof of
direction in the docstrings).  No floats are used in any function whose name
does not start with `flt_`.
"""
from fractions import Fraction as F

V = F(11689, 2500)          # container side used for all statements (V > U)
S = F(3937, 4000)           # official core side
D_ = V - 4 * S              # d = 3693/5000
GAMMA = V - 4               # gamma = 1689/2500
DD = S + D_                 # D = s + d
H = S - D_                  # h = s - d (length of a band C_k)
IOTA = (1 - S) / 2          # iota = 63/8000

assert D_ == F(3693, 5000) and GAMMA == F(1689, 2500)
assert 0 < D_ < S < 1 and 4 * S < V < 5 * S

# pi enclosure (decimal digits of pi truncated / rounded up)
PI_LO = F(314159265358979, 10 ** 14)
PI_HI = F(314159265358980, 10 ** 14)


def sin_lo(x):
    """Lower bound of sin(x) for 0 <= x <= 1 (exact rational x).
    sin x = x - x^3/3! + x^5/5! - ...; for 0<=x<=1 the terms decrease in
    absolute value, so the partial sum ending with a negative term is a
    lower bound (alternating series)."""
    assert 0 <= x <= 1
    return x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040 + x ** 9 / 362880 - x ** 11 / 39916800


def sin_hi(x):
    """Upper bound of sin(x) for 0 <= x <= 1: partial sum ending with a positive term."""
    assert 0 <= x <= 1
    return x - x ** 3 / 6 + x ** 5 / 120 - x ** 7 / 5040 + x ** 9 / 362880 - x ** 11 / 39916800 + x ** 13 / 6227020800


def cos_lo(x):
    """Lower bound of cos(x) for 0 <= x <= 1: partial sum ending with a negative term."""
    assert 0 <= x <= 1
    return 1 - x ** 2 / 2 + x ** 4 / 24 - x ** 6 / 720 + x ** 8 / 40320 - x ** 10 / 3628800 + x ** 12 / 479001600 - x ** 14 / 87178291200


def cos_hi(x):
    """Upper bound of cos(x) for 0 <= x <= 1: partial sum ending with a positive term."""
    assert 0 <= x <= 1
    return 1 - x ** 2 / 2 + x ** 4 / 24 - x ** 6 / 720 + x ** 8 / 40320 - x ** 10 / 3628800 + x ** 12 / 479001600


def rad_bounds_deg(deg):
    """Enclosure [lo, hi] of deg*pi/180 in radians (deg a Fraction >= 0)."""
    deg = F(deg)
    return deg * PI_LO / 180, deg * PI_HI / 180


def w_lo_rad(t):
    """Lower bound of w(t)=cos t+sin t for an exact rational t in [0, pi/4]
    (argument known exactly)."""
    return cos_lo(t) + sin_lo(t)


def w_hi_rad(t):
    return cos_hi(t) + sin_hi(t)


def w_bounds_deg(deg):
    """Enclosure of w(deg degrees).  w is increasing on [0,pi/4], so
    w(t) in [w_lo(t_lo), w_hi(t_hi)] where [t_lo,t_hi] encloses t."""
    tlo, thi = rad_bounds_deg(deg)
    return w_lo_rad(tlo), w_hi_rad(thi)


def f_of_w(w, level=GAMMA):
    """Length of the open interval of chords longer than `level` (0<=level<1)
    of a unit square of width w=cos t+sin t (t in [0,pi/4]): w - level*(w^2-1).
    It is decreasing in w for w >= 1 whenever level >= 1/2 (derivative 1-2*level*w)."""
    return w - level * (w * w - 1)


def ell_of_w(w):
    """ell(t) = w - sin 2t = w - (w^2-1): side of the centred axis-parallel core
    whose lines all have chord >= 1."""
    return w - (w * w - 1)


def interval_disjoint_open(a0, a1, b0, b1):
    """Open intervals (a0,a1),(b0,b1) disjoint."""
    return a1 <= b0 or b1 <= a0


def fstr(x):
    return str(x)


def flt_approx(x, digits=8):
    """Float, for display only."""
    return round(float(x), digits)
