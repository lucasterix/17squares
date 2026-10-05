"""Cutting-plane LP over exact-style per-interval sweeps for CLASS PROFILES (numerical).

Each class: n (count), box (centre box in unit-square units at side L; None = container),
intervals (from interval_lp.make_intervals, normalized parent side 1), i.e. core at the
midpoint angle with side B and conservative centre envelope r.
Class 0 mass is maximised: min cost.w - sum_{c>=1} n_c G_c,  charge >= 1 on class 0,
charge >= G_c on class c.  Excluded iff optimum < n_0 (then export + exact verification).
"""
import os
import numpy as np, highspy, time
from sweep import sweep_multi, add_sentinel, legal_point_in_cell
from sweep import FAST_SWEEP, boxes_vc, sweep_multi_fast, legal_point_in_cell_fast, FAST_EVORD, boxes_ev, sweep_multi_pre
from anchor_lp import box_lines


class IntervalClassLP:
    def __init__(self, osys, L, classes):
        self.S = osys; self.L = L; self.classes = classes
        K = len(osys.orbits); C = len(classes)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1)
        h.setOptionValue('solver', 'simplex'); h.setOptionValue('simplex_strategy', 1)
        if os.environ.get('LP_TUNE', '1') == '1':
            # LP_TUNE (grb-bench): the first (cold) solve without presolve (HiGHS presolve costs ~40 % of it and only
            # removes empty weight columns; same optimum).  HiGHS never presolves a warm re-solve with a basis.
            # Warm-solve tuning and the safety nets: capped_lp.CappedLP.solve.
            h.setOptionValue('presolve', 'off')
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), osys.cost)
        # class values G_c bounded by +-G_BOUND (server PERF_REPORT, proposal A): never binding for a class
        # with rows (G_c <= a.w, far below 1e4 under the weight cap); keeps a class without rows from making
        # the LP unbounded (then G_c = B, M << need, the separation adds the missing rows)
        B = float(os.environ.get('G_BOUND', '1e4'))
        lo = np.array([1.0] + [-B] * (C - 1)); hi = np.array([1.0] + [B] * (C - 1))
        h.addVars(C, lo, hi)
        h.changeColsCost(C, np.arange(K, K + C, dtype=np.int32), np.array([0.0] + [-cl['n'] for cl in classes[1:]]))
        self.h = h; self.K = K; self.C = C; self.nrows = 0
        self.placements = []
        for cl in classes:
            for iv in cl['intervals']:
                iv['theta'] = 2 * np.arctan(float(iv['t']))
                iv['b'] = float(iv['B']) / 2
                iv['rf'] = float(iv['r'])

    def add_row(self, ci, p, b):
        self.placements.append((ci, p, b))
        r = self.S.row(p, b)
        nz = np.nonzero(r)[0]
        idx = np.concatenate([nz, [self.K + ci]]).astype(np.int32)
        val = np.concatenate([r[nz], [-1.0]])
        self.h.addRow(0.0, highspy.kHighsInf, len(idx), idx, val)
        self.nrows += 1

    def solve(self):
        self.h.run()
        x = np.array(self.h.getSolution().col_value)
        self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:]
        return self.h.getInfo().objective_function_value

    def sweep_iv(self, iv, box, W, thr, K=3):
        th = iv['theta']; b = iv['b']; r = iv['rf']
        ll = box_lines(self.L, th, r, box)
        if ll is None:
            return []
        lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
        if FAST_SWEEP and FAST_EVORD:
            # fa-perf C: boxes, unique v-coordinates and the sorted box events shared per (W, theta, b)
            evs_b, ord_b, vl_b, vr_b, w, vc = boxes_ev(self.S.fs, th, b, W)
            vals, cus, cvs, cb = sweep_multi_pre(evs_b, ord_b, vl_b, vr_b, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
            lpc = legal_point_in_cell_fast
        elif FAST_SWEEP:
            # fa-perf C: boxes + unique v-coordinates shared per (W, theta, b); bit-identical sweep/point
            u0, u1, v0, v1, w, vc = boxes_vc(self.S.fs, th, b, W)
            u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
            vals, cus, cvs, cb = sweep_multi_fast(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
            lpc = legal_point_in_cell_fast
        else:
            u0, u1, v0, v1, w = self.S.fs.boxes(th, b, W)
            u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
            vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
            vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
            lpc = legal_point_in_cell
        out = []
        for val, cell in zip(vals, cb):
            if val < 1e299:
                p = lpc(cell, th, self.L, r, box=box)
                if p is not None:
                    out.append((val, p))
        return out

    def loop(self, maxit=500, verbose=True, K=3, tol=1e-7, every=10):
        M = None
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
            nviol = 0; mins = []
            for ci, cl in enumerate(self.classes):
                g = 1.0 if ci == 0 else self.G[ci]; cm = np.inf
                for iv in cl['intervals']:
                    for v, p in self.sweep_iv(iv, cl.get('box'), W, g - tol, K):
                        cm = min(cm, v)
                        if v < g - tol:
                            self.add_row(ci, p, iv['b']); nviol += 1
                mins.append(cm)
            if verbose and (it % every == 0 or nviol == 0):
                print(f'  it {it} obj={M:.6f} G={np.round(self.G, 5)} mins={np.round(mins, 5)} rows={self.nrows} viol={nviol} t={time.time()-t0:.1f}', flush=True)
            if nviol == 0:
                return M
        return M


    def loop_strided(self, strides=(16, 4, 1), maxit=2000, verbose=True, K=3, tol=1e-7):
        """cutting planes sweeping interval subsets intervals[k::s]; converged at stride s when
        s consecutive iterations (all offsets) add no row.  Ends with a full clean pass (s=1)."""
        M = None; it = 0
        for s_ in strides:
            clean = 0; off = 0
            while clean < s_ and it < maxit:
                t0 = time.time()
                M = self.solve()
                W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
                nviol = 0
                for ci, cl in enumerate(self.classes):
                    g = 1.0 if ci == 0 else self.G[ci]
                    for iv in cl['intervals'][off::s_]:
                        for v, p in self.sweep_iv(iv, cl.get('box'), W, g - tol, K):
                            if v < g - tol:
                                self.add_row(ci, p, iv['b']); nviol += 1
                clean = clean + 1 if nviol == 0 else 0
                if verbose and (it % 10 == 0 or (s_ == 1 and clean == s_)):
                    print(f'  it {it} stride {s_} off {off} obj={M:.6f} G={np.round(self.G, 5)} rows={self.nrows} viol={nviol} t={time.time()-t0:.1f}', flush=True)
                off = (off + 1) % s_; it += 1
        return self.solve()
