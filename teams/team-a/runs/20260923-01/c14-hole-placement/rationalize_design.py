"""Turn a float design (flt_design_all.py output) into an exact candidate: centres rounded to 10^-6,
orientations replaced by the rational unit vector with tan(theta/2) = u (u a continued-fraction
approximant); the result is then verified by witness_check.py (exact).  Floats only propose.
usage: python3 rationalize_design.py DESIGN.txt OUT.json"""
import json, sys, math, io, contextlib
from fractions import Fraction as F
import witness_check as WC
d = json.loads(open(sys.argv[1]).read().strip().splitlines()[-1])
sq = []
for i in range(3):
    x, y, th = d['x'][3 * i:3 * i + 3]
    th = th % (math.pi / 2)                 # same square
    u = F(math.tan(th / 2)).limit_denominator(int(sys.argv[3]) if len(sys.argv) > 3 else 60)
    c = (1 - u * u) / (1 + u * u); s = 2 * u / (1 + u * u)
    sq.append(dict(x=str(F(round(x * 10 ** 6), 10 ** 6)), y=str(F(round(y * 10 ** 6), 10 ** 6)), cos=str(c), sin=str(s)))
W = dict(holes=d['holes'], squares=sq, note='rationalised float design (flt_design_all.py); verified exactly by witness_check.py')
json.dump(W, open(sys.argv[2], 'w'), indent=1)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    r = WC.main(sys.argv[2])
print(sys.argv[2], 'tilts', r['P0']['tilts_deg'], 'P0', r['P0']['container'] and r['P0']['disjoint'] and r['P0']['tilts_ok'],
      'R3', r['R3']['ok'], r['R3']['violations'][:1], 'LAB', r['LAB']['ok'], r['LAB']['first_violation'], 'R1', r['R1']['ok'], 'LP', r['LP']['ok'],
      'LEVEL_A+L', r['LEVEL_P0_R3_LAB'])
