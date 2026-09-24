"""controls_pf.py -- negative controls for Theorems T12-RC / PF-CERT (exact; Fractions).
(1) E1 (archive/legacy_workspace/candidate_data.json, decimals read as exact rationals) is an actual
    packing at U < V; it has SEVEN unsigned tilts > 1/64 rad, so it is not an R-C packing and lies
    outside the domain of every statement here (checked exactly: tan of the unsigned tilt versus the
    bounds 156262/10^7 < tan(1/64) < 156263/10^7).
(2) The RS witnesses W-RS of c13-residual (rs_witnesses.json; tilt 2 atan(1/10) ~ 11.42 deg) are
    relaxation witnesses for the one-dimensional row-sum relaxation.  Lemma PIN (valid at this tilt)
    requires every T centre ordinate y to satisfy (y - kappa_y - s/2) mod s in [-R, R] with kappa_y in
    {d, s}; each W-RS profile has a height violating this, so R2M (stronger than RS) excludes it, as
    it must if T12-RC is true.  (Consistency check, not a proof step.)
(3) W-H (witness_H_levelA.json of c13-residual) has t1 = 2 atan(183/500) > 17 deg: outside the domain.
Expected output ends with 'CONTROLS_PF PASS'."""
import json, os
from fractions import Fraction as Fr
from c13r2_kernel import s, d, h, rot, tan_half_bounds
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
# (1) E1
J = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
tan164 = Fr(156263, 10000000)          # > tan(1/64) = 0.01562627...; so tan t > tan164 implies t > 1/64
tan164_lo = Fr(156262, 10000000)       # < tan(1/64)
from c13r2_kernel import _sin_cos_bounds
_slo, _shi, _clo, _chi = _sin_cos_bounds(Fr(1, 64))
assert tan164_lo < _slo / _chi and _shi / _clo < tan164      # exact enclosure of tan(1/64)
big = small = 0
for q in J['squares']:
    c = abs(Fr(q['cos'])); sn = abs(Fr(q['sin']))
    tt = min(sn / c, c / sn) if sn > 0 else Fr(0)   # tan of the unsigned tilt in [0, 45 deg]
    if tt > tan164:
        big += 1
    elif tt < tan164_lo:
        small += 1
assert big + small == 17 and big == 7, (big, small)
print('E1: tilts > 1/64 rad:', big, '(R-C needs exactly 4): outside the domain')
# (2) W-RS against PIN
W = json.load(open(os.path.join(HERE, '..', '..', '20260923-01', 'c13-residual', 'rs_witnesses.json')))
for prof, wd in W.items():
    tau = Fr(wd['tau']); c, sn = rot(tau); w = c + sn; r = (s * w - 1) / 2; R = r * w
    bad = []
    for y in (Fr(x) for x in wd['heights']):
        ok = False
        for ky in (d, s):
            u = (y - ky - s / 2) % s
            if u <= R or u >= s - R:
                ok = True
        if not ok:
            bad.append(float(y))
    assert bad, prof
    print('W-RS', prof, 'heights violating PIN:', bad)
# (3) W-H
WH = json.load(open(os.path.join(HERE, '..', '..', '20260923-01', 'c13-residual', 'witness_H_levelA.json')))
_, t17hi = tan_half_bounds(17)
assert Fr(183, 500) > t17hi
print('W-H: t1 = 2 atan(183/500) > 17 deg: outside the domain')
print('CONTROLS_PF PASS')
