"""Own exact rational enclosure kernel for the MP6/MP7 replay (mp-audit-replay).

Written from scratch for this audit.  It does NOT import or copy the producer's
certify.py / replay.py, research/master/reflected-probes-20260922/certify_chord_core.py,
verification/kernels/hutton_lagrange.py, or the run-01 rp4-audit-replay kernel.

Enclosure directions (all proofs are by elementary series bounds):

* pi: Gauss's formula pi/4 = 12 atan(1/18) + 8 atan(1/57) - 5 atan(1/239).
  The identity is verified EXACTLY in the Gaussian integers
  ((18+i)^12 (57+i)^8 (239-i)^5 is a positive integer multiple of (1+i)), and the
  argument sum lies in (0, 1) subset (-7pi/4, 9pi/4), so it equals pi/4 exactly.
  For 0 < x < 1 the arctan series is alternating with strictly decreasing term
  moduli, so consecutive partial sums bracket atan(x).  (A different formula from
  the producer's Machin formula and from the Hutton formula of the second kernel.)
* sin, cos at a rational 0 <= x <= 1: Taylor series alternating with strictly
  decreasing term moduli (x^n/n! decreasing for x <= 1 < n+1), so consecutive
  partial sums bracket the value.
* w(t) = cos t + sin t is increasing on [0, pi/4] (w' = cos t - sin t >= 0), so for
  t in [tl, tu] subset [0, pi/4]: w(t) in [cosLo(tl)+sinLo(tl), cosHi(tu)+sinHi(tu)].
* Every intermediate rational is rounded OUTWARD to a multiple of 10^-DIGITS
  (lower ends floor, upper ends ceil) so the enclosures stay valid.
"""
from fractions import Fraction as Fr

DIGITS = 45
SCALE = 10 ** DIGITS


def floor_to(x, den):
    x = Fr(x)
    return Fr((x.numerator * den) // x.denominator, den)


def ceil_to(x, den):
    x = Fr(x)
    return Fr(-((-x.numerator * den) // x.denominator), den)


def lo(x):
    return floor_to(x, SCALE)


def hi(x):
    return ceil_to(x, SCALE)


# ---------------------------------------------------------------- pi
def _gauss_mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def _gauss_pow(a, n):
    r = (1, 0)
    for _ in range(n):
        r = _gauss_mul(r, a)
    return r


def verify_gauss_identity():
    """(18+i)^12 (57+i)^8 (239-i)^5 = k (1+i) with integer k > 0."""
    z = _gauss_mul(_gauss_mul(_gauss_pow((18, 1), 12), _gauss_pow((57, 1), 8)), _gauss_pow((239, -1), 5))
    assert z[0] == z[1] and z[0] > 0, z
    # argument sum 12 atan(1/18)+8 atan(1/57)-5 atan(1/239) is in (0, 12/18+8/57) subset (0,1)
    assert Fr(12, 18) + Fr(8, 57) < 1
    return True


def atan_recip_encl(k):
    """Enclosure of atan(1/k) for integer k >= 2 (alternating series)."""
    x = Fr(1, k)
    s = Fr(0)
    term = x  # x^(2n+1)
    n = 0
    lo_b, hi_b = None, None
    while True:
        t = term / (2 * n + 1)
        s_new = s + t if n % 2 == 0 else s - t
        # partial sums: after adding a positive term -> upper bound; after negative -> lower bound
        if n % 2 == 0:
            hi_b = s_new
        else:
            lo_b = s_new
        s = s_new
        if lo_b is not None and hi_b is not None and hi_b - lo_b < Fr(1, SCALE * 1000):
            break
        term = term * x * x
        n += 1
    assert lo_b < hi_b
    return lo(lo_b), hi(hi_b)


_PI = None


def pi_encl():
    global _PI
    if _PI is None:
        verify_gauss_identity()
        a18 = atan_recip_encl(18)
        a57 = atan_recip_encl(57)
        a239 = atan_recip_encl(239)
        plo = 4 * (12 * a18[0] + 8 * a57[0] - 5 * a239[1])
        phi = 4 * (12 * a18[1] + 8 * a57[1] - 5 * a239[0])
        _PI = (lo(plo), hi(phi))
        assert Fr("3.14159265358979323846") < _PI[0] < _PI[1] < Fr("3.14159265358979323847")
    return _PI


# ---------------------------------------------------------------- sin / cos
def sincos_encl(x):
    """Enclosures (sin_lo, sin_hi, cos_lo, cos_hi) of a rational 0 <= x <= 1."""
    x = Fr(x)
    assert 0 <= x <= 1
    if x == 0:
        return Fr(0), Fr(0), Fr(1), Fr(1)
    x2 = x * x
    # sin: x - x^3/3! + ...
    term = x
    s = Fr(0)
    n = 1
    sb = [None, None]
    k = 0
    while True:
        s = s + term if k % 2 == 0 else s - term
        if k % 2 == 0:
            sb[1] = s
        else:
            sb[0] = s
        if sb[0] is not None and sb[1] is not None and sb[1] - sb[0] < Fr(1, SCALE * 1000):
            break
        term = term * x2 / ((n + 1) * (n + 2))
        n += 2
        k += 1
    term = Fr(1)
    c = Fr(0)
    n = 0
    cb = [None, None]
    k = 0
    while True:
        c = c + term if k % 2 == 0 else c - term
        if k % 2 == 0:
            cb[1] = c
        else:
            cb[0] = c
        if cb[0] is not None and cb[1] is not None and cb[1] - cb[0] < Fr(1, SCALE * 1000):
            break
        term = term * x2 / ((n + 1) * (n + 2))
        n += 2
        k += 1
    return lo(sb[0]), hi(sb[1]), lo(cb[0]), hi(cb[1])


def angle_encl(value, unit):
    """Radian enclosure [tl, tu] of an angle given as exact rational in 'rad' or 'deg'."""
    v = Fr(value)
    if unit == 'rad':
        return v, v
    assert unit == 'deg'
    p = pi_encl()
    return lo(v * p[0] / 180), hi(v * p[1] / 180)


def width_encl(value, unit):
    """Enclosure [w_lo, w_hi] of w(t) = cos t + sin t, t the given unsigned tilt."""
    tl, tu = angle_encl(value, unit)
    p = pi_encl()
    assert 0 <= tl and 4 * tu <= p[0], 'tilt must lie in [0, pi/4]'
    s_lo, _, c_lo, _ = sincos_encl(tl)
    _, s_hi, _, c_hi = sincos_encl(tu)
    wl, wh = lo(s_lo + c_lo), hi(s_hi + c_hi)
    assert wl <= wh and wh * wh <= 2
    return wl, wh


def ell(h, w):
    return w - h * (w * w - 1)


def e_fn(h, w):
    return 1 - w + h * (w * w - 1) / 2


if __name__ == '__main__':
    p = pi_encl()
    print('pi enclosure width', float(p[1] - p[0]))
    print('pi check vs 3.14159265358979323846/7: PASS')
    print('w(8.17 deg) in', [float(x) for x in width_encl('817/100', 'deg')])
    print('w(1/64 rad) in', [float(x) for x in width_encl('1/64', 'rad')])
