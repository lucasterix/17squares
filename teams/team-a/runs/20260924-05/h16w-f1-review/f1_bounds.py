#!/usr/bin/env python3
"""h16w-f1-review: own exact bounds for the thresholds in Team B's H16W wording repair.

Own code (no producer code imported).  Exact rational arithmetic only (fractions.Fraction,
math.isqrt).  Run from the worktree root:
    /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/h16w-f1-review/f1_bounds.py
Expected last line: F1 BOUNDS PASS

Enclosure directions:
  * sqrt(N) in [a/S, (a+1)/S] with a = isqrt(N*S^2)            (exact integer floor);
  * atan(x), 0 < x < 1: alternating series with strictly decreasing terms, so the partial sum
    ending in a '+' term is an upper bound and the one ending in a '-' term a lower bound;
  * pi = 16 atan(1/5) - 4 atan(1/239) (Machin), bounds combined with the correct signs;
  * cos/sin at x in (0,1): alternating Taylor series, same bracketing rule;
  * all maps used are monotone on the intervals where they are applied (stated at each use).
"""
from fractions import Fraction as F
from math import isqrt
import json, sys

NT = 40  # number of series terms (far more than needed)


def sqrt_bounds(num, den, digits=40):
    """sqrt(num/den) enclosed; num, den positive ints."""
    S = 10 ** digits
    # sqrt(num/den) = sqrt(num*den)/den
    a = isqrt(num * den * S * S)
    lo, hi = F(a, S * den), F(a + 1, S * den)
    assert lo * lo <= F(num, den) <= hi * hi
    return lo, hi


def atan_bounds(x):
    """0 < x < 1 rational: (lo, hi) with lo <= atan(x) <= hi."""
    assert 0 < x < 1
    s, term, sums = F(0), x, []
    x2 = x * x
    for k in range(NT):
        s += (-1) ** k * term / (2 * k + 1)
        sums.append(s)
        term *= x2
    # last two partial sums: index NT-1 (odd -> ends with '-', lower), NT-2 (even -> upper)
    lo = sums[NT - 1] if (NT - 1) % 2 == 1 else sums[NT - 2]
    hi = sums[NT - 2] if (NT - 1) % 2 == 1 else sums[NT - 1]
    assert lo < hi
    return lo, hi


def pi_bounds():
    a5l, a5h = atan_bounds(F(1, 5))
    a239l, a239h = atan_bounds(F(1, 239))
    return 16 * a5l - 4 * a239h, 16 * a5h - 4 * a239l


PI_LO, PI_HI = pi_bounds()
assert F(314159265358979, 10 ** 14) < PI_LO < PI_HI < F(314159265358980, 10 ** 14)


def sincos_bounds(x):
    """0 < x < 1 rational: bounds for sin x and cos x (alternating Taylor series)."""
    assert 0 < x < 1
    def alt(first_pow):
        s, sums = F(0), []
        fact, p = 1, first_pow
        for k in range(1, p + 1):
            fact *= k
        term = x ** p / fact
        for k in range(NT):
            s += (-1) ** k * term
            sums.append(s)
            term = term * x * x / ((p + 2 * k + 1) * (p + 2 * k + 2))
        lo = sums[NT - 1] if (NT - 1) % 2 == 1 else sums[NT - 2]
        hi = sums[NT - 2] if (NT - 1) % 2 == 1 else sums[NT - 1]
        return lo, hi
    return alt(1), alt(0)


def half_angle_param_bounds(w):
    """w = p/q in [1, sqrt2): the unique m in [0, sqrt2-1] with (1-m^2+2m)/(1+m^2) = w is
    m = (1 - sqrt(2 - w^2))/(1 + w).  m is decreasing in the square root, so the square-root
    enclosure is used with swapped ends."""
    p, q = w.numerator, w.denominator
    r_lo, r_hi = sqrt_bounds(2 * q * q - p * p, q * q)   # sqrt(2 - w^2)
    return (1 - r_hi) / (1 + w), (1 - r_lo) / (1 + w)


def t_deg_bounds(w):
    """t(w) = 2 atan(m) in degrees.  atan is increasing, 1/pi is decreasing in pi."""
    m_lo, m_hi = half_angle_param_bounds(w)
    lo = 360 * atan_bounds(m_lo)[0] / PI_HI
    hi = 360 * atan_bounds(m_hi)[1] / PI_LO
    return lo, hi


ok = True
def check(cond, msg):
    global ok
    print(('PASS ' if cond else 'FAIL ') + msg)
    ok = ok and bool(cond)


# --- 1. the exact form of t(21/20) -------------------------------------------------------
w3 = F(21, 20)
# m* = (20 - sqrt359)/41 is the smaller root of 41 m^2 - 40 m + 1 = 0, i.e. of
# (1+w)m^2 - 2m + (w-1) = 0 multiplied by 20; that equation is w(m) = w for m != ...
check((1 + w3) * 20 == 41 and 2 * 20 == 40 and (w3 - 1) * 20 == 1,
      '(1+w)m^2 - 2m + (w-1) = 0 at w=21/20 is 41 m^2 - 40 m + 1 = 0 (times 20)')
# discriminant form: m = (1 - sqrt(2-w^2))/(1+w) = (20 - sqrt(400*2 - 441))/41 = (20 - sqrt359)/41
check(400 * 2 - 441 == 359, '2 - (21/20)^2 = 359/400, so m* = (20 - sqrt 359)/41')
# m* in (0, sqrt2 - 1): then t = 2 atan m* in (0, pi/4) and w(m) is increasing there,
# so 2 atan m* = arcsin(w/sqrt2) - pi/4 (the branch with t + pi/4 in [pi/4, pi/2]).
m_lo, m_hi = half_angle_param_bounds(w3)
s2_lo, s2_hi = sqrt_bounds(2, 1)
check(0 < m_lo and m_hi < s2_lo - 1, 'm* in (0, sqrt2 - 1) (exact enclosure)')

# --- 2. decimal brackets -----------------------------------------------------------------
lo3, hi3 = t_deg_bounds(w3)
check(F('2.94157493') < lo3 and hi3 < F('2.94157494'),
      't(21/20) in (2.94157493, 2.94157494) deg  [lo-2.94157493=%.3e, 2.94157494-hi=%.3e]'
      % (float(lo3 - F('2.94157493')), float(F('2.94157494') - hi3)))
check(F('2.94157') < lo3 and hi3 < F('2.94158'), 't(21/20) in (2.94157, 2.94158) deg (the new .tex bracket)')
check(hi3 < F('2.9416'), 't(21/20) < 2.9416 deg: a flat "tau_3 > 2.9416 deg" overstates M3')
check(lo3 > F('2.9415'), 't(21/20) > 2.9415 deg: "tau_3 > 2.9415 deg" is implied by M3')
check(lo3 > F('2.94'), 't(21/20) > 2.94 deg: the band (2.94 deg, t(21/20)] is nonempty')

w2 = F(5479, 5000)
lo2, hi2 = t_deg_bounds(w2)
check(lo2 > F('5.79'), 't(5479/5000) > 5.79 deg  [t in (%.9f, %.9f)]' % (float(lo2), float(hi2)))

# --- 3. independent second route for t(21/20): cos t + sin t at candidate endpoints ------
# For x in (0, pi/4) the map x -> cos x + sin x is strictly increasing.  Put
# x_a = 2.94157493 deg and x_b = 2.94157494 deg in radians, enclose them using pi bounds, and
# show w(x_a) < 21/20 < w(x_b), where w(x) = cos x + sin x is evaluated by Taylor bounds at
# rational endpoints of the radian enclosure (monotonicity gives the direction).
def w_upper_at_deg(d):
    x_hi = d * PI_HI / 180            # upper radian endpoint
    (s_lo, s_hi), (c_lo, c_hi) = sincos_bounds(x_hi)
    return c_hi + s_hi                # w increasing: w(x) <= w(x_hi) <= c_hi + s_hi
def w_lower_at_deg(d):
    x_lo = d * PI_LO / 180
    (s_lo, s_hi), (c_lo, c_hi) = sincos_bounds(x_lo)
    return c_lo + s_lo
check(w_upper_at_deg(F('2.94157493')) < w3 < w_lower_at_deg(F('2.94157494')),
      'second route: w(2.94157493 deg) < 21/20 < w(2.94157494 deg)')
check(w_lower_at_deg(F('2.9416')) > w3,
      'second route: w(2.9416 deg) > 21/20, i.e. tilt 2.9416 deg already has width > 21/20')
check(w_upper_at_deg(F('5.79')) < w2, 'second route: w(5.79 deg) < 5479/5000')

# --- 4. negative control: E1 lies in the stated uncovered set ---------------------------
# E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as rationals;
# they approximate the algebraic E1 to ~1e-59, far below every margin printed here).
w9_hi = w_upper_at_deg(F(9))          # upper bound for cos 9deg + sin 9deg
d = json.load(open('archive/legacy_workspace/candidate_data.json'))
ws = sorted((abs(F(s['cos'])) + abs(F(s['sin'])) for s in d['squares']), reverse=True)
L = F(d['L'])
check(L <= F(11689, 2500), 'E1: L = U <= V')
check(ws[0] > w9_hi, 'E1: tau_1 > 9 deg (width %.6f > w(9deg) <= %.6f)' % (float(ws[0]), float(w9_hi)))
check(ws[1] > w2, 'E1: tau_2 > t(5479/5000)')
check(ws[2] > w3, 'E1: tau_3 > t(21/20)  => E1 lies in the stated UNCOVERED set (not excluded)')
print('E1 widths > 21/20: %d; min margin over 21/20 among them %.4f'
      % (sum(1 for x in ws if x > w3), float(min(x for x in ws if x > w3) - w3)))

print('F1 BOUNDS PASS' if ok else 'F1 BOUNDS FAIL')
sys.exit(0 if ok else 1)
