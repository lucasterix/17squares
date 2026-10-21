"""HEURISTIC cross-check: float minimum of I_W over random squares + local descent (information only)."""
import sys, random, math, json
sys.path.insert(0, '.')
from flt_lib import Grid, IW
from fractions import Fraction as Fr
sys.path.insert(0, '..')
from rdz_cert import load_weight
wfn, T, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
X, _ = load_weight(wfn); Xf = [[float(v) for v in r] for r in X]
g = Grid(m=len(X)); rnd = random.Random(7)
best = (9, None)
for _ in range(n):
    t = rnd.uniform(-T, T); cx = rnd.uniform(0, 2); cy = rnd.uniform(0, 2)
    v = IW(g, Xf, t, cx, cy)
    st = 0.02; tt = 0.5
    while st > 1e-5:
        imp = False
        for dx, dy, dt in ((st,0,0),(-st,0,0),(0,st,0),(0,-st,0),(0,0,tt),(0,0,-tt)):
            nt = max(-T, min(T, t + dt)); nv = IW(g, Xf, nt, cx + dx, cy + dy)
            if nv < v: v, cx, cy, t, imp = nv, cx + dx, cy + dy, nt, True
        if not imp: st /= 2; tt /= 2
    if v < best[0]: best = (v, (t, cx, cy))
print(wfn, 'T', T, 'float min over', n, 'descents:', best)
