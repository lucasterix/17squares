# DISCOVERY ONLY (not evidence): fixed-frame dual LP bound with the 24
# near-contact pairs of disc1, at frames where square 7 is rotated by
# 2*atan(t7); designated axis = best axis at the witness centres.
import json, sys
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lp_simplex_discovery import simplex_max
def J(v): return (-v[1], v[0])
def dot(a, b): return a[0]*b[0]+a[1]*b[1]
def rot(u, q):
    for _ in range(q): u = J(u)
    return u
def h(n, u): return (abs(dot(n, u))+abs(dot(n, J(u))))/2
def R(t, u):
    c, s = (1-t*t)/(1+t*t), 2*t/(1+t*t)
    return (c*u[0]-s*u[1], s*u[0]+c*u[1])
W = json.loads((HERE.parent/'inputs'/'WITNESS_SIMPLE.json').read_bytes())
C = [(F(s['x']), F(s['y'])) for s in W['squares']]
U = [(F(s['cos']), F(s['sin'])) for s in W['squares']]
t7 = F(sys.argv[1]) if len(sys.argv) > 1 else F(1, 250)
U[7] = R(t7, U[7])
PAIRS = [(0,5),(0,8),(0,10),(0,14),(1,7),(2,6),(2,9),(3,6),(3,8),(3,13),(3,15),(4,8),(4,13),(4,16),(5,16),(6,9),(7,8),(7,10),(7,15),(9,13),(11,12),(11,16),(12,13),(12,16)]
n = 17
pairs = []
for i, j in PAIRS:
    cands = [rot(U[m], q) for m in (i, j) for q in range(4)]
    g = lambda v: dot(v, (C[j][0]-C[i][0], C[j][1]-C[i][1]))-h(v, U[i])-h(v, U[j])
    best = max(cands, key=g)
    others = sorted(set(g(v) for v in cands if v != best), reverse=True)
    pairs.append((i, j, best, float(others[0]) if others else None))
A = [[F(0)]*(4*n+len(pairs)) for _ in range(2*n+1)]
b = [F(0)]*(4*n+len(pairs))
for i in range(n):
    hi = h((F(1), F(0)), U[i])
    A[2*i][4*i] += 1; A[2*i][4*i+1] -= 1; A[2*i+1][4*i+2] += 1; A[2*i+1][4*i+3] -= 1
    A[2*n][4*i+1] += 1; A[2*n][4*i+3] += 1
    for k in range(4): b[4*i+k] = hi
for k, (i, j, v, _) in enumerate(pairs):
    col = 4*n+k
    A[2*j][col] += v[0]; A[2*j+1][col] += v[1]; A[2*i][col] -= v[0]; A[2*i+1][col] -= v[1]
    b[col] = h(v, U[i])+h(v, U[j])
w, val = simplex_max(A, [F(0)]*(2*n)+[F(1)], b)
print('t7 =', t7, 'Lambda(theta) =', float(val))
print('stressed:', [(i, j, round(float(w[4*n+k]), 4)) for k, (i, j, v, o) in enumerate(pairs) if w[4*n+k]])
print('second-best gaps at witness (min over stressed):', min(o for k, (i, j, v, o) in enumerate(pairs) if w[4*n+k] and o is not None))
