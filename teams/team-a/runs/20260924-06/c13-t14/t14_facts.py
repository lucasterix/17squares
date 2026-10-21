"""t14_facts.py -- exact checks of the numerical facts used above 12 deg (T14RC.txt Section 2).  Fractions only;
uses the hash-pinned kernel cert/c13r2_kernel.py (tan_half_bounds rounds outward; rot is an exact rational
rotation).  Expected output ends with 'T14_FACTS PASS'.
(1) LB-REACH: sqrt2 (h + R + r) < s at 17 deg (R = r w, upper bounds), so a phase of I^2 can lie in Free_j
    only through the translate kappa_j + e_j + F_t.
(2) canonical indices: the canonical square has centre x in [d + s/2 - R, s + s/2 + R] and half-width
    <= w/2; every point a + M s (a in I) of it has M in {0,1}: d + s/2 - R - w/2 > 0 - (d... ) checked as
    d + s/2 - R - w/2 > s - s (i.e. > 0 = right end of M = -1 range) and s + s/2 + R + w/2 < d + 2s (left end
    of the M = 2 range).
(3) PIN' ingredients at 17 deg are in cert/pin_check.py (re-run there); here only the monotonicity facts:
    r(t), w(t) increase on [0,45 deg] (w' = cos t - sin t > 0), so R(t) = r(t) w(t) increases.
"""
import os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cert'))
from c13r2_kernel import V, s, d, h, tan_half_bounds, rot      # noqa: E402
_, tau17 = tan_half_bounds(17)
c17, s17 = rot(tau17)
w17 = c17 + s17; r17 = (s * w17 - 1) / 2; R17 = r17 * w17
SQ2 = Fr(14143, 10000)                        # > sqrt 2
assert SQ2 * SQ2 > 2
lhs = SQ2 * (h + R17 + r17)
assert lhs < s, lhs
print('(1) sqrt2 (h + R + r) at 17 deg <=', float(lhs), '< s =', float(s))
lo_x = d + s / 2 - R17 - w17 / 2; hi_x = s + s / 2 + R17 + w17 / 2
assert lo_x > 0 and hi_x < d + 2 * s
print('(2) canonical x-range within [%.4f, %.4f], inside (0, d + 2s) = (0, %.4f): M in {0,1}'
      % (float(lo_x), float(hi_x), float(d + 2 * s)))
assert c17 > s17 > 0
print('(3) cos 17 > sin 17 > 0 (w increasing on [0,17 deg])')
print('T14_FACTS PASS')
