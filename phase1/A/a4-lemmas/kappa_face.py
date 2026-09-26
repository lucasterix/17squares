"""a4-lemmas (FLOAT, HiGHS): fixed-side face-LP modulus kappa_b = min_{|d|_inf=1} max_r (-grad g_r . d) for chart B
(vertex shelf rows, alphas 0 1) and chart B' (midpoint shelf row, alpha 0.5).  L is fixed (d_L = 0).
Per face (j,sigma): min s s.t. s >= -A_r d, d_j = sigma, -1 <= d <= 1."""
import numpy as np, sys
from scipy.optimize import linprog
import chartB as C
def kappa(A):
    iL = C.VARS.index(C.IL); keep = [c for c in range(A.shape[1]) if c != iL]; A = A[:, keep]
    nr, nv = A.shape; best = (np.inf, None)
    for j in range(nv):
        for sg in (1, -1):
            c = np.zeros(nv + 1); c[-1] = 1.0                       # variables (d, s): minimise s
            Aub = np.hstack([-A, -np.ones((nr, 1))])                 # -A d - s <= 0
            bnds = [(-1, 1)]*nv + [(None, None)]; bnds[j] = (sg, sg)
            r = linprog(c, A_ub=Aub, b_ub=np.zeros(nr), bounds=bnds, method='highs')
            if r.status == 0 and r.fun < best[0]: best = (r.fun, (C.NAMES[C.VARS[keep[j]]], sg))
    return best
for alphas in ([0.0, 1.0], [0.5]):
    nraw, br = C.branches(alphas)
    ks = [kappa(A) for sel, A in br]
    kmin = min(ks, key=lambda t: t[0])
    print("shelf fractions %s: %d distinct branches, kappa_b min %.9f at face %s, max %.9f" % (alphas, len(br), kmin[0], kmin[1], max(k[0] for k in ks)))
