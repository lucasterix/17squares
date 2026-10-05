"""Export a two-class 'at least two squares tilted > 2*atan(tlo)' certificate from a
run_profile_prog stage pickle (weights floored at the given integer scale)."""
import sys, json, pickle, os
from fractions import Fraction as F
import exact_class_verify as ev
from interval_lp import make_intervals
T = F(4675530093604551, 10**15); LNAT = F(4613, 1000); A = LNAT / T
pk, scale, out = sys.argv[1], int(float(sys.argv[2])), sys.argv[3]
d = pickle.load(open(pk, 'rb'))
base = json.load(open(os.path.join(ev.KSRC, '..', 'certificate.json')))
cc = ev.integer_weights_from_orbits(base, d['w'], scale)
points, pw, triggers, tw, D = ev.expand_noassert(cc)
M = ev.budget_of(points, pw, triggers, tw)
def entries(lo, hi):
    out = []
    for iv in make_intervals(lo, hi, d['width']):
        t, B, H = ev.native_interval(iv['a'], iv['b'], A)
        out.append([str(iv['a']), str(iv['b']), str(t), str(B)])
    return out
cert = dict(description='Re-weighted Kleddamag 4.66001 charge system; claim: every packing of 17 unit squares in side <= target has at least two squares with tilt > 2*atan(tlo).',
            target=str(T), A=str(A), tlo=str(d['tlo']), thi=str(d['thi']), r_denominator=10**10, weight_scale=scale,
            base_certificate_sha256='280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5',
            coordinate_denominator=cc['coordinate_denominator'], L=cc['L'],
            point_orbits=cc['point_orbits'], threshold_orbits=cc['threshold_orbits'],
            budget_units=M, low_entries=entries(0, d['tlo']), high_entries=entries(d['tlo'], d['thi']))
json.dump(cert, open(out, 'w'))
print('exported', out, 'low', len(cert['low_entries']), 'high', len(cert['high_entries']), 'budget', M)
