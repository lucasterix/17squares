"""Own rational enclosure kernel (rp4-audit-adversary). Standard library only.

Independent of the producer's certify_chord_core.py: pi via
pi/4 = 4 arctan(1/5) - arctan(1/239) (Machin) but bracketed with Leibniz-series
remainder bounds and rounded outward to 10^-45; sin/cos by Taylor series with
explicit Lagrange remainder |x|^(n+1)/(n+1)!, rounded outward.
Every returned pair (lo, hi) is a proved enclosure: lo <= f(x) <= hi.
"""
from fractions import Fraction as Fr
from math import factorial

V = Fr(11689, 2500)
SQRT2_LO, SQRT2_HI = Fr(141421356237, 10**11), Fr(141421356238, 10**11)
assert SQRT2_LO**2 < 2 < SQRT2_HI**2

def _fl(x, den=10**45):
    return Fr((x.numerator * den) // x.denominator, den)
def _ce(x, den=10**45):
    return -_fl(-x, den)

def arctan_inv(n, terms=40):
    """Enclosure of arctan(1/n) for integer n>=2: alternating series, partial
    sums through an even and an odd index bracket the value."""
    x = Fr(1, n)
    s_even = Fr(0)
    for k in range(terms):
        s_even += (-1)**k * x**(2*k+1) / (2*k+1)
    s_next = s_even + (-1)**terms * x**(2*terms+1) / (2*terms+1)
    lo, hi = min(s_even, s_next), max(s_even, s_next)
    return _fl(lo), _ce(hi)

_a5 = arctan_inv(5); _a239 = arctan_inv(239)
PI_LO = _fl(16*_a5[0] - 4*_a239[1]); PI_HI = _ce(16*_a5[1] - 4*_a239[0])
assert Fr('3.14159265358979323846264') < PI_LO < PI_HI < Fr('3.14159265358979323846265')

def sin_cos_enclosure(lo, hi, N=30):
    """Enclosures of sin and cos on the rational interval [lo,hi] subset of
    [0, pi/4] (sin increasing, cos decreasing there). Taylor to order N with
    Lagrange remainder |x|^(N+1)/(N+1)!."""
    assert 0 <= lo <= hi < Fr(0.7854)
    def taylor(x, sine):
        s = Fr(0); k0 = 1 if sine else 0
        for k in range(k0, N+1):
            if (k - k0) % 2 == 0: pass
            if sine and k % 2 == 1:
                s += (-1)**((k-1)//2) * x**k / factorial(k)
            elif (not sine) and k % 2 == 0:
                s += (-1)**(k//2) * x**k / factorial(k)
        rem = x**(N+1) / factorial(N+1)
        return _fl(s - rem), _ce(s + rem)
    s_lo = taylor(lo, True)[0]; s_hi = taylor(hi, True)[1]
    c_lo = taylor(hi, False)[0]; c_hi = taylor(lo, False)[1]
    return (s_lo, s_hi), (c_lo, c_hi)

def angle_interval(value, unit):
    value = Fr(value)
    if unit == 'rad':
        return value, value
    assert unit == 'deg'
    return value*PI_LO/180, value*PI_HI/180

def width_enclosure(value, unit):
    """Enclosure of w(t)=cos t + sin t at the angle `value` (rad or deg)."""
    lo, hi = angle_interval(value, unit)
    (slo, shi), (clo, chi) = sin_cos_enclosure(lo, hi)
    return _fl(slo + clo), _ce(shi + chi)

def tan_enclosure(value, unit):
    lo, hi = angle_interval(value, unit)
    (slo, shi), (clo, chi) = sin_cos_enclosure(lo, hi)
    return _fl(slo/chi), _ce(shi/clo)

def ell(H, w):
    return w - H*(w*w - 1)
def e_fun(H, w):
    return 1 - w + H*(w*w - 1)/2

if __name__ == '__main__':
    print('pi in', float(PI_LO), float(PI_HI), 'width', float(PI_HI-PI_LO))
    for v,u in [('1/64','rad'),('8.28','deg'),('4.7','deg'),('7.76','deg'),('45','deg')]:
        w = width_enclosure(v,u); print(v,u,'w in',[str(float(x)) for x in w], 'enc width', float(w[1]-w[0]))
    print('tan 4.7deg', [float(x) for x in tan_enclosure('4.7','deg')])
