"""FLOAT reconciliation with probe-local-e1 (full 17-square system, side variable):
min-sum stress (A^T lam = e_L, lam >= 0), rank, rows able to carry stress, per selection."""
import numpy as np, json
from scipy.optimize import linprog
from kfield import *
from chart import *
ch = chart_def("FULL")
VAR = ch["var"] + [("L", "L")]; VIDX = {v: n for n, v in enumerate(VAR)}; n = len(VAR)
res_all = []
for si, (sel, rows) in enumerate(selections(ch)):
    if si not in (0, 1, 4095, 8191):
        continue
    A = np.zeros((len(rows), n))
    for a, r in enumerate(rows):
        g, dL = row_grad(r)
        for kk, v in g.items():
            A[a, VIDX[kk]] = fl(v)
        A[a, -1] = dL
    m = len(rows)
    eL = np.zeros(n); eL[-1] = 1
    r1 = linprog(np.ones(m), A_eq=A.T, b_eq=eL, bounds=[(0, None)] * m, method="highs")
    lam = r1.x
    # rows that can carry stress: max lam_r subject to A^T lam = e_L, sum lam <= 100
    can = 0
    for r in range(m):
        c = np.zeros(m); c[r] = -1
        rr = linprog(c, A_eq=A.T, b_eq=eL, A_ub=np.ones((1, m)), b_ub=[100], bounds=[(0, None)] * m, method="highs")
        can += (rr.status == 0 and -rr.fun > 1e-9)
    d = dict(selection=si, rows=m, vars=n, rank=int(np.linalg.matrix_rank(A)), minsum=float(lam.sum()),
             min_pos_multiplier=float(lam[lam > 1e-9].min()), rows_can_carry=can)
    res_all.append(d); print(d, flush=True)
json.dump(res_all, open("reconcile_full.json", "w"), indent=1)
