"""cm_kernel.py -- exact rational enclosure kernel for the coverage-map worker.

Own code (Team A worker coverage-map, run 20260923-01). Standard library only,
fractions.Fraction throughout. Nothing is imported from any producer or auditor.

Enclosure directions (proof of correctness):
  * pi: Machin, pi = 16 atan(1/5) - 4 atan(1/239). For 0 < x <= 1 the series
    atan x = sum (-1)^k x^(2k+1)/(2k+1) has terms decreasing in absolute value,
    so partial sums alternately over- and under-estimate: an even number of
    terms gives a lower bound, an odd number an upper bound.
  * sin, cos for 0 <= x <= 1: Taylor series with terms decreasing in absolute
    value (x^n/n! with x <= 1), alternating, so the same bracketing applies.
  * degrees: x = d*pi/180 lies in [d*pi_lo/180, d*pi_hi/180]; on [0, pi/4]
    sin, tan and w = cos+sin are increasing and cos is decreasing, so
    lower bounds use the left end and upper bounds the right end.
  * sqrt: integer square roots floor/ceil at a fixed decimal scale.
All returned intervals (lo, hi) satisfy lo <= true value <= hi.
"""
from fractions import Fraction as Fr
from math import isqrt

V = Fr(11689, 2500)
GAMMA = Fr(1689, 2500)          # = V - 4
D_TA1 = Fr(34457, 20000)
S_CORE = Fr(3937, 4000)
NTERMS = 24
GRID = 10 ** 36   # outward rounding grid for all returned bounds


def rd_down(x):
    x = Fr(x)
    return Fr((x.numerator * GRID) // x.denominator, GRID)


def rd_up(x):
    x = Fr(x)
    return Fr(-((-x.numerator * GRID) // x.denominator), GRID)


def _atan_bounds(x):
    lo = hi = None
    s = Fr(0)
    for k in range(34):
        s += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2 == 0:
            hi = s          # odd number of terms -> upper bound
        else:
            lo = s          # even number of terms -> lower bound
    return lo, hi


def pi_bounds():
    a_lo, a_hi = _atan_bounds(Fr(1, 5))
    b_lo, b_hi = _atan_bounds(Fr(1, 239))
    return rd_down(16 * a_lo - 4 * b_hi), rd_up(16 * a_hi - 4 * b_lo)


PI_LO, PI_HI = pi_bounds()
assert PI_LO < PI_HI and PI_HI - PI_LO < Fr(1, 10 ** 34)
assert Fr(314159265358979, 10 ** 14) < PI_LO and PI_HI < Fr(314159265358980, 10 ** 14)


def _sin_bounds(x):
    """0 <= x <= 1 -> (lo, hi) for sin x."""
    assert 0 <= x <= 1
    s = Fr(0)
    lo = hi = None
    term = x
    for k in range(NTERMS):
        s += term if k % 2 == 0 else -term
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        term = term * x * x / ((2 * k + 2) * (2 * k + 3))
    return lo, hi


def _cos_bounds(x):
    assert 0 <= x <= 1
    s = Fr(0)
    lo = hi = None
    term = Fr(1)
    for k in range(NTERMS):
        s += term if k % 2 == 0 else -term
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        term = term * x * x / ((2 * k + 1) * (2 * k + 2))
    return lo, hi


def rad_interval(angle):
    """angle = ('deg', Fraction) or ('rad', Fraction) -> radian interval."""
    unit, val = angle
    val = Fr(val)
    if unit == 'rad':
        return val, val
    assert unit == 'deg'
    return rd_down(val * PI_LO / 180), rd_up(val * PI_HI / 180)


def trig(angle):
    """Enclosures of sin, cos, tan, w=cos+sin for an angle in [0, 45 deg]."""
    xl, xh = rad_interval(angle)
    assert 0 <= xl and xh <= 1
    sl, _ = _sin_bounds(xl)
    _, sh = _sin_bounds(xh)
    _, ch = _cos_bounds(xl)
    cl, _ = _cos_bounds(xh)
    sl, sh, cl, ch = rd_down(sl), rd_up(sh), rd_down(cl), rd_up(ch)
    return {
        'sin': (sl, sh), 'cos': (cl, ch),
        'tan': (rd_down(sl / ch), rd_up(sh / cl)),
        # w increasing on [0, pi/4] and w <= sqrt2 everywhere; the right end
        # is used only when it provably lies in [0, pi/4].
        'w': (_w_lo(xl) if xl <= PI_LO / 4 else Fr(1),
              _w_hi(xh) if xh <= PI_LO / 4 else sqrt_bounds(2)[1]),
    }


def _w_lo(x):
    sl, _ = _sin_bounds(x)
    cl, _ = _cos_bounds(x)
    return rd_down(sl + cl)


def _w_hi(x):
    _, sh = _sin_bounds(x)
    _, ch = _cos_bounds(x)
    return rd_up(sh + ch)


def deg_bounds_of_rad(r):
    """Degree interval of an exact radian value r."""
    r = Fr(r)
    return rd_down(r * 180 / PI_HI), rd_up(r * 180 / PI_LO)


SQ = 10 ** 40


def sqrt_bounds(q):
    q = Fr(q)
    assert q >= 0
    n = q.numerator * SQ * SQ // q.denominator
    lo = Fr(isqrt(n), SQ)
    hi = Fr(isqrt(n) + 1, SQ)
    assert lo * lo <= q <= hi * hi
    return lo, hi


def fold_tan(c, s):
    """tan of the unsigned folded tilt of a square with direction (c, s),
    c^2+s^2 > 0 not necessarily 1: min(|c|,|s|)/max(|c|,|s|). Exact."""
    a, b = abs(Fr(c)), abs(Fr(s))
    if a == 0 and b == 0:
        raise ValueError
    return min(a, b) / max(a, b)


def w_of_dir(c, s):
    """Enclosure of w = cos t + sin t of the folded tilt for direction (c,s):
    (|c|+|s|)/sqrt(c^2+s^2)."""
    c, s = abs(Fr(c)), abs(Fr(s))
    rl, rh = sqrt_bounds(c * c + s * s)
    return (c + s) / rh, (c + s) / rl


def f_ta1(w):
    """TA1 footprint f(w) = w - gamma (w^2 - 1); decreasing on [1, sqrt2]."""
    return w - GAMMA * (w * w - 1)
