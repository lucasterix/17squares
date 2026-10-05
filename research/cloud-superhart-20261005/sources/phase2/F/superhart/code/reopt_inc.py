"""Incremental (warm-started dual simplex) version of ReOpt."""
import numpy as np, highspy, time
from kopt import ReOpt

class ReOptInc(ReOpt):
    def _init_lp(self):
        K = len(self.S.orbits)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'simplex'); h.setOptionValue('simplex_strategy', 1)  # dual
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), self.S.cost)
        self.h = h; self.nrows_lp = 0

    def solve(self):
        if not hasattr(self, 'h'):
            self._init_lp()
        inf = highspy.kHighsInf
        for r in self.R[self.nrows_lp:]:
            nz = np.nonzero(r)[0]
            self.h.addRow(1.0, inf, len(nz), nz.astype(np.int32), r[nz])
        self.nrows_lp = len(self.R)
        self.h.run()
        sol = self.h.getSolution()
        self.w = np.maximum(np.array(sol.col_value), 0.0)
        self.mu = np.array(sol.row_dual)
        return float(self.S.cost @ self.w)
