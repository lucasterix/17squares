"""pin_check.py -- exact arithmetic checks used by Lemma PIN and its container corollary (C13_RESIDUAL2.txt
Section 4).  Fractions only.  Expected output ends with 'PIN_CHECK PASS'."""
from fractions import Fraction as Fr
from c13r2_kernel import V, s, d, h, tan_half_bounds, rot
_, tau12 = tan_half_bounds(12)                  # tau12 >= tan(6 deg)
c12, s12 = rot(tau12)                            # cos, sin of a rotation >= 12 deg
w12 = c12 + s12                                  # >= w(12 deg) (w increasing on [0,45])
r12 = (s * w12 - 1) / 2                          # >= r(12 deg)
assert r12 > 0
# diameter of the free square < h:  8 r^2 < h^2
assert 8 * r12 * r12 < h * h, 'diameter'
print('r(12) <=', float(r12), '; 8 r^2 =', float(8 * r12 * r12), '< h^2 =', float(h * h))
# container exclusion: f(w) = w (2 - s w) > s on [1, w12]; f is concave, so its minimum on the interval is
# at an endpoint.
f = lambda w: w * (2 - s * w)
assert f(Fr(1)) > s and f(w12) > s, 'container'
print('f(1) =', float(f(Fr(1))), ' f(w12) =', float(f(w12)), ' > s =', float(s))
# bound on |e|_inf and the distinct-gap-cross claim: sqrt2 R < 0.15, centre distance < 1
R12 = r12 * w12
assert R12 < Fr(993, 10000)
# centres on one gap cross differ by at most (h + 2R) in each coordinate: 2 (h + 2R)^2 < 1
assert 2 * (h + 2 * R12) ** 2 < 1
# FREE hypothesis cos t - sin t > sqrt2 - 1/s on [0, 12 deg]: cos - sin decreasing; check at 12 deg with
# sqrt2 < 99/70 + 1/10000 and cos12 - sin12 >= (c at tau12) - (s at tau12)
assert (c12 - s12) > Fr(141422, 100000) - 1 / s
print('R(12) <=', float(R12))
print('PIN_CHECK PASS')
