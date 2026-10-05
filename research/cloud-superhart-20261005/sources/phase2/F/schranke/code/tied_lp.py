"""Capped cutting-plane LP for TIED (D4-invariant) weights over the full orbit system
(numerical search phase only).

A tied class is one canonical piece: a centre box (T-units) and a chain of half-angle intervals
with theta in [0, 45 deg]; the class claim is that each of its squares has a D4 image in the
piece (the tied charge is D4-invariant, so the piece minimum bounds the charge of the square).
Same LP form and loop as capped_lp.CappedLP / run_capped (cap on c.w, weight bounds, IPM,
true float checks, margins); exclusion is only claimed after the exact verification
(verify_classprofile.py, verify_box.js).
"""
import os
import numpy as np
import highspy
from interval_class_lp import IntervalClassLP
from capped_lp import CappedLP


class TiedCappedLP(IntervalClassLP):
    def __init__(self, osys, L, classes, cap=120.0, wmax=2.0):
        super().__init__(osys, L, classes)
        self.Sm = None; self.ivs = None
        for cl in classes:
            cl['boxes'] = [cl['box']]; cl['ivs'] = cl['intervals']; cl['mirrors'] = (False,)
        idx = np.nonzero(osys.cost)[0].astype(np.int32)
        self.h.addRow(-highspy.kHighsInf, cap, len(idx), idx, osys.cost[idx].astype(float))
        self.cap = cap; self.wmax = wmax
        self.h.changeColsBounds(self.K, np.arange(self.K, dtype=np.int32), np.zeros(self.K), np.full(self.K, wmax))
        if os.environ.get('LP_SOLVER', 'ipm') == 'ipm':
            self.h.setOptionValue('solver', 'ipm'); self.h.setOptionValue('run_crossover', 'off')
        self.margin = 0.0

    def sweep(self, iv, box, mirror, W, thr, K=3):
        return self.sweep_iv(iv, box, W, thr, K)


for _name in ('add_row', 'add_rows', 'set_margin', 'solve', 'update_age', 'purge_old', 'relax', 'binding', '_class_min', 'true_check'):
    setattr(TiedCappedLP, _name, getattr(CappedLP, _name))
