"""a4-lemmas (FLOAT, HiGHS): Stiemke-type certificate for chart B' (midpoint shelf): for every derivative-distinct
branch, maximise tau s.t. A^T lam = 0, sum lam = 1, lam_r >= tau (fixed side: the L column is dropped); rank A = 39.
tau > 0 and full column rank  <=>  first-order cone {A d >= 0} = {0}.  Compared with the vertex-shelf chart B."""
import numpy as np
from scipy.optimize import linprog
import chartB as C
for alphas in ([0.0, 1.0], [0.5]):
    nraw, br = C.branches(alphas)
    iL = C.VARS.index(C.IL); taus = []; ranks = []
    for sel, A in br:
        A2 = np.delete(A, iL, axis=1); nr, nv = A2.shape
        # variables (lam_1..lam_nr, tau): maximise tau
        c = np.zeros(nr + 1); c[-1] = -1
        Aeq = np.vstack([np.hstack([A2.T, np.zeros((nv, 1))]), np.hstack([np.ones((1, nr)), np.zeros((1, 1))])])
        beq = np.concatenate([np.zeros(nv), [1.0]])
        Aub = np.hstack([-np.eye(nr), np.ones((nr, 1))]); bub = np.zeros(nr)
        r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=[(0, None)]*nr + [(None, None)], method='highs')
        taus.append(-r.fun if r.status == 0 else -np.inf); ranks.append(np.linalg.matrix_rank(A2, tol=1e-9))
    print("shelf %s: %d branches, rows %d, min over branches of max-min multiplier tau = %.6e, ranks %s" % (
        alphas, len(br), br[0][1].shape[0], min(taus), sorted(set(ranks))))
