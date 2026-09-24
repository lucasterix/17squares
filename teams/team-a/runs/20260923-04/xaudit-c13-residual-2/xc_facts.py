"""xc_facts.py -- exact checks of the numerical facts behind Lemmas FREE, SIDE, PIN, PIN', the container
corollary and the lower tilt cut, re-derived by the auditor (own code, Fractions only; never python -O).

Monotonicity facts used (all on [0, 45 deg]):
  w(t) = cos t + sin t increasing; cos t - sin t decreasing; r(t) = (s w - 1)/2 increasing;
  d cos t + s sin t increasing (derivative s cos t - d sin t > 0 since tan t < 1 < s/d);
  g(w) = w (2 - s w) - s concave in w, so g > 0 on [1, w1] iff g(1) > 0 and g(w1) > 0.
Each "at most T degrees" fact is therefore checked at a rational rotation 2 atan(tau) with
tau >= tan(T/2) (tau_upper), using the exact rational cos/sin of that rotation.
Expected output ends with XC_FACTS PASS."""
from fractions import Fraction as Fr
from xc_trig import V, s, d, h, tau_upper, tau_lower, rot, sincos_bounds

SQRT2_HI = Fr(141422, 100000); SQRT2_LO = Fr(141421, 100000)
assert SQRT2_HI ** 2 > 2 > SQRT2_LO ** 2

def at(T):
    c, sn = rot(tau_upper(T)); w = c + sn; r = (s * w - 1) / 2
    return c, sn, w, r

out = []
# (0) constants
assert d == Fr(3693, 5000) and h == Fr(4913, 20000) and 0 < d < s < 1
# (1) lower cut: every tilt t with r(t) >= 0 exceeds 0.9 deg (s w(0.9 deg) < 1)
c, sn, w, r = at(Fr(9, 10)); assert s * w < 1; out.append(('s*w(0.9)', float(s * w)))
# (2) FREE / SIDE hypothesis cos t - sin t > sqrt2 - 1/s up to 28.6 deg
c, sn, w, r = at(Fr(286, 10)); assert c - sn > SQRT2_HI - 1 / s
out.append(('cos-sin at 28.6 minus (sqrt2-1/s)', float(c - sn - (SQRT2_HI - 1 / s))))
#     and W + D = s cos t < 1 (trivial), D <= W (t >= 0).
# (3) PIN at 12 deg
c, sn, w12, r12 = at(12); R12 = r12 * w12
assert r12 > 0
assert 8 * r12 ** 2 < h ** 2                       # diam of the free square < h
g = lambda w: w * (2 - s * w) - s
assert g(Fr(1)) > 0 and g(w12) > 0                 # container: sites {0,1,2}
assert s - 2 * SQRT2_HI * r12 > SQRT2_HI * h       # only one translate meets cl(I^2)
assert 2 * (h + 2 * R12) ** 2 < 1                  # same site => centres closer than 1
assert h + R12 < s / 2                              # canonical cell: p in [-s/2, s/2]^2
assert R12 < Fr(993, 10000)
out.append(('r(12)', float(r12)), ); out.append(('R(12)', float(R12))); out.append(('g(w12)', float(g(w12))))
out.append(('h^2 - 8r12^2', float(h ** 2 - 8 * r12 ** 2)))
# (4) PIN' at 17 deg
c17, s17, w17, r17 = at(17); R17 = r17 * w17
assert d * c17 + s * s17 < 1                       # adjacent corners: h cos t > 2 r(t)
assert h > 2 * r17                                  # diagonal corners: max normal coordinate >= h > 2r
assert s - 2 * SQRT2_HI * r17 > SQRT2_HI * h
assert 2 * (h + 2 * R17) ** 2 < 1
assert h + R17 < s / 2
out.append(('d cos17 + s sin17', float(d * c17 + s * s17))); out.append(('R(17)', float(R17)))
# where PIN' breaks: d cos t + s sin t >= 1 at 17.5 deg (lower rotation), so the bound 17.45 is the limit
c, sn = rot(tau_lower(Fr(35, 2))); assert d * c + s * sn > 1
out.append(('d cos + s sin at 17.5 (lower)', float(d * c + s * sn)))
# container at 17 deg: g(w17) < 0, so sites -1 and 3 are possible in principle (checked per option)
assert g(w17) < 0
# (5) core lemma numerics at 1/64 rad (inherited-audited; re-checked)
slo, shi, clo, chi = sincos_bounds(Fr(1, 64))
assert s / 2 * (chi + shi) < Fr(1, 2)
# chord >= 1 for |u| < s/2: (w - s)/(2 sin cos) >= 1 at 1/64 with f decreasing (see core_check comment)
assert (clo + slo - s) > 2 * shi * chi
out.append(('core margin', float(clo + slo - s - 2 * shi * chi)))
for k, v in out:
    print(k, v)
print('XC_FACTS PASS')
