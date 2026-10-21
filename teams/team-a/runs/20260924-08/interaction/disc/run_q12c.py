"""run_q12c.py -- FLOAT discovery: fix the two T squares (tilts at the witness value, centres from the
T-only-feasible point), optimise only the 14 actual A squares (centres in Fix boxes, tilts in [-1/64,1/64]).
Then release everything.  Energy 0 would suggest an actual 16-square same-cell configuration."""
import json, math, random, sys
from geo import *
from opt16 import Problem
EX = 172481/64000; EY = 147339/40000
rows = [(s, 2*s, 0, -1), (s+d, EX, 0, +1), (2*s, 3*s, 1, -1), (2*s+d, EY, 1, +1)]
holes = [(0,1),(1,2)]
seed = int(sys.argv[1]); random.seed(seed)
T0 = tuple(float(x) for x in sys.argv[2].split(','))
T1 = tuple(float(x) for x in sys.argv[3].split(','))
m = 497689/1280000; t = 2*math.atan(m)
tc = [{'rows': rows, 'sign': -1, 'thlo': t, 'thhi': t}, {'rows': rows, 'sign': -1, 'thlo': t, 'thhi': t}]
prob = Problem(holes, tc, disk=False, atilt=True)
nA = len(prob.cells)
def descend(v, free, iters, lr=0.01):
    v = prob.project(list(v)); E, g = prob.energy(v)
    for it in range(iters):
        # FD for A tilts
        for i in [3*j+2 for j in range(nA)]:
            v2 = list(v); v2[i] += 1e-7; g[i] = (prob.energy(v2)[0] - E)/1e-7
        for i in range(len(v)):
            if i not in free: g[i] = 0.0
        gn = math.sqrt(sum(x*x for x in g)) + 1e-30
        step = lr
        while True:
            v2 = prob.project([v[i] - step*g[i]/gn*min(1.0, gn) for i in range(len(v))])
            E2, g2 = prob.energy(v2)
            if E2 < E or step < 1e-13: break
            step *= 0.5
        if E2 >= E: break
        v, E, g = v2, E2, g2
        lr = min(step*1.6, 0.05)
        if E < 1e-20: break
    return v, E
best = None
for trial in range(6):
    v = []
    for (k, l) in prob.cells:
        v += [k*s + s/2 + d*random.random(), l*s + s/2 + d*random.random(), random.uniform(-EPS, EPS)]
    v += [T0[0], T0[1], -t, T1[0], T1[1], -t]
    freeA = set(range(3*nA))
    v, E = descend(v, freeA, 3000)
    if best is None or E < best[1]: best = (v, E)
v, E = best
print('A-only (T fixed): E=%.3e' % E)
Ed, rep = prob.energy(v, detail=True)
names = ['A%d%d' % c for c in prob.cells] + ['T0', 'T1']
print('  worst', [(r[0], names[r[1]] if r[0] in ('pair','wall') else r[1], names[r[2]] if r[0]=='pair' else '', round(r[-1],5)) for r in sorted(rep, key=lambda r: -r[-1])[:6]])
freeall = set(range(3*nA)) | {3*nA, 3*nA+1, 3*nA+3, 3*nA+4}
v, E = descend(v, freeall, 6000)
Ed, rep = prob.energy(v, detail=True)
A, T, _ = prob.unpack(v)
print('all free (tilts fixed): E=%.3e T=%s' % (E, [(round(x,4), round(y,4)) for x, y, _ in T]))
print('  worst', [(r[0], names[r[1]] if r[0] in ('pair','wall') else r[1], names[r[2]] if r[0]=='pair' else '', round(r[-1],5)) for r in sorted(rep, key=lambda r: -r[-1])[:6]])
json.dump({'v': v, 'E': E}, open('q12c_%d.json' % seed, 'w'))
