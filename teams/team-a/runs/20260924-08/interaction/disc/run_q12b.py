"""run_q12b.py -- FLOAT discovery: si 12 same-cell pair 0102-0102 on the OTHER diagonal (one T at the
double-hole junction G_1 x G_2, one at G_2 x G_3), realised by 14 actual unit A squares (tilt <= 1/64)?"""
import json, math, random, sys
from geo import *
from opt16 import Problem, minimise
EX = 172481/64000; EY = 147339/40000
rows = [(s, 2*s, 0, -1), (s+d, EX, 0, +1), (2*s, 3*s, 1, -1), (2*s+d, EY, 1, +1)]
holes = [(0,1),(1,2)]
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
signs = tuple(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 else (-1,-1)
random.seed(seed)
tc = [{'rows': rows, 'sign': signs[0]}, {'rows': rows, 'sign': signs[1]}]
prob = Problem(holes, tc, disk=False, atilt=True)
m = 497689/1280000; t = 2*math.atan(m)
T0 = (2.29515, 3.27132); T1 = (1.40983, 2.42196)
v = []
for (k, l) in prob.cells:
    v += [k*s + s/2 + d*random.random(), l*s + s/2 + d*random.random(), 0.0]
v += [T0[0] + random.gauss(0, .02), T0[1] + random.gauss(0, .02), signs[0]*t]
v += [T1[0] + random.gauss(0, .02), T1[1] + random.gauss(0, .02), signs[1]*t]
v, E = minimise(prob, v, iters=6000, lr=0.02)
Ed, rep = prob.energy(v, detail=True)
A, T, _ = prob.unpack(v)
names = ['A%d%d' % c for c in prob.cells] + ['T0', 'T1']
print('seed', seed, 'signs', signs, 'E=%.3e' % E, 'T', [(round(x,4), round(y,4), round(math.degrees(th),3)) for x, y, th in T])
worst = sorted(rep, key=lambda r: -r[-1])[:6]
print('  worst', [(r[0], names[r[1]] if r[0] in ('pair','wall') else r[1], names[r[2]] if r[0]=='pair' else '', round(r[-1],5)) for r in worst])
json.dump({'v': v, 'E': E, 'cells': prob.cells}, open('q12b_%d_%s.json' % (seed, ''.join('p' if x > 0 else 'm' for x in signs)), 'w'))
