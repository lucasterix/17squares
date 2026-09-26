"""FLOAT reconciliation with A4 (stress_Bprime.py / kappa_face.py): for chart B' (own exact gradients, float display),
maximise tau s.t. A^T lam = 0, sum lam = 1, lam >= tau (A4's normalisation; fixed side), and float rank.
A4 reports min over branches 1.485066e-03 and rank 39 on all 32 branches."""
import json, numpy as np
from scipy.optimize import linprog
from kfield import *
from chart import *
import cones as CN
ch = chart_def("Bp"); VAR = ch["var"]; VIDX = {v: n for n, v in enumerate(VAR)}; n = len(VAR)
CN.VAR, CN.VIDX, CN.NVAR = VAR, VIDX, n
groups = {}
for sel, rows in selections(ch):
    groups.setdefault(CN.key_of(rows), []).append(rows)
taus, ranks = [], []
for k, mem in groups.items():
    A, aL = CN.fmat(mem[0]); m = A.shape[0]
    c = np.zeros(m + 1); c[-1] = -1
    Aeq = np.vstack([np.hstack([A.T, np.zeros((n, 1))]), np.hstack([np.ones((1, m)), np.zeros((1, 1))])])
    beq = np.concatenate([np.zeros(n), [1.0]])
    Aub = np.hstack([-np.eye(m), np.ones((m, 1))])
    r = linprog(c, A_ub=Aub, b_ub=np.zeros(m), A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * m + [(None, None)], method="highs")
    taus.append(-r.fun); ranks.append(int(np.linalg.matrix_rank(A, tol=1e-9)))
out = dict(status="FLOAT", classes=len(groups), min_tau_sum_normalised=min(taus), max_tau=max(taus), ranks=sorted(set(ranks)),
           a4_value=1.485066e-3)
print(out)
json.dump(out, open("reconcile_a4.json", "w"), indent=1)
raise SystemExit(0 if abs(min(taus) - 1.485066e-3) < 1e-8 and set(ranks) == {39} else 1)
