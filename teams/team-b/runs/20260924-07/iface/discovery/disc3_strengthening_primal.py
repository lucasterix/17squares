# DISCOVERY ONLY (not evidence): search for an actual ten-square configuration
# with rotated frames, centres within 1/100 (sup) of the witness, all 45 pairs
# separated by the reference-best axis, contained, minimising L (exact simplex).
import json, sys, time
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
Cw = [(F(s['x']), F(s['y'])) for s in W['squares']]
Uw = [(F(s['cos']), F(s['sin'])) for s in W['squares']]
I = [1, 3, 4, 7, 8, 11, 12, 13, 15, 16]
T = {int(k): F(v) for k, v in json.loads(sys.argv[1]).items()} if len(sys.argv) > 1 else {7: F(1, 500), 4: F(1, 500)}
U = {i: (R(T[i], Uw[i]) if i in T else Uw[i]) for i in I}
rho = F(1, 100)
# designated axis per pair: best at witness reference poses with rotated frames
rows = []  # (coeff dict over vars, rhs) meaning sum coeff*var >= rhs ; vars ('x',i),('y',i),'L'
for a, b in combinations(I, 2):
    cands = [rot(U[m], q) for m in (a, b) for q in range(4)]
    def g(n): return dot(n, (Cw[b][0]-Cw[a][0], Cw[b][1]-Cw[a][1]))-h(n, U[a])-h(n, U[b])
    n = max(cands, key=g)
    rows.append(({('x', b): n[0], ('y', b): n[1], ('x', a): -n[0], ('y', a): -n[1]}, h(n, U[a])+h(n, U[b])))
for i in I:
    hi = h((F(1), F(0)), U[i])
    rows += [({('x', i): F(1)}, hi), ({('x', i): F(-1), 'L': F(1)}, hi), ({('y', i): F(1)}, hi), ({('y', i): F(-1), 'L': F(1)}, hi)]
    rows += [({('x', i): F(1)}, Cw[i][0]-rho), ({('x', i): F(-1)}, -Cw[i][0]-rho), ({('y', i): F(1)}, Cw[i][1]-rho), ({('y', i): F(-1)}, -Cw[i][1]-rho)]
# shift: x = X + lo (X>=0) with lo = Cw - rho; L = Lp + 4
var = [('x', i) for i in I]+[('y', i) for i in I]+['L']
shift = {('x', i): Cw[i][0]-rho for i in I}; shift.update({('y', i): Cw[i][1]-rho for i in I}); shift['L'] = F(4)
nv = len(var); m = len(rows)
A = []; c = []
for coef, rhs in rows:
    r = [coef.get(v, F(0)) for v in var]+[F(-1) if k == len(A) else F(0) for k in range(m)]
    A.append(r); c.append(rhs-sum(coef.get(v, F(0))*shift[v] for v in var))
b = [F(0)]*nv+[F(0)]*m; b[var.index('L')] = F(-1)
t0 = time.time()
w, val = simplex_max(A, c, b)
sol = {v: w[k]+shift[v] for k, v in enumerate(var)}
print('L* =', float(sol['L']), 'time %.1fs' % (time.time()-t0))
out = {'L': str(sol['L']), 'frames_t': {str(k): str(v) for k, v in T.items()},
       'squares': [{'index': i, 'x': str(sol[('x', i)]), 'y': str(sol[('y', i)]), 'cos': str(U[i][0]), 'sin': str(U[i][1])} for i in I]}
(HERE/'disc3_out.json').write_text(json.dumps(out, indent=1)+'\n', encoding='utf-8', newline='\n')
