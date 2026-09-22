"""Family F — independent Fraction-only enclosures (no producer code imported).
Outward enclosures (lo, hi) with lo <= true value <= hi for pi, sin, cos, w = cos + sin,
for arguments given in DEGREES (rational) or RADIANS (rational), 0 <= x <= 45 deg.
No floating point anywhere in a decision path."""
from fractions import Fraction as F

_DEN = 10 ** 40
def _rd(x):  # round down to a multiple of 1/_DEN
    return F((x.numerator * _DEN) // x.denominator, _DEN)
def _ru(x):
    return -_rd(-x)

def _atan_inv(n, terms=60):
    """alternating series for arctan(1/n), n >= 2; returns (lo, hi)."""
    x = F(1, n); s = F(0); prev = None
    for k in range(terms):
        prev = s
        s += F((-1) ** k, 2 * k + 1) * x ** (2 * k + 1)
    return (min(s, prev), max(s, prev))

def pi_enclosure():
    a5 = _atan_inv(5); a239 = _atan_inv(239)
    return _rd(16 * a5[0] - 4 * a239[1]), _ru(16 * a5[1] - 4 * a239[0])

PI_LO, PI_HI = pi_enclosure()
assert F(3141592653589793, 10**15) < PI_LO < PI_HI < F(3141592653589794, 10**15)

def _cos_series(x, terms=40):
    """x rational, 0 <= x <= 1; alternating Taylor series with decreasing terms -> bracket."""
    assert 0 <= x <= 1
    s = F(0); term = F(1); prev = None
    for k in range(terms):
        prev = s; s += term
        term = -term * x * x / ((2 * k + 1) * (2 * k + 2))
    return _rd(min(s, prev)), _ru(max(s, prev))

def _sin_series(x, terms=40):
    assert 0 <= x <= 1
    s = F(0); term = x; prev = None
    for k in range(terms):
        prev = s; s += term
        term = -term * x * x / ((2 * k + 2) * (2 * k + 3))
    return _rd(min(s, prev)), _ru(max(s, prev))

def rad_enc_from_deg(deg):
    d = F(deg); assert 0 <= d <= 45
    return _rd(d * PI_LO / 180), _ru(d * PI_HI / 180)

def trig_enc_rad(rlo, rhi):
    """(cos_lo, cos_hi, sin_lo, sin_hi) for an angle in [rlo, rhi] subset [0, pi/4]."""
    assert 0 <= rlo <= rhi <= 1
    clo = _cos_series(rhi)[0]; chi = _cos_series(rlo)[1]
    slo = _sin_series(rlo)[0]; shi = _sin_series(rhi)[1]
    return clo, chi, slo, shi

def trig_enc(angle, unit='deg'):
    if unit == 'deg':
        rlo, rhi = rad_enc_from_deg(angle)
    else:
        rlo = rhi = F(angle)
    return trig_enc_rad(rlo, rhi)

def w_enc(angle, unit='deg'):
    clo, chi, slo, shi = trig_enc(angle, unit)
    return _rd(clo + slo), _ru(chi + shi)

def sc_enc(angle, unit='deg'):
    """enclosure of sin*cos (both nonnegative on [0,45 deg])."""
    clo, chi, slo, shi = trig_enc(angle, unit)
    return _rd(slo * clo), _ru(shi * chi)

if __name__ == "__main__":
    for a in (0, F(1, 2), 1, F(746, 100), F(15, 2), 8, F(81, 10), 45):
        lo, hi = w_enc(a)
        print("w(%s deg) in [%.15f, %.15f] width %.1e" % (a, float(lo), float(hi), float(hi - lo)))
    lo, hi = w_enc(F(1, 64), 'rad')
    print("w(1/64 rad) in [%.15f, %.15f]" % (float(lo), float(hi)))
