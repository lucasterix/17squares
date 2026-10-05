"""FLOAT: coverage of sb1's 304 family configurations by the UNION of certified layers (sb1 gauge.py, read-only).
usage: famcov2.py spec1.json [spec2.json ...]"""
import sys, json, math
from fractions import Fraction as Fr
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/code')
import numpy as np
import gauge as G
T = 4.675530093604551
fam = json.load(open('/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/data/family.json'))
f = lambda s: float(Fr(s))
specs = []
for fn in sys.argv[1:]:
    sp = json.load(open(fn))
    g = G.pocket_spec(s14=tuple(map(f, sp['s14_range'])), s4=tuple(map(f, sp['s4_range'])), s16=tuple(map(f, sp['s16_range'])),
                      beta=tuple(map(f, sp['beta_range'])))
    specs.append((fn.split('/')[-1], g, f(sp['rp']) * (1 - 1e-9), f(sp['ra']) * (1 - 1e-9)))
edges = [0.0025, 0.005, 0.01, 0.03, 1e9]; names = ['<0.0025', '<0.005', '<0.01', '<0.03', '>=0.03']
tab = {n: [0, 0] for n in names}; per = {s[0]: 0 for s in specs}; worst_in = {}
for m in fam:
    d = m['L'] - T; key = names[next(i for i, e in enumerate(edges) if d < e)]
    hit = False
    for (nm, g, rp, ra) in specs:
        lam = G.gauge(np.array(m['P']), m['L'], g, rp, ra)[0]
        if lam <= 1:
            hit = True; per[nm] += 1
    tab[key][1] += 1; tab[key][0] += int(hit)
print(json.dumps({'union_inside/total by L-T': tab, 'per_layer_inside': per}))
