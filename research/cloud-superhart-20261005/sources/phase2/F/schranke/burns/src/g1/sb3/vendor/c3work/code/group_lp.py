"""Group version of the capped untied LP (numerical search phase only).

One weight system for a whole GROUP of frame patterns.  Classes are the standard frame classes
(interior = class 0 with charge normalised to >= 1 on the sampled rows, corners, sides); pattern
P has counts N[P][k].  With budget c.w and class minima G_k the LP is

    min z   s.t.   z >= c.w - sum_k N[P][k] G_k   for every P in the group   (G_0 = 1),
                   a(p).w >= G_k  for every sampled placement p of class k,
                   c.w <= cap,  0 <= w <= wmax.

z < 0 means: every pattern of the group has sum_k N[P][k] G_k > c.w on the sampled rows.  The
true (float, full chain) check requires this for all P with the true class minima.  Exclusion
is only ever claimed from the exact verification (exact_pool.py) of the exported weights, which
recomputes the 9 standard class minima exactly and tests every pattern and all its D4 images.
"""
import math
import numpy as np
import highspy
from capped_lp import CappedLP


class GroupCappedLP(CappedLP):
    def __init__(self, S, Sm, L, classes, intervals, N, cap=120.0, wmax=2.0):
        super().__init__(S, Sm, L, classes, intervals, cap=cap, wmax=wmax)
        K, C = self.K, self.C
        inf = highspy.kHighsInf
        # objective: z only
        self.h.changeColsCost(K, np.arange(K, dtype=np.int32), np.zeros(K))
        self.h.changeColsCost(C, np.arange(K, K + C, dtype=np.int32), np.zeros(C))
        self.h.addVar(-inf, inf)
        self.iz = K + C
        self.h.changeColCost(self.iz, 1.0)
        self.N = np.array(N, dtype=float)
        assert self.N.shape[1] == C
        cidx = np.nonzero(S.cost)[0].astype(np.int32)
        for P in self.N:
            idx = [self.iz] + list(cidx) + [K + k for k in range(1, C) if P[k] != 0]
            val = [1.0] + list(-S.cost[cidx].astype(float)) + [float(P[k]) for k in range(1, C) if P[k] != 0]
            self.h.addRow(-float(P[0]), inf, len(idx), np.array(idx, dtype=np.int32), np.array(val, dtype=float))
        self.off = 1 + len(self.N)

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:self.K + self.C]
        self.w[self.w < 1e-8] = 0.0
        self.z = x[self.iz]
        rd = np.abs(np.array(sol.row_dual))
        self.pdual = rd[1:self.off]
        self.mu = rd[self.off:]
        self.rowval = np.array(sol.row_value)[self.off:]
        self.status = self.h.modelStatusToString(self.h.getModelStatus())
        return self.h.getInfo().objective_function_value

    def update_age(self):
        if not hasattr(self, 'age2'):
            self.age2 = []
        while len(self.age2) < len(self.placements):
            self.age2.append(0)
        # row activity of placement rows is a.w - G_k (row value), slack when clearly positive
        rv = self.rowval
        for i in range(min(len(rv), len(self.placements))):
            ci = self.placements[i][0]
            g = 1.0 if ci == 0 else abs(float(self.G[ci]))
            self.age2[i] = self.age2[i] + 1 if rv[i] > 0.02 * max(1.0, g) else 0

    def purge_old(self, max_age=10, keep_min=20000):
        n = len(self.placements)
        if n <= keep_min or not hasattr(self, 'age2'):
            return 0
        idx = [i for i in range(min(n, len(self.age2))) if self.age2[i] >= max_age]
        if not idx:
            return 0
        self.h.deleteRows(len(idx), np.array([i + self.off for i in idx], dtype=np.int32))
        sidx = set(idx)
        self.placements = [p for i, p in enumerate(self.placements) if i not in sidx]
        self.age2 = [a for i, a in enumerate(self.age2) if i not in sidx]
        self.nrows = len(self.placements)
        return len(idx)

    def pattern_margins(self, mins):
        """sum_k N[P][k] m_k - c.w for every pattern (m_0 = true interior minimum)"""
        Mw = float(self.S.cost @ self.w)
        m = np.array(mins, dtype=float)
        return self.N @ m - Mw, Mw

    def true_check(self, safety=None):
        import os
        if safety is None:
            # float pre-check only; the exact verification decides (CHECK_SAFETY, default 5e-4)
            safety = float(os.environ.get('CHECK_SAFETY', '5e-4'))
        W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
        Mw = float(self.S.cost @ self.w)
        thr = Mw * (1 + safety)
        ub = [self._class_min(cl, W, 8) for cl in self.classes]
        tot_ub = self.N @ np.array(ub)
        if tot_ub.min() <= thr:
            return False, (tot_ub.min() - Mw) / max(Mw, 1e-12), ub
        mins = list(ub)
        order = sorted(range(len(self.classes)), key=lambda i: -self.N[:, i].max())
        for i in order:
            mins[i] = self._class_min(self.classes[i], W, 1)
            tot = self.N @ np.array(mins)
            if tot.min() <= thr:
                return False, (tot.min() - Mw) / max(Mw, 1e-12), mins
        tot = self.N @ np.array(mins)
        return bool(tot.min() > thr), (tot.min() - Mw) / max(Mw, 1e-12), mins
