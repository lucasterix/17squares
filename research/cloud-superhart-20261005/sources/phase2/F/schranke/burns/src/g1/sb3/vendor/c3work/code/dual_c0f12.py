"""Dual (fractional packing) of the tied grid LP for the f=12 no-corner profile (analysis only)."""
import json, math, time, pickle
import numpy as np
from fractions import Fraction as F
from kopt import scaled_system
from capclass_lp import CapClassLP, seed
T = F(4675530093604551, 10**15); L = float(T)
spec = json.load(open('iv_f12_c0.json'))
osys, orbs = scaled_system(L)
gcl = []
for c in spec['classes']:
    a0 = 2 * math.degrees(math.atan(float(F(c['t0'])))); a1 = min(45.0, 2 * math.degrees(math.atan(float(F(c['t1'])))))
    n = max(3, int((a1 - a0) * 2) + 1)
    gcl.append(dict(n=c['n'], thetas=np.radians(np.linspace(a0, a1, n)), box=tuple(float(F(v)) for v in c['box'])))
glp = CapClassLP(osys, L, gcl, [])
seed(glp, L)
t0 = time.time()
M = glp.loop(price_on=False, verbose=False)
print('M', M, 'time', time.time() - t0, 'status', glp.h.modelStatusToString(glp.h.getModelStatus()))
mu = glp.mu
tot = {}
out = []
for (ci, p), m in zip(zip(glp.PC, glp.P), mu):
    if m > 1e-7:
        tot[ci] = tot.get(ci, 0) + m
        out.append((ci, float(m), [float(v) for v in p]))
print('dual mass per class', tot)
out.sort(key=lambda t: -t[1])
for o in out[:80]:
    print(o[0], round(o[1], 4), [round(v, 4) for v in o[2][:2]], round(math.degrees(o[2][2]), 2))
pickle.dump(dict(M=M, w=glp.w, G=glp.G, dual=out), open('dual_c0f12.pkl', 'wb'))
print('cost.w', float(osys.cost @ glp.w), 'G', glp.G, 'nw>0', int((glp.w > 1e-9).sum()))
