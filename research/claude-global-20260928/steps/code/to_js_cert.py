"""Convert a max-tilt certificate into the input format of Kleddamag's independent
JavaScript verifier (verify_global_variable.js).  The JS tool requires a chain up to 45
degrees, so dummy intervals [tmax, 41422/100000] are appended; only the first n_ours
intervals are replayed (from=0, count=n_ours) in audit mode."""
import sys, json
from fractions import Fraction as F
import exact_class_verify as ev
from interval_lp import make_intervals
src, verify_json, out = sys.argv[1], sys.argv[2], sys.argv[3]
c = json.load(open(src)); v = json.load(open(verify_json))
T = F(c['target']); A = F(c['A']); tmax = F(c['tmax'])
ext = []
for iv in make_intervals(tmax, F(41422, 100000), F(1, 300)):
    t, B, H = ev.native_interval(iv['a'], iv['b'], A)
    ext.append([str(iv['a']), str(iv['b']), str(t), str(B)])
js = dict(A=c['A'], L=c['L'], coordinate_denominator=c['coordinate_denominator'], normalized_target=c['target'],
          point_orbits=c['point_orbits'], threshold_orbits=c['threshold_orbits'], budget_units=c['budget_units'],
          minimum_units=v['minimum_units'], entries=c['entries'] + ext)
json.dump(js, open(out, 'w'))
print('ours', len(c['entries']), 'extension', len(ext))
