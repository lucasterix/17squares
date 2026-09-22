"""Fraction-only outward enclosures of pi, sin, cos, w(t)=cos t+sin t for rational degree
arguments in [0,45].  Independent re-implementation (no producer code imported).
All returned pairs (lo,hi) satisfy lo <= true value <= hi.  No floating point."""
from fractions import Fraction as F

DEN = 10**30
def rdown(x):
    n, d = x.numerator, x.denominator
    return F((n * DEN) // d, DEN)
def rup(x):
    return -rdown(-x)

def atan_inv(n, terms=40):
    """enclosure of arctan(1/n), n>=2: alternating series, terms strictly decreasing."""
    x = F(1, n); s = F(0); prev = None
    for k in range(terms):
        prev = s
        s += F((-1)**k, 2*k+1) * x**(2*k+1)
    return (min(s, prev), max(s, prev))

def pi_enclosure():
    a5 = atan_inv(5); a239 = atan_inv(239)
    lo = 16*a5[0] - 4*a239[1]; hi = 16*a5[1] - 4*a239[0]
    return rdown(lo), rup(hi)

PI_LO, PI_HI = pi_enclosure()
assert F(314159, 100000) < PI_LO < PI_HI < F(314160, 100000)

def cos_enc(x, terms=30):
    """x rational in [0,1]. alternating Taylor series; consecutive partial sums bracket."""
    assert 0 <= x <= 1
    s = F(0); term = F(1); prev = None
    for k in range(terms):
        prev = s
        s += term
        term = -term * x * x / ((2*k+1)*(2*k+2))
    return rdown(min(s, prev)), rup(max(s, prev))

def sin_enc(x, terms=30):
    assert 0 <= x <= 1
    s = F(0); term = x; prev = None
    for k in range(terms):
        prev = s
        s += term
        term = -term * x * x / ((2*k+2)*(2*k+3))
    return rdown(min(s, prev)), rup(max(s, prev))

def rad_enc(deg):
    d = F(deg); assert 0 <= d <= 45
    return rdown(d * PI_LO / 180), rup(d * PI_HI / 180)

_cache = {}
def trig_enc(deg):
    """(cos_lo, cos_hi, sin_lo, sin_hi) for deg in [0,45]; cos decreasing, sin increasing."""
    d = F(deg)
    if d in _cache: return _cache[d]
    rlo, rhi = rad_enc(d)
    clo = cos_enc(rhi)[0]; chi = cos_enc(rlo)[1]
    slo = sin_enc(rlo)[0]; shi = sin_enc(rhi)[1]
    res = (clo, chi, slo, shi)
    _cache[d] = res
    return res

def w_enc(deg):
    clo, chi, slo, shi = trig_enc(deg)
    return rdown(clo + slo), rup(chi + shi)

if __name__ == "__main__":
    for d in (0, F(1,2), 1, 3, 6, 7, 8, 45):
        lo, hi = w_enc(d)
        print("w(%s) in [%.15f, %.15f]  width %.1e" % (d, float(lo), float(hi), float(hi-lo)))
