"""cm2_kernel.py -- exact enclosure kernel of worker coverage-map-v2 (Team A, run 20260923-01, wave 5).

Own code, standard library only, fractions.Fraction throughout.  Nothing is
imported from any producer or auditor (in particular not from coverage-map/cm_kernel.py).

Angles.  An angle is a pair (unit, value) with unit 'deg' or 'rad' and value a
Fraction; all tilts lie in [0, 45] degrees.  Enclosures (lo, hi) always satisfy
lo <= true value <= hi.  Proof of the enclosure directions:

  * pi (Machin): pi = 16 atan(1/5) - 4 atan(1/239).  For 0 < x <= 1 the atan
    series has alternating terms of decreasing modulus, so a partial sum with an
    odd number of terms is an upper bound, one with an even number a lower bound.
    Upper bound of pi = 16*atan_hi(1/5) - 4*atan_lo(1/239) and conversely.
  * sin x, cos x for 0 <= x <= 1: alternating Taylor series whose terms decrease
    in modulus (x^n/n! with x <= 1), same bracketing rule.
  * radians of d degrees: [d*pi_lo/180, d*pi_hi/180]  (d >= 0).
  * on [0, pi/4] sin, w = cos+sin are increasing and cos is decreasing, hence
    enclosures of monotone functions use the matching end of the radian interval.
  * every returned bound is rounded outward on the grid 10^-40.
"""
from fractions import Fraction as Fr
from functools import lru_cache

V = Fr(11689, 2500)
GAMMA = V - 4
S_CORE = Fr(3937, 4000)
D_GAP = V - 4 * S_CORE          # 3693/5000
H_BAND = S_CORE - D_GAP         # 4913/20000
D_TA1 = Fr(34457, 20000)
GRID = 10 ** 40


def dn(x):
    x = Fr(x)
    return Fr((x.numerator * GRID) // x.denominator, GRID)


def up(x):
    x = Fr(x)
    return Fr(-((-x.numerator * GRID) // x.denominator), GRID)


def _atan_series(x, nterms=40):
    s = Fr(0)
    lo = hi = None
    p = x
    for k in range(nterms):
        s += p / (2 * k + 1) if k % 2 == 0 else -p / (2 * k + 1)
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        p = p * x * x
    return lo, hi


def _pi():
    a_lo, a_hi = _atan_series(Fr(1, 5))
    b_lo, b_hi = _atan_series(Fr(1, 239))
    return dn(16 * a_lo - 4 * b_hi), up(16 * a_hi - 4 * b_lo)


PI_LO, PI_HI = _pi()
assert PI_HI - PI_LO < Fr(1, 10 ** 38)
assert Fr(3141592653589793, 10 ** 15) < PI_LO < PI_HI < Fr(3141592653589794, 10 ** 15)


def _sin(x, nterms=30):
    assert 0 <= x <= 1
    s = Fr(0)
    lo = hi = None
    t = Fr(x)
    for k in range(nterms):
        s += t if k % 2 == 0 else -t
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        t = t * x * x / ((2 * k + 2) * (2 * k + 3))
    return lo, hi


def _cos(x, nterms=30):
    assert 0 <= x <= 1
    s = Fr(0)
    lo = hi = None
    t = Fr(1)
    for k in range(nterms):
        s += t if k % 2 == 0 else -t
        if k % 2 == 0:
            hi = s
        else:
            lo = s
        t = t * x * x / ((2 * k + 1) * (2 * k + 2))
    return lo, hi


@lru_cache(maxsize=None)
def rad(a):
    """Radian enclosure of an angle (unit, value)."""
    u, v = a
    v = Fr(v)
    if u == 'rad':
        return v, v
    assert u == 'deg' and v >= 0
    return dn(v * PI_LO / 180), up(v * PI_HI / 180)


def deg_encl(a):
    """Degree enclosure of an angle."""
    u, v = a
    v = Fr(v)
    if u == 'deg':
        return v, v
    return dn(v * 180 / PI_HI), up(v * 180 / PI_LO)


R64 = ('rad', Fr(1, 64))
ZERO = ('deg', Fr(0))
D45 = ('deg', Fr(45))


def D(x):
    """degree angle from a decimal string, int or Fraction."""
    return ('deg', Fr(x) if not isinstance(x, str) else Fr(x))


class Undecided(Exception):
    pass


def cmp(a, b):
    """-1, 0, +1 for a <, =, > b; exact.  Raises Undecided if the enclosures overlap
    without exact equality (never happens for the rational degree data used here)."""
    if a[0] == b[0]:
        x, y = Fr(a[1]), Fr(b[1])
        return (x > y) - (x < y)
    al, ah = rad(a)
    bl, bh = rad(b)
    if ah < bl:
        return -1
    if al > bh:
        return 1
    raise Undecided((a, b))


def le(a, b):
    return cmp(a, b) <= 0


def lt(a, b):
    return cmp(a, b) < 0


def key(a):
    """a float for sorting/printing only (never used in a decision)."""
    lo, hi = deg_encl(a)
    return float((lo + hi) / 2)


@lru_cache(maxsize=None)
def w_bounds(a):
    """Enclosure of w = cos t + sin t, t in [0, 45 deg] (w increasing there)."""
    xl, xh = rad(a)
    assert xl >= 0 and xh <= 1
    sl, _ = _sin(xl)
    cl, _ = _cos(xl)
    _, sh = _sin(xh)
    _, ch = _cos(xh)
    lo = dn(sl + cl)
    hi = up(sh + ch)
    two_hi = Fr(141421356237309504880168872420969808, 10 ** 35)  # > sqrt2
    assert two_hi * two_hi > 2
    return max(lo, Fr(1)), min(hi, two_hi)


def b_bounds(a):
    """b = 1/w (decreasing in the tilt)."""
    lo, hi = w_bounds(a)
    return dn(1 / hi), up(1 / lo)


def ell_lo(a):
    """Lower bound of the core side ell(t) = (1 - (w-1)^2 (w+1)) / w, decreasing in w."""
    _, wh = w_bounds(a)
    return dn((1 - (wh - 1) ** 2 * (wh + 1)) / wh)


def f_ta1(w):
    """TA1 footprint f(w) = w - gamma (w^2-1); decreasing on [1, sqrt2] since 2 gamma w > 1."""
    return w - GAMMA * (w * w - 1)


def tan_bounds_deg(d):
    """Enclosure of tan(d degrees), 0 <= d <= 45."""
    xl, xh = rad(('deg', Fr(d)))
    sl, _ = _sin(xl)
    _, ch = _cos(xl)
    _, sh = _sin(xh)
    cl, _ = _cos(xh)
    return dn(sl / ch), up(sh / cl)


def tan_bounds(a):
    xl, xh = rad(a)
    sl, _ = _sin(xl)
    _, ch = _cos(xl)
    _, sh = _sin(xh)
    cl, _ = _cos(xh)
    return dn(sl / ch), up(sh / cl)


def selftest():
    # 1/64 rad lies in (0.8952, 0.8953) degrees
    lo, hi = deg_encl(R64)
    assert Fr(8952, 10000) < lo and hi < Fr(8953, 10000)
    assert cmp(R64, D('0.9')) == -1 and cmp(R64, D('0.895')) == 1
    # w(45) close to sqrt2, w(0)=1
    wl, wh = w_bounds(D(45))
    assert wl * wl < 2 < wh * wh + Fr(1, 10 ** 30)
    assert w_bounds(ZERO) == (1, 1) or w_bounds(ZERO)[0] == 1
    # h^2
    assert H_BAND == Fr(4913, 20000) and D_GAP == Fr(3693, 5000)
    # ell(1/64 rad) >= s (core lemma constant, margin ~2.29e-6)
    assert ell_lo(R64) >= S_CORE
    return True


if __name__ == '__main__':
    print('CM2_KERNEL SELFTEST', 'PASS' if selftest() else 'FAIL')
