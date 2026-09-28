"""Bounded untied cutting-plane LP (numerical search phase).

The plain cutting-plane LP (min c.w - sum_{k>=1} n_k G_k, class-0 charge >= 1) is UNBOUNDED
whenever the sampled rows admit no fractional packing of the fixed classes (and in fact for
every pattern whose frame classes alone are infeasible); HiGHS then returns a non-optimal
point, which made earlier loops oscillate.  Here the budget is capped (c.w <= cap) and each
weight bounded (w <= wmax); every LP solve is then Optimal and the objective is monotone.
Every `check_every` iterations the TRUE float class minima of the current weights are
computed on the full interval chains; the loop stops as soon as the current weights exclude
(sum n_k min_k > c.w (1+safety)).  If the LP converges with objective >= need while the
cap or wmax is active, both are relaxed and the loop continues.
"""
import time, math
import numpy as np
import highspy
from untied_lp import UntiedClassLP


class CappedLP(UntiedClassLP):
    def __init__(self, S, Sm, L, classes, intervals, cap=120.0, wmax=2.0):
        super().__init__(S, Sm, L, classes, intervals)
        idx = np.nonzero(S.cost)[0].astype(np.int32)
        self.h.addRow(-highspy.kHighsInf, cap, len(idx), idx, S.cost[idx].astype(float))
        self.cap = cap; self.wmax = wmax
        self.h.changeColsBounds(self.K, np.arange(self.K, dtype=np.int32), np.zeros(self.K), np.full(self.K, wmax))

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:]
        self.mu = np.abs(np.array(sol.row_dual))[1:]
        self.status = self.h.modelStatusToString(self.h.getModelStatus())
        return self.h.getInfo().objective_function_value

    def relax(self, factor=3.0):
        self.cap *= factor; self.wmax *= factor
        self.h.changeRowBounds(0, -highspy.kHighsInf, self.cap)
        self.h.changeColsBounds(self.K, np.arange(self.K, dtype=np.int32), np.zeros(self.K), np.full(self.K, self.wmax))

    def binding(self):
        Mw = float(self.S.cost @ self.w)
        return Mw > self.cap * (1 - 1e-6) or float(self.w.max()) > self.wmax * (1 - 1e-6)

    def true_check(self, safety=5e-4):
        W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
        Mw = float(self.S.cost @ self.w)
        tot = 0.0; mins = []
        for cl in self.classes:
            m = math.inf
            for box in cl['boxes']:
                for mirror in cl.get('mirrors', (False, True)):
                    for iv in cl.get('ivs', self.ivs):
                        for v, p in self.sweep(iv, box, mirror, W, 1e300, 1):
                            if v < m:
                                m = v
            mins.append(m); tot += cl['n'] * m
        return tot > Mw * (1 + safety), (tot - Mw) / max(Mw, 1e-12), mins


def run_capped(lp, need, strides=(16, 4, 1), maxit=1500, cap_rows=600, check_every=5, verbose=True,
               every=5, eps_split=None, t_budget=None, relax_max=3):
    """returns (status, M, info): status 'excluded' | 'not_excluded' | 'split' (lower bound >= need - eps_split)
    | 'budget' (time/iteration limit)."""
    t0 = time.time(); it = 0; nrelax = 0; M = None
    while True:
        conv = False
        for s_ in strides:
            clean = 0; off = 0
            while clean < s_ and it < maxit:
                ti = time.time()
                M = lp.solve()
                if eps_split is not None and M >= need - eps_split and not lp.binding():
                    return 'split', M, dict(it=it)
                if it % check_every == check_every - 1 and M < need - 0.02:
                    ok, sp, mins = lp.true_check()
                    if verbose:
                        print(f'  check it {it}: surplus {sp:+.5f} mins {np.round(mins, 3)}', flush=True)
                    if ok:
                        return 'excluded', M, dict(it=it, surplus=sp, mins=mins)
                W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
                cands = []
                for ci, cl in enumerate(lp.classes):
                    g = 1.0 if ci == 0 else lp.G[ci]
                    for box in cl['boxes']:
                        for mirror in cl.get('mirrors', (False, True)):
                            for iv in cl.get('ivs', lp.ivs)[off::s_]:
                                for v, p in lp.sweep(iv, box, mirror, W, g - 1e-7, 3):
                                    if v < g - 1e-7:
                                        cands.append((v - g, ci, p, iv['b']))
                cands.sort(key=lambda t: t[0])
                for _, ci, p, b in cands[:cap_rows]:
                    lp.add_row(ci, p, b)
                clean = clean + 1 if not cands else 0
                if verbose and (it % every == 0 or (s_ == 1 and clean == s_)):
                    print(f'  it {it} s{s_} {lp.status} obj={M:.5f} cost={float(lp.S.cost @ lp.w):.2f} rows={lp.nrows} viol={len(cands)} t={time.time()-ti:.1f}', flush=True)
                off = (off + 1) % s_; it += 1
                if t_budget and time.time() - t0 > t_budget:
                    return 'budget', M, dict(it=it)
            if it >= maxit:
                return 'budget', M, dict(it=it)
        M = lp.solve()
        ok, sp, mins = lp.true_check()
        if ok:
            return 'excluded', M, dict(it=it, surplus=sp, mins=mins)
        if lp.binding() and nrelax < relax_max:
            nrelax += 1; lp.relax()
            if verbose:
                print(f'  relax cap -> {lp.cap} wmax -> {lp.wmax}', flush=True)
            continue
        return 'not_excluded', M, dict(it=it, surplus=sp, mins=mins, binding=lp.binding())
