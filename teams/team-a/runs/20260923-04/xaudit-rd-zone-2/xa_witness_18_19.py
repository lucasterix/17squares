"""xa_witness_18_19.py -- exact check that the producer's REJECTED WA bin [18,19] at theta = 81/250 is a true
negative: an explicit closed unit square with rational rotation (tilt in [18,19] deg, rigorous) and rational
centre has I_WA < 81/250 exactly (own Green kernel).  Point found by the float search disc_min.py (guidance)."""
import os
from fractions import Fraction as Fr
from xa_kernel import Band, load_weight, rot_u, u_below, atan_bracket, PI_LO, PI_HI, square_ccw
HERE = os.path.dirname(os.path.abspath(__file__))
X, sha = load_weight(os.path.join(HERE, '..', '..', '20260923-03', 'rd-zone-2', 'r04', 'weights', 'WA_9x8_105.json'))
B = Band(X)
u = u_below(19)
lo, hi = atan_bracket(u)
assert 2 * hi <= 19 * PI_LO / 180 and 2 * lo >= 18 * PI_HI / 180      # tilt 2 atan(u) in [18, 19] deg
c, s = rot_u(u)
zx, zy = Fr(133795539, 10 ** 8), Fr(132157632, 10 ** 8)
v = B.integral(square_ccw(zx, zy, c, s, Fr(1, 2)))
print(f'u = {u}, tilt in [18,19] deg (rigorous); centre ({zx}, {zy}); I_WA = {float(v):.9f}; < 81/250: {v < Fr(81, 250)}; >= 39/125: {v >= Fr(39, 125)}')
assert v < Fr(81, 250)
print('WITNESS [18,19]: the rejection of theta = 81/250 is a TRUE negative (exact counterexample point)')
