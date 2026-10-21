"""my_kernel.py -- third, independent rational trigonometric kernel.

Worker rp4-audit-replay (Team A, round 20260922-01). Standard library only.
Nothing is imported from the producer's certify_chord_core.py,
certify_four_tilted.py, replay_with_independent_kernel.py or from
verification/kernels/hutton_lagrange.py.

CONSTRUCTION (deliberately different from the two existing kernels, which use
Machin's arctangent formula with alternating partial sums, respectively
Hutton's arctangent formula with Taylor/Lagrange remainders):

  pi   : Archimedes' polygon doubling.  For n = 2^k,
             n*sin(pi/n) < pi < n*tan(pi/n)                       (P1)
         sin(pi/2^k), cos(pi/2^k) are obtained from sin(pi/4)=cos(pi/4)=sqrt(1/2)
         by the exact half-angle formulas
             sin(t/2) = sqrt((1-cos t)/2),  cos(t/2) = sqrt((1+cos t)/2)   (P2)
         (valid for 0 < t <= pi/2, where both roots are the positive ones),
         with every square root enclosed by INTEGER square roots (math.isqrt).

  sin,cos of a rational x in [0, 6/5]:  halve the argument m times to
         y = x/2^m (exact rational), use the ELEMENTARY bounds
             y - y^3/6 <= sin y <= y,   1 - y^2/2 <= cos y <= 1 - y^2/2 + y^4/24  (P4)
         (y >= 0), then double m times with the exact double-angle formulas
             sin 2y = 2 sin y cos y,   cos 2y = cos^2 y - sin^2 y             (P5)
         rounding every intermediate enclosure OUTWARDS to denominator 10^D.

PROOFS OF THE INGREDIENTS.
 (P1) For 0 < t < pi/2:  f(t)=t-sin t has f(0)=0, f'(t)=1-cos t>0, so sin t<t;
      g(t)=tan t-t has g(0)=0, g'(t)=tan^2 t>0, so t<tan t.  Multiply by n.
 (P2) cos t = 1-2sin^2(t/2) = 2cos^2(t/2)-1; for 0<t<=pi/2 both sin(t/2) and
      cos(t/2) are positive, so they equal the positive square roots.
 (P3) Integer-sqrt enclosure: for integers N>=0, M>=1,
      isqrt(N*M^2)/M <= sqrt(N) <= (isqrt(N*M^2)+1)/M, because
      isqrt(z)^2 <= z < (isqrt(z)+1)^2.  For a rational r=p/q>=0 use
      sqrt(r)=sqrt(p*q)/q.
 (P4) Four integrations of cos u <= 1 on [0,y]:  sin y <= y;  then
      cos y = 1 - int_0^y sin u du >= 1 - y^2/2;  then
      sin y = int_0^y cos u du >= y - y^3/6;  then
      cos y = 1 - int_0^y sin u du <= 1 - y^2/2 + y^4/24.  All for y>=0.
 (P5) If 0 <= s_lo <= sin y <= s_hi and 0 <= c_lo <= cos y <= c_hi then
      2 s_lo c_lo <= sin 2y <= 2 s_hi c_hi and
      c_lo^2 - s_hi^2 <= cos 2y <= c_hi^2 - s_lo^2  (monotonicity of products
      and squares of non-negative numbers).  Non-negativity of every lower
      bound is asserted at each step (all angles here are < pi/2).
 Rounding a lower bound down and an upper bound up preserves an enclosure.

Every decision in this file is a fractions.Fraction comparison.  Floats occur
only in the labelled display helper `dec` (which is exact: it prints the
truncated decimal expansion of a Fraction using integer arithmetic).
"""
from fractions import Fraction as F
from math import isqrt

# ---------------------------------------------------------------- rounding --
def rdown(x, D):
    """Largest multiple of 10^-D that is <= x (floor)."""
    x = F(x); n = 10 ** D
    return F((x.numerator * n) // x.denominator, n)

def rup(x, D):
    """Smallest multiple of 10^-D that is >= x (ceil)."""
    return -rdown(-x, D)

def dec(x, digits=30):
    """Exact decimal display (truncated toward zero) of a Fraction; display only."""
    x = F(x); sign = '-' if x < 0 else ''; x = abs(x)
    ip = x.numerator // x.denominator
    frac = x - ip
    digs = (frac.numerator * 10 ** digits) // frac.denominator
    return f"{sign}{ip}.{str(digs).rjust(digits, '0')}"

# ------------------------------------------------------------------- sqrt --
def sqrt_enclosure(r, D):
    """(lo, hi) rationals with lo <= sqrt(r) <= hi, r >= 0 rational.  (P3)"""
    r = F(r)
    assert r >= 0
    p, q = r.numerator, r.denominator
    M = 10 ** D
    z = isqrt(p * q * M * M)
    lo = F(z, q * M)
    hi = F(z + 1, q * M)
    assert lo * lo <= r <= hi * hi
    return lo, hi

# --------------------------------------------------------------------- pi --
def pi_enclosure(k=45, D=90):
    """(pi_lo, pi_hi) by Archimedes doubling from the square to the 2^k-gon."""
    # angle t = pi/4: sin = cos = sqrt(1/2)
    s_lo, s_hi = sqrt_enclosure(F(1, 2), D)
    c_lo, c_hi = s_lo, s_hi
    level = 2                       # t = pi/2^level
    while level < k:
        # (P2) with outward enclosure directions: sin(t/2) increases as cos t decreases
        ns_lo = sqrt_enclosure((1 - c_hi) / 2, D)[0]
        ns_hi = sqrt_enclosure((1 - c_lo) / 2, D)[1]
        nc_lo = sqrt_enclosure((1 + c_lo) / 2, D)[0]
        nc_hi = sqrt_enclosure((1 + c_hi) / 2, D)[1]
        s_lo, s_hi, c_lo, c_hi = ns_lo, ns_hi, nc_lo, nc_hi
        level += 1
    assert 0 < s_lo <= s_hi and 0 < c_lo <= c_hi
    n = 2 ** k
    pi_lo = n * s_lo                 # n sin(pi/n) < pi   (P1)
    pi_hi = n * s_hi / c_lo          # pi < n tan(pi/n) <= n s_hi / c_lo
    return pi_lo, pi_hi

PI_LO, PI_HI = pi_enclosure()
# Cross-check requested by the brief (these two decimals are inputs to a comparison only).
assert F('3.14159265358979323846') < PI_LO < PI_HI < F('3.14159265358979323847'), (PI_LO, PI_HI)

# ---------------------------------------------------------------- sin/cos --
def sincos_enclosure(x, m=48, D=70):
    """((s_lo,s_hi),(c_lo,c_hi)) enclosing (sin x, cos x) for rational 0 <= x <= 6/5."""
    x = F(x)
    assert 0 <= x <= F(6, 5), x
    y = x / 2 ** m                                  # exact rational
    s_lo, s_hi = y - y ** 3 / 6, y                  # (P4)
    c_lo, c_hi = 1 - y * y / 2, 1 - y * y / 2 + y ** 4 / 24
    s_lo, s_hi, c_lo, c_hi = rdown(s_lo, D), rup(s_hi, D), rdown(c_lo, D), rup(c_hi, D)
    for _ in range(m):                               # (P5)
        assert s_lo >= 0 and c_lo >= 0
        ns_lo = rdown(2 * s_lo * c_lo, D)
        ns_hi = rup(2 * s_hi * c_hi, D)
        nc_lo = rdown(c_lo * c_lo - s_hi * s_hi, D)
        nc_hi = rup(c_hi * c_hi - s_lo * s_lo, D)
        s_lo, s_hi, c_lo, c_hi = ns_lo, ns_hi, nc_lo, nc_hi
    assert s_lo <= s_hi and c_lo <= c_hi and c_lo > 0
    return (s_lo, s_hi), (c_lo, c_hi)

def rad_enclosure(value, unit):
    """Enclosure of the angle in radians.  unit 'rad': exact; 'deg': via PI enclosure."""
    v = F(value)
    assert v >= 0
    if unit == 'rad':
        return v, v
    if unit == 'deg':
        return v * PI_LO / 180, v * PI_HI / 180
    raise ValueError(unit)

def sin_enclosure(value, unit):
    """sin is increasing on [0, pi/2]: sin(x) in [sin(x_lo)_lo, sin(x_hi)_hi]."""
    x_lo, x_hi = rad_enclosure(value, unit)
    return sincos_enclosure(x_lo)[0][0], sincos_enclosure(x_hi)[0][1]

def cos_enclosure(value, unit):
    """cos is decreasing on [0, pi/2]: cos(x) in [cos(x_hi)_lo, cos(x_lo)_hi]."""
    x_lo, x_hi = rad_enclosure(value, unit)
    return sincos_enclosure(x_hi)[1][0], sincos_enclosure(x_lo)[1][1]

def tan_enclosure(value, unit):
    (s_lo, s_hi) = sin_enclosure(value, unit)
    (c_lo, c_hi) = cos_enclosure(value, unit)
    return s_lo / c_hi, s_hi / c_lo

def w_enclosure(value, unit):
    """w(t) = cos t + sin t.  w'(t) = cos t - sin t >= 0 on [0, pi/4], so w is
    increasing there: w(t) in [w(t_lo), w(t_hi)] and each endpoint value is
    enclosed by summing the sin and cos enclosures at that endpoint.
    Requires the angle interval to lie in [0, pi/4]; asserted via x_hi <= 0.79
    (0.79 > pi/4 = 0.785..., so the assertion below is only a coarse guard and
    the exact guard x_hi <= PI_HI/4 is also asserted)."""
    x_lo, x_hi = rad_enclosure(value, unit)
    assert x_hi <= PI_LO / 4 or x_hi <= F(1, 1) and x_hi * 4 <= PI_HI, x_hi
    (a_lo, a_hi), (b_lo, b_hi) = sincos_enclosure(x_lo)
    (c_lo, c_hi), (d_lo, d_hi) = sincos_enclosure(x_hi)
    return a_lo + b_lo, c_hi + d_hi

# ------------------------------------------------------------ self tests --
def _selftest():
    D = 60
    r2_lo, r2_hi = sqrt_enclosure(2, D)
    # sin(pi/4) = cos(pi/4) = sqrt(2)/2 ; w(pi/4) = sqrt 2
    x_lo, x_hi = PI_LO / 4, PI_HI / 4
    (s_lo, _), (_, c_hi) = sincos_enclosure(x_lo)
    (_, s_hi), (c_lo, _) = sincos_enclosure(x_hi)
    assert s_lo <= r2_hi / 2 and s_hi >= r2_lo / 2
    assert c_lo <= r2_hi / 2 and c_hi >= r2_lo / 2
    # sin(pi/6) = 1/2, cos(pi/3) = 1/2
    assert sincos_enclosure(PI_LO / 6)[0][0] <= F(1, 2) <= sincos_enclosure(PI_HI / 6)[0][1]
    assert sincos_enclosure(PI_HI / 3)[1][0] <= F(1, 2) <= sincos_enclosure(PI_LO / 3)[1][1]
    # sin^2 + cos^2 encloses 1 at a few rational arguments
    for x in (F(1, 64), F(1, 10), F(1, 3), F(1), F(11, 10)):
        (s_lo, s_hi), (c_lo, c_hi) = sincos_enclosure(x)
        assert s_lo ** 2 + c_lo ** 2 <= 1 <= s_hi ** 2 + c_hi ** 2
        assert s_hi - s_lo < F(1, 10 ** 28) and c_hi - c_lo < F(1, 10 ** 28), (s_hi - s_lo, c_hi - c_lo)
    # sin(pi/2) = 1 needs x up to 1.5708; allowed max is 1.2, so test 2*sin(x)cos(x) = sin(2x) instead:
    (s_lo, s_hi), (c_lo, c_hi) = sincos_enclosure(F(3, 5))
    (t_lo, t_hi), _ = sincos_enclosure(F(6, 5))
    assert 2 * s_lo * c_lo <= t_hi and 2 * s_hi * c_hi >= t_lo
    # 1/64 rad ~ 0.895 degrees: w(1/64) in (1.0155, 1.0156)
    w_lo, w_hi = w_enclosure(F(1, 64), 'rad')
    assert F('1.0155') < w_lo < w_hi < F('1.0156')
    return True

if __name__ == '__main__':
    print('PI_LO =', dec(PI_LO, 40))
    print('PI_HI =', dec(PI_HI, 40))
    print('pi enclosure width =', dec(PI_HI - PI_LO, 60))
    assert _selftest()
    w_lo, w_hi = w_enclosure(F(1, 64), 'rad')
    print('w(1/64 rad) in [', dec(w_lo, 35), ',', dec(w_hi, 35), ']  width', dec(w_hi - w_lo, 45))
    w_lo, w_hi = w_enclosure(F(207, 25), 'deg')
    print('w(8.28 deg)  in [', dec(w_lo, 35), ',', dec(w_hi, 35), ']  width', dec(w_hi - w_lo, 45))
    print('my_kernel self-test PASS')
