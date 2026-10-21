"""core_check.py -- exact re-check of the two numerical facts behind the core lemma (inherited TKPG /
THIRTEEN Lemma 0.1-0.2) and the lower tilt cut used by the certificates.  Fractions only.
Expected output ends with 'CORE_CHECK PASS'.

(1) For 0 <= th <= 1/64 rad the closed unit square of tilt th contains the open axis-parallel square of
    side s about its centre: s/2 * (cos th + sin th) < 1/2.  (cos + sin is increasing on [0, pi/4].)
(2) Every axis-parallel line at distance |u| < s/2 from the centre meets the open square in an open chord
    of length >= 1: for th = 0 the chord is 1; for 0 < th <= 1/64 the chord is
    min(1/cos th, (w/2 - |u|)/(sin th cos th)) (Lemma K1) >= min(1, (w - s)/(2 sin th cos th)), and
    f(th) = cos th + sin th - s - sin 2th is decreasing on [0, 1/64] (f' = cos th - sin th - 2 cos 2th < 0
    there because cos th - sin th <= 1 < 2 cos 2th), so f(th) >= f(1/64) > 0 suffices.
(3) Tilts <= 9/10 deg have r(t) = (s w(t) - 1)/2 < 0, hence cannot occur in R-C (Lemma PIN).
"""
from fractions import Fraction as Fr
from c13r2_kernel import s, _sin_cos_bounds, tan_half_bounds, rot
x = Fr(1, 64)
slo, shi, clo, chi = _sin_cos_bounds(x)
# (1) cos + sin at 1/64 bounded above
assert s / 2 * (chi + shi) < Fr(1, 2)
# (2) f(1/64) = cos + sin - s - 2 sin cos, lower bound
f_lo = clo + slo - s - 2 * shi * chi
assert f_lo > 0, f_lo
print('f(1/64) >=', float(f_lo))
# derivative sign on [0,1/64]: cos th - sin th <= 1 and cos 2th >= cos(1/32) > 1/2
_, _, c2lo, _ = _sin_cos_bounds(Fr(1, 32))
assert c2lo > Fr(1, 2)
# (3) lower tilt cut
_, tau_hi = tan_half_bounds(Fr(9, 10))
c, sn = rot(tau_hi)                 # rotation by 2 atan(tau_hi) >= 0.9 deg
assert s * (c + sn) < 1
print('s w(0.9 deg) <=', float(s * (c + sn)))
print('CORE_CHECK PASS')
