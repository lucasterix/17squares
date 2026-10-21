"""xc_trig.py -- exact trigonometric enclosures for the non-author audit xaudit-c13-residual-2.
Own code (no import of the producer's code).  Standard library, fractions.Fraction only.
Never run with python -O (assertions are checks).

* atan_bounds(x): rationals lo <= atan(x) <= hi for rational 0 < x <= 1, from the alternating series
  sum (-1)^k x^(2k+1)/(2k+1) (terms decrease in absolute value because 0 < x <= 1, so consecutive
  partial sums bracket the limit).
* PI_LO < pi < PI_HI from Euler's identity pi/4 = atan(1/2) + atan(1/3)
  (tan(atan(1/2)+atan(1/3)) = (1/2+1/3)/(1-1/6) = 1 and both angles lie in (0, pi/4)).
* tau_upper(deg) / tau_lower(deg): dyadic rationals tau with tau >= tan(deg*pi/360) (resp. <=),
  certified through atan_bounds and the pi enclosure (atan is increasing).
* rot(tau): exact cos, sin of the rotation angle 2*atan(tau) (rational parametrisation).
* sincos_bounds(x): enclosures of sin x, cos x for rational 0 <= x <= 1 (alternating Taylor series).
"""
from fractions import Fraction as Fr
import math

V = Fr(11689, 2500); s = Fr(3937, 4000); d = V - 4 * s; h = s - d

def atan_bounds(x, terms=80):
    x = Fr(x); assert 0 < x <= 1
    S = Fr(0); term = x; k = 0; parts = []
    while k < terms:
        S += term / (2 * k + 1) if k % 2 == 0 else -term / (2 * k + 1)
        parts.append(S); k += 1; term *= x * x
    a, b = parts[-2], parts[-1]
    return min(a, b), max(a, b)

def _pi():
    l2, u2 = atan_bounds(Fr(1, 2)); l3, u3 = atan_bounds(Fr(1, 3))
    lo, hi = 4 * (l2 + l3), 4 * (u2 + u3)
    assert Fr(3141592, 1000000) < lo < hi < Fr(3141593, 1000000)
    return lo, hi

PI_LO, PI_HI = _pi()

def tau_upper(deg, den=2 ** 40):
    """dyadic tau with atan(tau) >= deg*pi/360, i.e. tau >= tan(deg deg / 2)."""
    deg = Fr(deg); assert 0 < deg < 90
    g = math.tan(float(deg) * math.pi / 360)
    k = math.ceil(g * den) + 4
    while True:
        tau = Fr(k, den); lo, _ = atan_bounds(tau)
        if lo >= deg * PI_HI / 360:
            return tau
        k += 4

def tau_lower(deg, den=2 ** 40):
    """dyadic tau with atan(tau) <= deg*pi/360."""
    deg = Fr(deg); assert 0 < deg < 90
    g = math.tan(float(deg) * math.pi / 360)
    k = math.floor(g * den) - 4
    while True:
        tau = Fr(k, den); _, hi = atan_bounds(tau)
        if hi <= deg * PI_LO / 360:
            return tau
        k -= 4

def rot(tau):
    tau = Fr(tau); q = 1 + tau * tau
    return (1 - tau * tau) / q, 2 * tau / q

def sincos_bounds(x, terms=40):
    """x rational in [0,1]: (slo, shi, clo, chi)."""
    x = Fr(x); assert 0 <= x <= 1
    S = Fr(0); t = x; ps = []
    for k in range(terms):
        S += t if k % 2 == 0 else -t
        ps.append(S); t = t * x * x / ((2 * k + 2) * (2 * k + 3))
    C = Fr(0); t = Fr(1); pc = []
    for k in range(terms):
        C += t if k % 2 == 0 else -t
        pc.append(C); t = t * x * x / ((2 * k + 1) * (2 * k + 2))
    return min(ps[-2:]), max(ps[-2:]), min(pc[-2:]), max(pc[-2:])

if __name__ == '__main__':
    print('pi in', float(PI_LO), float(PI_HI))
    for dg in (Fr(9, 10), 12, 17, Fr(286, 10)):
        lo, hi = tau_lower(dg), tau_upper(dg)
        assert lo < hi
        print('tilt', dg, 'deg: tau in', float(lo), float(hi), 'float tan(t/2) =', math.tan(float(dg) * math.pi / 360))
    print('XC_TRIG OK')
