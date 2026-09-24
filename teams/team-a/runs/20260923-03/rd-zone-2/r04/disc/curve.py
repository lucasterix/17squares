"""HEURISTIC (run 04): float min_z I_W(Q_t(z)) for a weight file, per tilt.  Discovery only."""
import sys, json, math
sys.path.insert(0, '../../disc')
from flt_lib import Grid, IW
from fractions import Fraction as Fr
def load(fn):
    J = json.load(open(fn)); m = J['m']
    val = {tuple(k): float(Fr(v)) for k, v in zip(J['keys'], J['orbit_values'])}
    X = [[0.0]*m for _ in range(m)]
    for a in range(m):
        for b in range(m):
            imgs = [(p, q) for (x, y) in ((a, b), (b, a)) for (p, q) in ((x, y), (m-1-x, y), (x, m-1-y), (m-1-x, m-1-y))]
            X[a][b] = val[min(imgs)]
    tot = sum(sum(r) for r in X); X = [[v*m*m/tot for v in r] for r in X]
    return X, m, J.get('s', 3937/4000)
def minI(g, X, t, n=24):
    o = g.d + g.h/2; best = []
    for i in range(n+1):
        for j in range(n+1):
            cx = o + g.s/2*i/n; cy = o + g.s/2*j/n
            best.append((IW(g, X, t, cx, cy), cx, cy))
    best.sort(); res = 9.0
    for v0, cx, cy in best[:5]:
        step = g.s/n/2
        while step > 2e-5:
            imp = False
            for dx, dy in ((step,0),(-step,0),(0,step),(0,-step),(step,step),(-step,-step),(step,-step),(-step,step)):
                v = IW(g, X, t, cx+dx, cy+dy)
                if v < v0 - 1e-13: v0, cx, cy, imp = v, cx+dx, cy+dy, True
            if not imp: step /= 2
        res = min(res, v0)
    return res
if __name__ == '__main__':
    X, m, s = load(sys.argv[1]); g = Grid(s=float(s), m=m)
    for t in [float(x) for x in sys.argv[2].split(',')]:
        print(f"{sys.argv[1]} t={t}: min I_W = {minI(g, X, t):.5f}", flush=True)
