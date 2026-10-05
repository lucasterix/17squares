"""FLOAT: deformation mode of the F2 pocket (8 squares) with angles free in (rp, ra): which squares move/rotate."""
import sys, math, numpy as np
import bgeom as g
from rigid_nlp import run, setup
P, L = g.load_f2()
S = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [3, 14, 11, 10, 16, 13, 9, 4]
rp = float(sys.argv[1]); ra = math.radians(float(sys.argv[2]))
pairs = setup(P, L, S)
par = [(a, b) for a, b, top in pairs if len(top) > 1]
print('pairs', [(a, b, top) for a, b, top in pairs])
best = None
for bits in range(min(2 ** len(par), 8)):
    choice = {pp: (bits >> k) & 1 for k, pp in enumerate(par)}
    b, _ = run(P, L, S, choice, rp, ra, seed=bits, nstart=2)
    if b is not None and (best is None or b[0] < best[0]):
        best = (b[0], b[1], bits)
print('minL-LB', best[0] - L, 'choice', best[2])
x = best[1]
for t, s in enumerate(S):
    dx, dy, dth = x[3*t] - P[s][0], x[3*t+1] - P[s][1], math.degrees(x[3*t+2] - P[s][2])
    print(s, 'd=(%.4f,%.4f) dth=%.3f deg' % (dx, dy, dth))
