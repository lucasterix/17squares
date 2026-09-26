import time, math, numpy as np
import e1_copy as e1
from cclib import *
P = np.array([(float(x), float(y), float(a)) for (x, y, a) in e1.SQ]); L = float(e1.L)
print('L', L)
P2, L2, w, h = normalize(P); print('norm L', L2, w, h, np.abs(P2-P).max())
t0=time.time()
rows = contact_rows(P, L, 1e-9)
n=17
print('rows', len(rows), 'vv', sum(r['vv'] for r in rows), time.time()-t0)
d = dil_weights(P, L, rows); print('dil min', d.min(), 'max', d.max())
M = L/d
nonvv = np.array([q for q in range(len(rows)) if not rows[q]['vv']])
for mode in ('full','trans'):
    A = build_A(rows, n, mode); e = e_vec(n, mode)
    ok, lam = lp_feasible(A, e, nonvv); print(mode, 'feasible w/o vv', ok)
    lamS, pos = max_support(A, e, cols=nonvv)
    print(mode, 'npos', pos.sum(), 'of', len(nonvv), 'stressed squares', sorted({i for q in np.where(pos)[0] for i in rows[q]['sq']}))
    cols = np.where(pos)[0]
    t0=time.time()
    sols, st = minimal_supports(A, e, rows, n, M, cols, max_sol=30, extra=2, time_limit=20)
    print(mode, 'minimal supports', len(sols), st, time.time()-t0)
    for S, lam in sols[:12]:
        print('   ', len(S), S)
t0=time.time()
bc = best_straight_chain(P, L, step_deg=0.01)
print('straight chain', bc['bound'], 'slack', L-bc['bound'], 'phi', bc['phi'], 'mirror', bc['mirror'], time.time()-t0)
print(bc['trace'])
print(bc['top'])
print('axis', axis_chain_bounds(P, L))
