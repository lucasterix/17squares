"""FLOAT: explore the near-packing family of a shadow at its own side L by a single-square random walk (moves
accepted iff the square stays in [0,L]^2 and disjoint from the others); report per-square hulls (actual coords)
and write them (scaled to side T) to OUT.json.  Evidence only (FLOAT); used to CHOOSE the guided cuts."""
import sys, json, math, random
import numpy as np
from fractions import Fraction as F
src, out, nstep = sys.argv[1], sys.argv[2], int(sys.argv[3])
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
d = json.load(open(src)); L = float(F(d['L']))
P = [[float(F(q['x'])), float(F(q['y'])), math.atan2(float(F(q['sin'])), float(F(q['cos'])))] for q in d['squares']]
def corners(x, y, t):
    c, s = math.cos(t) / 2, math.sin(t) / 2
    return np.array([(x + c - s, y + s + c), (x - c - s, y - s + c), (x - c + s, y - s - c), (x + c + s, y + s - c)])
C = [corners(*p) for p in P]
def sep(A, B):
    for Q in (A, B):
        for i in range(4):
            e = Q[(i + 1) % 4] - Q[i]; n = (-e[1], e[0])
            a = A[:, 0] * n[0] + A[:, 1] * n[1]; b = B[:, 0] * n[0] + B[:, 1] * n[1]
            if a.max() <= b.min() or b.max() <= a.min():
                return True
    return False
rng = random.Random(seed)
lo = [list(p) for p in P]; hi = [list(p) for p in P]; acc = [0] * 17
for it in range(nstep):
    s = rng.randrange(17); x, y, t = P[s]
    sc = rng.choice((0.0005, 0.002, 0.008))
    nx, ny, nt = x + rng.gauss(0, sc), y + rng.gauss(0, sc), t + rng.gauss(0, sc)
    A = corners(nx, ny, nt)
    if A[:, 0].min() < 0 or A[:, 1].min() < 0 or A[:, 0].max() > L or A[:, 1].max() > L:
        continue
    near = [j for j in range(17) if j != s and abs(P[j][0] - nx) < 1.5 and abs(P[j][1] - ny) < 1.5]
    if all(sep(A, C[j]) for j in near):
        P[s] = [nx, ny, nt]; C[s] = A; acc[s] += 1
        for k in range(3):
            lo[s][k] = min(lo[s][k], P[s][k]); hi[s][k] = max(hi[s][k], P[s][k])
res = {}
sT = 4675530093604551 / 10**15 / L
for s in range(17):
    w = (hi[s][0] - lo[s][0], hi[s][1] - lo[s][1], math.degrees(hi[s][2] - lo[s][2]))
    res[s] = dict(x=[lo[s][0] * sT, hi[s][0] * sT], y=[lo[s][1] * sT, hi[s][1] * sT],
                  t=[math.degrees(lo[s][2]), math.degrees(hi[s][2])], acc=acc[s])
    if max(w[0], w[1]) > 0.004 or w[2] > 0.4:
        print(s, 'x %.4f y %.4f th %.2f deg  acc %d' % (w[0], w[1], w[2], acc[s]))
json.dump(dict(src=src, L=d['L'], nstep=nstep, seed=seed, hull_scaled_to_T=res), open(out, 'w'), indent=1)
