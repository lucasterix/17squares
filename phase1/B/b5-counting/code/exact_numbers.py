"""Exact comparisons (integer arithmetic) of the chain value f(45deg)=5/2+3/sqrt2 with counting frontiers.
x < 5/2 + 3/sqrt2  <=>  (x - 5/2) < 3/sqrt2  <=>  (x-5/2) <= 0 or 2(x-5/2)^2 < 9."""
from fractions import Fraction as F
import math, mpmath
mpmath.mp.dps = 40
f45 = mpmath.mpf(5) / 2 + 3 / mpmath.sqrt(2)
def below_f45(x):
    d = x - F(5, 2)
    return d <= 0 or 2 * d * d < 9
for name, x in [('R052 231001/50000', F(231001, 50000)), ('Kleddamag 461300/99853', F(461300, 99853)),
                ('repo 23099/5000', F(23099, 5000)), ('WP147 147/32', F(147, 32)), ('W1192 cap 149/32', F(149, 32))]:
    b = below_f45(x)
    d = x - F(5, 2)
    print(f"{name}: x={float(x):.8f}  x<f45: {b}   2(x-5/2)^2 = {2*d*d} vs 9  ; f45-x = {mpmath.nstr(f45 - mpmath.mpf(x.numerator)/x.denominator, 12)}")
print('f45 =', mpmath.nstr(f45, 30))
# chain function
def f(th):
    return (3 + 2 * mpmath.cos(th) + 3 * mpmath.sin(th)) / (mpmath.cos(th) + mpmath.sin(th))
thmin = mpmath.findroot(lambda t: mpmath.diff(f, t), mpmath.radians(31))
print('argmin f =', mpmath.nstr(mpmath.degrees(thmin), 12), 'deg, min =', mpmath.nstr(f(thmin), 12))
for d in (40, 45, 47.5, 50.1950410202322):
    print('f(%s deg) = %s' % (d, mpmath.nstr(f(mpmath.radians(d)), 15)))
