"""Split a two-class profile certificate into two inputs for Kleddamag's independent JS
verifier (single chain from 0 past tan(pi/8)).  LOW: own low chain + dummy [tlo, 41422/10^5];
HIGH: dummy [0, tlo] + own high chain.  Replay only the own intervals in audit mode and
compare the reported minima with gamma_low / gamma_high.  minimum_units is set to
gamma_low so that the tool's counting pre-check (17*required > budget) is meaningful."""
import sys, json
from fractions import Fraction as F
import exact_class_verify as ev
from interval_lp import make_intervals
src, verify_json, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
c = json.load(open(src)); v = json.load(open(verify_json))
A = F(c['A']); tlo = F(c['tlo'])
def dummy(a, b):
    out = []
    for iv in make_intervals(a, b, F(1, 300)):
        t, B, H = ev.native_interval(iv['a'], iv['b'], A)
        out.append([str(iv['a']), str(iv['b']), str(t), str(B)])
    return out
base = dict(A=c['A'], L=c['L'], coordinate_denominator=c['coordinate_denominator'], normalized_target=c['target'],
            point_orbits=c['point_orbits'], threshold_orbits=c['threshold_orbits'], budget_units=c['budget_units'],
            minimum_units=v['gamma_low'])
lo = dict(base, entries=c['low_entries'] + dummy(tlo, F(41422, 100000)))
d0 = dummy(0, tlo)
hi = dict(base, entries=d0 + c['high_entries'])
json.dump(lo, open(prefix + '_low.json', 'w')); json.dump(hi, open(prefix + '_high.json', 'w'))
print(len(c['low_entries']), len(d0), len(c['high_entries']))
