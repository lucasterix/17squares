"""Tied grid LP for an arbitrary class list with dual (fractional packing) dump (analysis only).
spec JSON: {"classes": [{"name", "n", "box": [x0,x1,y0,y1] (floats, side T units), "deg": [a0,a1]}]}
class 0 is maximised.  Usage: python3 tied_dual.py spec.json [ndeg_per_degree=2]"""
import sys, json, math, time, pickle
import numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from capclass_lp import CapClassLP, seed
T = float(F(4675530093604551, 10**15))
spec = json.load(open(sys.argv[1])); rpd = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
cl = []
for c in spec['classes']:
    a0, a1 = c.get('deg', [0, 45])
    n = max(3, int((a1 - a0) * rpd) + 1)
    cl.append(dict(n=c['n'], thetas=np.radians(np.linspace(a0, a1, n)), box=tuple(c['box'])))
osys, orbs = scaled_system(T)
lp = CapClassLP(osys, T, cl, [])
seed(lp, T)
t0 = time.time()
M = lp.loop(price_on=False, verbose=False)
st = lp.h.modelStatusToString(lp.h.getModelStatus())
print('TIED', sys.argv[1], 'value %.6f need %d status %s G %s time %.0f' % (M, cl[0]['n'], st, np.round(lp.G, 4), time.time() - t0), flush=True)
out = [(ci, float(m), [float(v) for v in p]) for (ci, p), m in zip(zip(lp.PC, lp.P), lp.mu) if m > 1e-7]
tot = {}
for ci, m, p in out:
    tot[spec['classes'][ci]['name']] = tot.get(spec['classes'][ci]['name'], 0) + m
print('dual mass', {k: round(v, 4) for k, v in tot.items()})
out.sort(key=lambda t: (t[0], -t[1]))
for ci, m, p in out:
    if m > 0.02:
        print('  %-8s %.4f  x %.4f y %.4f deg %.2f' % (spec['classes'][ci]['name'], m, p[0], p[1], math.degrees(p[2])))
pickle.dump(dict(M=M, status=st, w=lp.w, G=lp.G, dual=out), open(sys.argv[1].replace('.json', '_dual.pkl'), 'wb'))
