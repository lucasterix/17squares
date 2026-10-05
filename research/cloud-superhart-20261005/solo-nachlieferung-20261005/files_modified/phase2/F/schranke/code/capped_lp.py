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
import os, time, math
import numpy as np
import highspy
from untied_lp import UntiedClassLP


class LPTimeout(Exception):
    pass


# EARLY_OPEN (03.10.): nur wirksam, wenn der Aufrufer es einschaltet (tools/node_init.py, nicht die Runden in rulecg.py)
EARLY_OPEN_ENABLED = False


# ---- fa-perf C/D helpers: interval-major evaluation of per-class sweeps (identical results) ----
FAST_SEP = os.environ.get('FAST_SEP', '1') == '1'
CHECK_HIER = os.environ.get('CHECK_HIER', '1') == '1'


def _tied_like(lp):
    """one box and no mirror per class (TiedCappedLP): sweeps of different classes share (theta, b) boxes"""
    return all(len(cl.get('boxes', ())) == 1 and tuple(cl.get('mirrors', (False, True))) == (False,) for cl in lp.classes)


def _grouped_sweeps(lp, specs, W):
    """specs: list of (box, ivs, thr, K).  Returns, per spec and interval, lp.sweep(iv, box, False, W, thr, K),
    evaluated interval-major (grouped by (theta, b), so the boxes of one angle are built once and shared by
    all classes).  Each sweep is a pure function of its arguments: results identical to the class-major loops."""
    outs = [[None] * len(sp[1]) for sp in specs]
    jobs = {}
    for si, (box, ivs, thr, K) in enumerate(specs):
        for j, iv in enumerate(ivs):
            jobs.setdefault((iv['theta'], iv['b']), []).append((si, j))
    for lst in jobs.values():
        for si, j in lst:
            box, ivs, thr, K = specs[si]
            outs[si][j] = lp.sweep(ivs[j], box, False, W, thr, K)
    return outs


def _min_of(outs):
    m = math.inf
    for out in outs:
        for v, p in out:
            if v < m:
                m = v
    return m


class CappedLP(UntiedClassLP):
    def __init__(self, S, Sm, L, classes, intervals, cap=120.0, wmax=2.0):
        super().__init__(S, Sm, L, classes, intervals)
        idx = np.nonzero(S.cost)[0].astype(np.int32)
        self.h.addRow(-highspy.kHighsInf, cap, len(idx), idx, S.cost[idx].astype(float))
        self.cap = cap; self.wmax = wmax
        self.h.changeColsBounds(self.K, np.arange(self.K, dtype=np.int32), np.zeros(self.K), np.full(self.K, wmax))
        # interior point without crossover: central (non-vertex) optima stabilise the cutting planes
        # (about 4x fewer iterations than dual simplex on the hard f=12 patterns)
        import os
        if os.environ.get('LP_SOLVER', 'ipm') == 'ipm':
            self.h.setOptionValue('solver', 'ipm'); self.h.setOptionValue('run_crossover', 'off')
        self.margin = 0.0

    def add_row(self, ci, p, b):
        """placement row a(p).w - G_ci >= margin (margin 0 = the plain cutting plane)"""
        self.placements.append((ci, p, b))
        r = self.S.row(p, b)
        nz = np.nonzero(r)[0]
        idx = np.concatenate([nz, [self.K + ci]]).astype(np.int32)
        val = np.concatenate([r[nz], [-1.0]])
        self.h.addRow(float(self.margin), highspy.kHighsInf, len(idx), idx, val)
        self.nrows += 1
        self._dirty = True

    def add_rows(self, items):
        """add_row for a list of (ci, p, b) in this order, one HiGHS addRows call (fa-perf B).
        Same rows, same order, same bounds as the add_row loop; FAST_ROWS=0 falls back to that loop."""
        if not items:
            return
        if os.environ.get('FAST_ROWS', '1') != '1' or not hasattr(self.S, 'row_sparse'):
            for ci, p, b in items:
                self.add_row(ci, p, b)
            return
        n = len(items)
        starts = np.empty(n, np.int32); idxs = []; vals = []; pos = 0
        for r_, (ci, p, b) in enumerate(items):
            self.placements.append((ci, p, b))
            nz, v = self.S.row_sparse(p, b)
            starts[r_] = pos; pos += len(nz) + 1
            idxs.append(nz); idxs.append(np.array([self.K + ci], np.int64))
            vals.append(v); vals.append(np.array([-1.0]))
        idx = np.concatenate(idxs).astype(np.int32); val = np.concatenate(vals)
        self.h.addRows(n, np.full(n, float(self.margin)), np.full(n, highspy.kHighsInf), len(idx), starts, idx, val)
        self.nrows += n
        self._dirty = True

    def set_margin(self, eps):
        """require every sampled placement to exceed its class value by eps (robust weights: the
        true minima over the unsampled neighbours then stay >= the class values).  Search phase
        only; exclusion is decided by the true check and the exact verification."""
        self.margin = float(eps)
        self._dirty = True
        off = getattr(self, 'off', 1); n = len(self.placements)
        if n:
            idx = np.arange(off, off + n, dtype=np.int32)
            self.h.changeRowsBounds(n, idx, np.full(n, self.margin), np.full(n, highspy.kHighsInf))

    def solve(self):
        tune = os.environ.get('LP_TUNE', '1') == '1'
        if tune and getattr(self, '_last_ok', False) and not getattr(self, '_dirty', True):
            # LP_TUNE (grb-bench): nothing changed since the last solve, which ended Optimal (no row, bound, margin or
            # cap change): HiGHS would refactorise and return the same basis and solution with 0 iterations; reuse it
            return self._last_obj
        # guard against simplex stalls (observed: single dual-simplex solves hanging for hours on
        # degenerate nodes): time-limit each solve, then fall back to IPM without crossover
        tl = float(os.environ.get('LP_TLIM', '1200'))
        # HiGHS compares time_limit with the CUMULATIVE run time of this Highs object (all run() calls of the
        # cutting-plane loop; bug-data/highs_timer_test.py, highspy 1.15.1): without the offset every solve
        # after 1200 s of LP time in a node aborts at once (-> ipm) and the node dies at 2400 s (LPTimeout)
        MS = highspy.HighsModelStatus
        nopert = tune and getattr(self, '_nopert', False)
        if nopert:
            # LP_TUNE safety net (warm solve without cost perturbation): own short cumulative time limit; if the solve
            # does not end Optimal (time limit included), the perturbation goes back to the default for this LP
            # object for good and the LP is solved once more from the current basis with the normal limit (and the
            # IPM fallback below)
            self.h.setOptionValue('time_limit', self.h.getRunTime() + float(os.environ.get('LP_TUNE_WARM_TLIM', '120')))
            self.h.run()
            if self.h.getModelStatus() != MS.kOptimal:
                print('LP_TUNE fallback %s' % self.h.modelStatusToString(self.h.getModelStatus()), flush=True)
                self.h.setOptionValue('dual_simplex_cost_perturbation_multiplier', 1.0)
                self._nopert = nopert = False
                self.tune_fallbacks = getattr(self, 'tune_fallbacks', 0) + 1
        if not nopert:
            self.h.setOptionValue('time_limit', self.h.getRunTime() + tl)
            self.h.run()
            if tune and getattr(self, '_nsolved', 0) == 0 and self.h.getModelStatus() not in (MS.kOptimal, MS.kTimeLimit):
                # LP_TUNE safety net (cold solve without presolve): anything but Optimal / time limit -> presolve back
                # to the default and one more solve (the solution is then that of LP_TUNE=0); the LP object keeps
                # the default perturbation (no LP_TUNE warm solves after a cold fallback)
                print('LP_TUNE fallback %s' % self.h.modelStatusToString(self.h.getModelStatus()), flush=True)
                self.h.setOptionValue('presolve', 'choose')
                self.tune_fallbacks = getattr(self, 'tune_fallbacks', 0) + 1
                self.h.setOptionValue('time_limit', self.h.getRunTime() + tl)
                self.h.run()
            if self.h.getModelStatus() == highspy.HighsModelStatus.kTimeLimit:
                print('LP time limit %.0fs: switching to ipm' % tl, flush=True)
                self.h.setOptionValue('solver', 'ipm'); self.h.setOptionValue('run_crossover', 'off')
                self.h.setOptionValue('time_limit', self.h.getRunTime() + float(os.environ.get('LP_TLIM2', '2400')))
                self.h.run()
                if self.h.getModelStatus() == highspy.HighsModelStatus.kTimeLimit:
                    raise LPTimeout('simplex and ipm time limits exceeded')
                if os.environ.get('LP_SOLVER', 'ipm') != 'ipm':
                    self.h.setOptionValue('solver', 'choose'); self.h.setOptionValue('run_crossover', 'on')
        if tune:
            self._nsolved = getattr(self, '_nsolved', 0) + 1
            if self._nsolved == 1 and not getattr(self, 'tune_fallbacks', 0):
                # LP_TUNE: warm re-solves of the cutting-plane loop without the dual simplex cost perturbation (on
                # degenerate LPs the random perturbation moves the vertex across the optimal face: many pivots and
                # extra cut rounds).  The first (cold) solve keeps it (without it the cold dual simplex stalls).
                self.h.setOptionValue('dual_simplex_cost_perturbation_multiplier', 0.0)
                self._nopert = True
            self._dirty = False
            self._last_ok = self.h.getModelStatus() == MS.kOptimal
        sol = self.h.getSolution()
        x = np.array(sol.col_value)
        self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:]
        # interior-point solutions keep every weight slightly positive; weights below 1e-8 are
        # dropped (consistently for separation, true check, budget and export; mass ~1e-6)
        self.w[self.w < 1e-8] = 0.0
        self.mu = np.abs(np.array(sol.row_dual))[1:]
        self.rowval = np.array(sol.row_value)[1:]
        self.status = self.h.modelStatusToString(self.h.getModelStatus())
        self._last_obj = self.h.getInfo().objective_function_value
        return self._last_obj

    def update_age(self):
        """a row is 'inactive' when its slack a.w - G_k exceeds 2% of max(1, G_k) (works for
        interior-point solutions, whose duals are all slightly positive)"""
        if not hasattr(self, 'age2'):
            self.age2 = []
        while len(self.age2) < len(self.placements):
            self.age2.append(0)
        rv = self.rowval
        # PURGE_SLACK (F/schranke, 03.10. 23:15): Schwelle für 'inaktiv' als Anteil von max(1, G_k), gemessen über der
        # Marge; Standard 0.02 ohne Marge wie bisher.  Messung (tools/lp_speed.py, f11_c2 r.2 PR11L): 2 692 von 13 295
        # Zeilen straff, das LP nur daraus hat dasselbe M und löst 5-25x schneller
        thr = float(os.environ.get('PURGE_SLACK', '0.02'))
        mg = float(getattr(self, 'margin', 0.0)) if 'PURGE_SLACK' in os.environ else 0.0
        for i in range(min(len(rv), len(self.placements))):
            ci = self.placements[i][0]
            g = 1.0 if ci == 0 else abs(float(self.G[ci]))
            self.age2[i] = self.age2[i] + 1 if rv[i] - mg > thr * max(1.0, g) else 0

    def purge_old(self, max_age=10, keep_min=20000):
        """drop rows that have been clearly slack for >= max_age consecutive solves (only when
        the LP is large); the bounded LP stays optimal, rows can be re-generated by the separation."""
        n = len(self.placements)
        if n <= keep_min or not hasattr(self, 'age2'):
            return 0
        idx = [i for i in range(min(n, len(self.age2))) if self.age2[i] >= max_age]
        if not idx:
            return 0
        self.h.deleteRows(len(idx), np.array([i + 1 for i in idx], dtype=np.int32))
        self._dirty = True
        sidx = set(idx)
        self.placements = [p for i, p in enumerate(self.placements) if i not in sidx]
        self.age2 = [a for i, a in enumerate(self.age2) if i not in sidx]
        self.nrows = len(self.placements)
        # 03.10. 23:52: Duale und Zeilenwerte des letzten Solves mit denselben Zeilen kürzen, sonst gehört mu[r] nach dem
        # Löschen nicht mehr zu placements[r] (Auffrischung, Zeilenfilter und gespeicherter Zustand lesen beides
        # zusammen).  Gelöscht werden nur Zeilen mit Index < len(age2) = Zeilen beim letzten Solve.
        for att in ('mu', 'rowval'):
            arr = getattr(self, att, None)
            if arr is not None and len(arr):
                m = np.ones(len(arr), bool); m[[i for i in idx if i < len(arr)]] = False
                setattr(self, att, np.asarray(arr)[m])
        return len(idx)

    def relax(self, factor=3.0):
        self.cap *= factor; self.wmax *= factor
        self._dirty = True
        self.h.changeRowBounds(0, -highspy.kHighsInf, self.cap)
        self.h.changeColsBounds(self.K, np.arange(self.K, dtype=np.int32), np.zeros(self.K), np.full(self.K, self.wmax))

    def binding(self):
        Mw = float(self.S.cost @ self.w)
        prim = Mw > self.cap * (1 - 1e-3) or float(self.w.max()) > self.wmax * (1 - 1e-3)
        if not prim or os.environ.get('BIND_DUAL', '1') != '1':
            return prim
        # bug-core F1: an ACTIVE cap / weight bound limits the LP value only if it has a nonzero dual (row dual
        # of the cap row 0, reduced costs of the weights at wmax).  With zero duals the same LP without cap and
        # bounds has the same value on the same rows (dual-degenerate optimum: c.w grows along an optimal face,
        # the simplex vertex sits on the cap), so relax() cannot change M and the early split is justified.
        # Must be called right after solve() (as in run_capped).
        sol = self.h.getSolution()
        tol = float(os.environ.get('BIND_DUAL_TOL', '1e-9'))
        if abs(float(sol.row_dual[0])) > tol:
            return True
        at = np.nonzero(self.w >= self.wmax * (1 - 1e-3))[0]
        return bool(len(at)) and float(np.abs(np.asarray(sol.col_dual)[at]).max()) > tol

    def _class_min(self, cl, W, stride=1):
        m = math.inf
        for box in cl['boxes']:
            for mirror in cl.get('mirrors', (False, True)):
                for iv in cl.get('ivs', self.ivs)[::stride]:
                    for v, p in self.sweep(iv, box, mirror, W, 1e300, 1):
                        if v < m:
                            m = v
        return m

    def true_check(self, safety=None):
        """float check of the current weights on the full chains.  Cheap rejections first:
        (1) minima over every 8th interval are >= the true minima, so if they already fail, the
        full check fails; (2) during the full pass, remaining classes are bounded above by the
        sampled minima; abort as soon as the bound cannot exceed the budget.
        safety: relative float margin (env CHECK_SAFETY, default 5e-4); a float pre-check only,
        the exact verification decides."""
        import os
        if safety is None:
            safety = float(os.environ.get('CHECK_SAFETY', '5e-4'))
        W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
        Mw = float(self.S.cost @ self.w)
        thr = Mw * (1 + safety)
        tied = FAST_SEP and _tied_like(self)
        if tied:
            ivl = [cl.get('ivs', self.ivs) for cl in self.classes]
            o8 = _grouped_sweeps(self, [(cl['boxes'][0], ivs[::8], 1e300, 1) for cl, ivs in zip(self.classes, ivl)], W)
            ub = [_min_of(o) for o in o8]
        else:
            ub = [self._class_min(cl, W, 8) for cl in self.classes]
        tot_ub = sum(cl['n'] * m for cl, m in zip(self.classes, ub))
        if tot_ub <= thr:
            return False, (tot_ub - Mw) / max(Mw, 1e-12), ub
        mins = list(ub); tot = tot_ub
        order = sorted(range(len(self.classes)), key=lambda i: -self.classes[i]['n'])
        if tied and CHECK_HIER:
            # fa-perf D (exact): same class order as below, but each class is refined level by level
            # (intervals 4 mod 8, then 2 mod 4, then odd; the stride-8 intervals are not swept again) and the
            # upper bound sum_k n_k min_k is tested after every level; stop as soon as it is clearly below the
            # threshold (the full minima can only be smaller, so the original check fails as well).  Never more
            # sweeps than the original full pass.  If no early stop happens, all full minima are known and the
            # original sequence below reproduces the original decision and return values exactly.
            cur = list(ub); gap = 1e-9 * max(Mw, 1e-12)
            for i in order:
                cl = self.classes[i]; ivs = ivl[i]
                for st in (4, 2, 1):
                    sub = [iv for j, iv in enumerate(ivs) if j % (2 * st) == st]
                    if not sub:
                        continue
                    cur[i] = min(cur[i], _min_of(_grouped_sweeps(self, [(cl['boxes'][0], sub, 1e300, 1)], W)[0]))
                    bnd = sum(c_['n'] * m for c_, m in zip(self.classes, cur))
                    if bnd <= thr - gap:
                        return False, (bnd - Mw) / max(Mw, 1e-12), cur
            for i in order:
                m = cur[i]
                tot += self.classes[i]['n'] * (m - mins[i]); mins[i] = m
                if tot <= thr:
                    return False, (tot - Mw) / max(Mw, 1e-12), mins
            return tot > thr, (tot - Mw) / max(Mw, 1e-12), mins
        for i in order:
            m = self._class_min(self.classes[i], W, 1)
            tot += self.classes[i]['n'] * (m - mins[i]); mins[i] = m
            if tot <= thr:
                return False, (tot - Mw) / max(Mw, 1e-12), mins
        return tot > thr, (tot - Mw) / max(Mw, 1e-12), mins


def run_capped(lp, need, strides=(16, 4, 1), maxit=1500, cap_rows=600, check_every=5, verbose=True,
               every=5, eps_split=None, t_budget=None, relax_max=3, purge_min=12000, stall_it=20):
    """returns (status, M, info): status 'excluded' | 'not_excluded' | 'split' (lower bound >= need - eps_split)
    | 'budget' (time/iteration limit)."""
    t0 = time.time(); it = 0; nrelax = 0; M = None
    hist = []; stall_viol = 2e-4
    best_ok = None; first_ok_it = None; target_margin = 0.004; extra_after = 15
    # RR_ZERO_STOP (F/schranke, 05.10. 07:10, Übernahme): besteht die periodische Prüfung RR_ZERO_STOP Mal in Folge knapp nicht
    # (|Überschuss| <= RR_ZERO_TOL, Schwelle CHECK_SAFETY) bei M < need, nähert sich das LP der Grenze nur noch asymptotisch (fast entartet;
    # Anlass f10_c3 r.2.3.4.1 PR2: 4,8 h bei Überschuss -2e-5 ... +0); dann 'not_excluded' mit zero_stuck melden (die nächste
    # Runde bepreist neu, sonst teilt der Treiber).  Nur wenn gesetzt; nur Suche, Ausschluss weiter nur über true_check und
    # die exakte Prüfung
    zs_n = int(os.environ.get('RR_ZERO_STOP', '0')); zs_tol = float(os.environ.get('RR_ZERO_TOL', '5e-5')); zs = []
    while True:
        conv = False; stalled = False
        for s_ in strides:
            if stalled:
                break
            clean = 0; off = 0; hist = []
            while clean < s_ and it < maxit:
                ti = time.time()
                M = lp.solve()
                lp.update_age()
                if eps_split is not None and lp.status == 'Optimal' and M >= need - eps_split and not lp.binding():
                    return 'split', M, dict(it=it)
                # EARLY_OPEN (F/schranke, 03.10. 00:12): mehr Zeilen erhöhen M nur (Schnittebenen; ohne Löschen alter Zeilen), also ist
                # ein Knoten mit M >= need + EARLY_OPEN bei diesen Spalten sicher nicht ausschließbar: früh 'not_excluded' melden
                # (Lücke dann eine untere Schranke).  Nur wenn gesetzt; Ausschluss unberührt (true_check, exakte Prüfung)
                eo = float(os.environ.get('EARLY_OPEN', '0')) if EARLY_OPEN_ENABLED else 0.0
                if eo > 0 and it >= int(os.environ.get('EARLY_OPEN_IT', '10')) and lp.status == 'Optimal' and M >= need + eo \
                        and lp.nrows < purge_min:
                    if verbose:
                        print(f'  early open at it {it}: obj {M:.5f} >= need + {eo}', flush=True)
                    return 'not_excluded', M, dict(it=it, early_open=True)
                # ROUND_FLAT (F/schranke, 03.10. 08:50): Wurzelrunden ohne langen Schwanz.  Steigt M über ROUND_FLAT_IT Iterationen
                # um weniger als ROUND_FLAT und liegt M über need + ROUND_FLAT_MARGIN, früh 'not_excluded' melden (M ist dann eine
                # untere Schranke des konvergierten Werts; das Dual reicht für die nächste Bepreisung).  Nur wenn gesetzt;
                # Ausschluss unberührt (der braucht weiter Konvergenz bzw. true_check und die exakte Prüfung)
                rf = float(os.environ.get('ROUND_FLAT', '0'))
                rf_it = int(os.environ.get('ROUND_FLAT_IT', '15'))
                if rf > 0 and len(hist) > rf_it and lp.status == 'Optimal' and M >= need + float(os.environ.get('ROUND_FLAT_MARGIN', '0.005')) \
                        and hist[-1] - hist[-1 - rf_it] < rf:
                    if verbose:
                        print(f'  round flat at it {it}: obj {M:.5f} (+{hist[-1] - hist[-1 - rf_it]:.2e} in {rf_it} it)', flush=True)
                    return 'not_excluded', M, dict(it=it, round_flat=True)
                # NEAR_FLAT (F/schranke, 05.10. 16:10, Übernahme): M flach in der toten Zone [need - CHECK_BELOW, need +
                # ROUND_FLAT_MARGIN): dort prüft die Runde nicht (CHECK_BELOW) und endet nicht flach (ROUND_FLAT_MARGIN).  Messung 05.10.
                # (analysis/superhart2/deadzone_scan2.py, 48 h): s17 ~21 h, Mac ~10 h Iterationszeit nach dem ersten flachen Abschnitt
                # in der Zone (Runden bis NODE_MAXIT, z. B. f10_c3 r.0.4.3.2 PR2 > 6 h bei M = 5,0000...5,0013).  Ändert sich M über
                # NEAR_FLAT_IT Iterationen um weniger als NEAR_FLAT, 'not_excluded' mit near_flat melden (rulecg frischt dann auf oder
                # beendet die Runde).  Nur wenn gesetzt; nur Suche, Ausschluss weiter nur über true_check und die exakte Prüfung
                nfl = float(os.environ.get('NEAR_FLAT', '0'))
                nfl_it = int(os.environ.get('NEAR_FLAT_IT', '10'))
                if nfl > 0 and len(hist) > nfl_it and lp.status == 'Optimal' \
                        and need - float(os.environ.get('CHECK_BELOW', '0.02')) <= M < need + float(os.environ.get('ROUND_FLAT_MARGIN', '0.005')) \
                        and abs(hist[-1] - hist[-1 - nfl_it]) < nfl:
                    if verbose:
                        print(f'  near flat at it {it}: obj {M:.5f} (|dM| {abs(hist[-1] - hist[-1 - nfl_it]):.1e} in {nfl_it} it, tote Zone)', flush=True)
                    return 'not_excluded', M, dict(it=it, near_flat=True)
                # EARLY_MARGIN (F/schranke, 03.10. 00:10): liegt M schon deutlich unter need, die Robustheits-Marge (wie nach
                # der Konvergenz, s. unten) sofort setzen, damit die periodische Prüfung früher besteht; nur Suchphase,
                # ausgeschlossen wird weiterhin nur über true_check und die exakte Prüfung
                em = float(os.environ.get('EARLY_MARGIN', '0'))
                if em > 0 and it >= int(os.environ.get('EARLY_MARGIN_IT', '10')) and getattr(lp, 'nmargin', 0) == 0 and \
                        lp.status == 'Optimal' and M < need - em:
                    nclass0 = max(1.0, float(sum(cl['n'] for cl in lp.classes)))
                    lp.nmargin = 1
                    lp.set_margin(0.25 * (need - M) / nclass0)
                    if verbose:
                        print(f'  early margin -> {lp.margin:.5f} (it {it}, M {M:.5f})', flush=True)
                # CHECK_BELOW (F/schranke, 03.10. 22:58): periodische Float-Prüfung schon ab M < need - CHECK_BELOW (Standard
                # 0.02 wie bisher); die Prüfung verwirft billig (Achtel-Intervalle zuerst).  Ausschluss weiter nur über
                # true_check und die exakte Prüfung
                if it % check_every == check_every - 1 and M < need - float(os.environ.get('CHECK_BELOW', '0.02')):
                    ok, sp, mins = lp.true_check()
                    if verbose:
                        print(f'  check it {it}: surplus {sp:+.5f} mins {np.round(mins, 3)}', flush=True)
                    if zs_n > 0 and not ok:
                        zs.append(sp)
                        if len(zs) >= zs_n and all(abs(v) <= zs_tol for v in zs[-zs_n:]):   # nicht bestanden, |Überschuss| <= Tol
                            if verbose:
                                print(f'  Prüfung {zs_n}x knapp unter 0 (bis {min(zs[-zs_n:]):+.6f}) bei M {M:.5f}: Rundenende', flush=True)
                            return 'not_excluded', M, dict(it=it, zero_stuck=True, surplus=sp)
                    if ok:
                        # keep the best excluding weights; continue a little while the margin is thin
                        if best_ok is None or sp > best_ok[0]:
                            best_ok = (sp, lp.w.copy(), lp.G.copy(), M, mins, it)
                        if first_ok_it is None:
                            first_ok_it = it
                    if best_ok is not None and (best_ok[0] >= target_margin or it - first_ok_it >= extra_after):
                        sp_b, w_b, G_b, M_b, mins_b, it_b = best_ok
                        lp.w = w_b; lp.G = G_b
                        return 'excluded', M_b, dict(it=it, surplus=sp_b, mins=mins_b)
                W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
                cands = []
                if FAST_SEP and _tied_like(lp):
                    # fa-perf C: the same sweeps, evaluated interval-major (shared boxes); candidates are
                    # assembled in the original class-major order
                    gs = [1.0 if ci == 0 else lp.G[ci] for ci in range(len(lp.classes))]
                    specs = [(cl['boxes'][0], cl.get('ivs', lp.ivs)[off::s_], gs[ci] - 1e-7, 3) for ci, cl in enumerate(lp.classes)]
                    outs = _grouped_sweeps(lp, specs, W)
                    for ci in range(len(lp.classes)):
                        g = gs[ci]
                        for iv, out in zip(specs[ci][1], outs[ci]):
                            for v, p in out:
                                if v < g - 1e-7:
                                    cands.append((v - g, ci, p, iv['b']))
                else:
                  for ci, cl in enumerate(lp.classes):
                    g = 1.0 if ci == 0 else lp.G[ci]
                    for box in cl['boxes']:
                        for mirror in cl.get('mirrors', (False, True)):
                            for iv in cl.get('ivs', lp.ivs)[off::s_]:
                                for v, p in lp.sweep(iv, box, mirror, W, g - 1e-7, 3):
                                    if v < g - 1e-7:
                                        cands.append((v - g, ci, p, iv['b']))
                # per-class quota (relative violation), so that no class starves
                byc = {}
                for cd in cands:
                    byc.setdefault(cd[1], []).append(cd)
                quota = max(1, cap_rows // max(1, len(byc)))
                chosen = []
                rest = []
                for ci, lst in byc.items():
                    g = 1.0 if ci == 0 else max(abs(lp.G[ci]), 1e-3)
                    lst.sort(key=lambda t: t[0] / g)
                    chosen += lst[:quota]; rest += lst[quota:]
                rest.sort(key=lambda t: t[0])
                chosen += rest[:max(0, cap_rows - len(chosen))]
                if hasattr(lp, 'add_rows'):
                    lp.add_rows([(ci, p, b) for _, ci, p, b in chosen])
                else:
                    for _, ci, p, b in chosen:
                        lp.add_row(ci, p, b)
                # 04.10. 01:28: mit PURGE_SLACK nur in der gröbsten Schrittweite löschen.  In den Feinstufen gelöschte, fast
                # straffe Zeilen kehren als kleine Verletzungen wieder (Test f11_c2 r.2 PR11Q: Stillstand bei 1,3e-4, True-Check
                # bei M = 6,99884 < 7 gescheitert); ohne PURGE_SLACK wie bisher in allen Stufen
                fine_ok = s_ == strides[0] or 'PURGE_SLACK' not in os.environ
                npg = lp.purge_old(max_age=int(os.environ.get('PURGE_AGE', '15')), keep_min=purge_min) if purge_min and fine_ok else 0
                clean = clean + 1 if not cands else 0
                # stall: objective flat for stall_it iterations and only tiny violations left
                hist.append(M)
                maxviol = -min((cd[0] for cd in cands), default=0.0)
                if len(hist) > stall_it and hist[-1] - hist[-1 - stall_it] < 1e-6 * max(1.0, abs(M)) and maxviol < stall_viol:
                    # flat objective with only tiny violations: go on with the next (finer) stride;
                    # stop only when this happens at the finest stride
                    stalled = s_ == strides[-1]
                    if verbose:
                        print(f'  stalled at it {it} (stride {s_}): obj {M:.6f}, max violation {maxviol:.2e}', flush=True)
                    it += 1
                    break
                if verbose and (it % every == 0 or (s_ == 1 and clean == s_)):
                    print(f'  it {it} s{s_} {lp.status} obj={M:.5f} cost={float(lp.S.cost @ lp.w):.2f} rows={lp.nrows} viol={len(cands)} t={time.time()-ti:.1f}', flush=True)
                off = (off + 1) % s_; it += 1
                if t_budget and time.time() - t0 > t_budget:
                    return 'budget', M, dict(it=it)
                # RR_STOP_FILE (F/schranke, 03.10. 23:27): existiert die Datei, endet die Runde wie bei Budget (Zustand wird
                # gespeichert); zum Umsteuern laufender Ketten ohne Verlust der Runde
                sf = os.environ.get('RR_STOP_FILE')
                if sf and os.path.exists(sf):
                    print(f'  Stopp-Datei {sf} bei It. {it}: obj {M:.5f}', flush=True)
                    return 'budget', M, dict(it=it, stopped=True)
            if it >= maxit:
                return 'budget', M, dict(it=it)
        M = lp.solve()
        ok, sp, mins = lp.true_check()
        if ok and (best_ok is None or sp >= best_ok[0]):
            return 'excluded', M, dict(it=it, surplus=sp, mins=mins)
        if best_ok is not None:
            sp_b, w_b, G_b, M_b, mins_b, it_b = best_ok
            lp.w = w_b; lp.G = G_b
            return 'excluded', M_b, dict(it=it, surplus=sp_b, mins=mins_b)
        nclass = max(1.0, float(sum(cl['n'] for cl in lp.classes)))
        if M < need - 0.05 and getattr(lp, 'nmargin', 0) < 3:
            # the LP value excludes clearly, but the true minima of its (degenerate, central) solution
            # dip below the sampled class values: demand a uniform margin on all sampled rows
            lp.nmargin = getattr(lp, 'nmargin', 0) + 1
            lp.set_margin(0.25 * lp.nmargin * (need - M) / nclass)
            if verbose:
                print(f'  margin -> {lp.margin:.5f} (true surplus {sp:+.5f})', flush=True)
            continue
        if lp.binding() and nrelax < relax_max:
            nrelax += 1; lp.relax()
            if verbose:
                print(f'  relax cap -> {lp.cap} wmax -> {lp.wmax}', flush=True)
            continue
        return 'not_excluded', M, dict(it=it, surplus=sp, mins=mins, binding=lp.binding())
