"""DISCOVERY -> exact data for signed-rotation witnesses (dir4_anneal output).
usage: python make_witness_dir.py SRC OUT NAME [DEN]"""
import sys, os, json, math
from fractions import Fraction as F
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from cm9x_core import W, Sq
src, out, name = sys.argv[1:4]
DEN = int(sys.argv[4]) if len(sys.argv) > 4 else 10**6
d = json.load(open(src))
tW = math.asin(W/math.sqrt(2)) - math.pi/4
sq = []
for x, y, th in zip(d['X'], d['Y'], d['TH']):
    t = math.tan(th/2)
    if abs(th) <= float(tW) + 1e-12:
        tau = F(math.floor(abs(t)*DEN), DEN)
        while Sq(tau, 0, 0).w > W: tau -= F(1, DEN)
        tau = tau if t >= 0 else -tau
        if tau == 0: tau = F(1, DEN)
    else:
        tau = F(round(t*DEN), DEN)
        assert Sq(tau, 0, 0).w > W
    sq.append({'tau': str(tau), 'cx': str(F(round(x*DEN), DEN)), 'cy': str(F(round(y*DEN), DEN))})
L = d['L']
Lr = F(11689, 2500) if abs(L - 4.6756) < 1e-12 else F(round(L*10**4), 10**4)
json.dump({'name': name, 'relaxation': 'R4D', 'L': str(Lr), 'chain_x': d['chain'], 'squares': sq,
           'provenance': 'rationalised from float discovery file ' + os.path.basename(src)},
          open(out, 'w', newline='\n'), indent=1)
print('wrote', out)
