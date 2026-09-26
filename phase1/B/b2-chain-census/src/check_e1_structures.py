"""Independent sanity check (FLOAT, plain scipy LPs, no MILP): for E1exact verify that
 (a) the chain square set supports a translational L-stress and every proper subset obtained by deleting one square does not;
 (b) the same for the two 10-square pocket structures;
 (c) no proper subset of the 16-square core supports a full (torque-balanced) stress (delete-one test);
 (d) the dilation identity sum lam_k d_k = L holds for random vertices of P_T and P."""
import numpy as np
from scipy.optimize import linprog
import e1_copy as e1
from cclib import contact_rows, dil_weights, build_A, e_vec
P = np.array([(float(x), float(y), float(a)) for (x, y, a) in e1.SQ]); L = float(e1.L); n = 17
rows = contact_rows(P, L, 1e-9)
rows = [r for r in rows if not r['vv']]
d = dil_weights(P, L, rows)
def feasible(S, mode):
    cols = [q for q, r in enumerate(rows) if set(r['sq']) <= set(S)]
    if not cols: return False
    A = build_A(rows, n, mode)[:, cols]; e = e_vec(n, mode)
    res = linprog(np.zeros(len(cols)), A_eq=A, b_eq=e, bounds=[(0, None)] * len(cols), method='highs')
    return res.status == 0
ok = True
for name, S in (('chain', [0, 2, 3, 6, 8, 14]), ('pocket7', [1, 3, 4, 7, 8, 11, 12, 13, 15, 16]), ('pocket5', [0, 3, 5, 7, 10, 11, 12, 13, 15, 16])):
    f = feasible(S, 'trans'); dels = [feasible([i for i in S if i != j], 'trans') for j in S]
    print(name, 'trans-feasible', f, 'any delete-one feasible', any(dels), 'full-feasible', feasible(S, 'full'))
    ok &= f and not any(dels)
core = [i for i in range(17) if i != 9]
f = feasible(core, 'full'); dels = [feasible([i for i in core if i != j], 'full') for j in core]
print('core16 full-feasible', f, 'any delete-one full-feasible', any(dels))
ok &= f and not any(dels)
rng = np.random.default_rng(1)
for mode in ('trans', 'full'):
    A = build_A(rows, n, mode); e = e_vec(n, mode)
    errs = []
    for _ in range(20):
        c = rng.normal(size=len(rows))
        res = linprog(c, A_eq=A, b_eq=e, bounds=[(0, None)] * len(rows), method='highs')
        errs.append(abs(res.x @ d - L))
    print(mode, 'dilation identity max |sum lam d - L| over 20 random vertices: %.2e' % max(errs))
    ok &= max(errs) < 1e-8
print('CHECK_OK' if ok else 'CHECK_FAIL')
