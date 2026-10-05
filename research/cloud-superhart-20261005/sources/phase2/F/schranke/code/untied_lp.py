"""UNTIED (non-D4-symmetric) charge LP for explicit class patterns (numerical).

Every site / rule image of Kleddamag's 4.66001 system gets its own weight.  Classes are
arbitrary (not D4-invariant): each class is a list of centre boxes (unit-square units, side L)
and covers ALL angles mod 90deg, realised as theta in [0,45] on the original feature system
and theta in [-45,0) via the mirror x -> L-x (mirrored sites, mirrored box).

Objective (MaxGenLP form): maximise class-0 mass given counts of classes 1..C-1.
"""
import numpy as np, highspy, time
from kopt import OrbitSystem, scaled_system
from sweep import sweep_multi, add_sentinel, legal_point_in_cell
from anchor_lp import box_lines


def untied_systems(L, keep=None):
    """keep: optional set of tied orbit indices whose images are untied (others dropped =
    weight 0, which is always valid for a charge system)."""
    osys, orbs = scaled_system(L)
    uorbs = []; parent = []; gidx = []
    tcount = 0
    for o, ob in enumerate(orbs):
        base_t = tcount
        if ob['kind'] == 'thr':
            tcount += len(ob['images'])
        if keep is not None and o not in keep:
            continue
        for j, im in enumerate(ob['images']):
            uorbs.append(dict(kind=ob['kind'], images=[im], k=ob['k'], coeffs=ob['coeffs'], masks=ob['masks'], budget=ob['budget']))
            parent.append(o)
            gidx.append(('pt', im[0]) if ob['kind'] == 'pt' else ('thr', base_t + j))
    xy = osys.xy
    S = OrbitSystem(xy, uorbs)
    xym = xy.copy(); xym[:, 0] = L - xym[:, 0]
    Sm = OrbitSystem(xym, uorbs)          # same rule/weight indexing, mirrored geometry
    S.gidx = gidx; S.ntrig = tcount; S.nsites = len(xy)
    return S, Sm, np.array(parent)


class UntiedClassLP:
    def __init__(self, S, Sm, L, classes, intervals):
        """classes: list of dict(n, boxes=[(x0,x1,y0,y1),...]); intervals: make_intervals over
        [0, >tan(pi/8)] (normalized) used for both mirror states."""
        self.S = S; self.Sm = Sm; self.L = L; self.classes = classes
        self.ivs = intervals
        for iv in self.ivs:
            iv['theta'] = 2 * np.arctan(float(iv['t'])); iv['b'] = float(iv['B']) / 2; iv['rf'] = float(iv['r'])
        for cl in classes:
            if 'ivs' in cl:
                for iv in cl['ivs']:
                    iv['theta'] = 2 * np.arctan(float(iv['t'])); iv['b'] = float(iv['B']) / 2; iv['rf'] = float(iv['r'])
        K = len(S.orbits); C = len(classes)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('solver', 'simplex'); h.setOptionValue('simplex_strategy', 1)
        import os as _os                 # HIGHS_OPTS (F/schranke, 04.10. 07:17): 'name=wert,name=wert' für Messungen
        for _kv in filter(None, _os.environ.get('HIGHS_OPTS', '').split(',')):
            _k, _v = _kv.split('=')
            h.setOptionValue(_k, int(_v) if _v.lstrip('-').isdigit() else (float(_v) if _v.replace('.', '', 1).isdigit() else _v))
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), S.cost)
        lo = np.array([1.0] + [-inf] * (C - 1)); hi = np.array([1.0] + [inf] * (C - 1))
        h.addVars(C, lo, hi)
        h.changeColsCost(C, np.arange(K, K + C, dtype=np.int32), np.array([0.0] + [-cl['n'] for cl in classes[1:]]))
        self.h = h; self.K = K; self.C = C; self.nrows = 0; self.placements = []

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
        self.mu = np.abs(np.array(self.h.getSolution().row_dual))
        return self.h.getInfo().objective_function_value

    def sweep(self, iv, box, mirror, W, thr, K=3):
        th = iv['theta']; b = iv['b']; r = iv['rf']; L = self.L
        sysx = self.Sm if mirror else self.S
        bx = box
        if mirror and box is not None:
            bx = (L - box[1], L - box[0], box[2], box[3])
        ll = box_lines(L, th, r, bx)
        if ll is None:
            return []
        lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
        u0, u1, v0, v1, w = sysx.fs.boxes(th, b, W)
        u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
        vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
        vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
        out = []
        for val, cell in zip(vals, cb):
            if val < 1e299:
                p = legal_point_in_cell(cell, th, L, r, box=bx)
                if p is not None:
                    x, y, t = p
                    out.append((val, (L - x, y, -t) if mirror else p))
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
                for box in cl['boxes']:
                    for mirror in cl.get('mirrors', (False, True)):
                        for iv in cl.get('ivs', self.ivs):
                            for v, p in self.sweep(iv, box, mirror, W, g - tol, K):
                                cm = min(cm, v)
                                if v < g - tol:
                                    self.add_row(ci, p, iv['b']); nviol += 1
                mins.append(cm)
            if verbose and (it % every == 0 or nviol == 0):
                print(f'  it {it} obj={M:.6f} G={np.round(self.G, 4)} mins={np.round(mins, 4)} rows={self.nrows} viol={nviol} t={time.time()-t0:.1f}', flush=True)
            if nviol == 0:
                return M
        return M


def _loop_strided(self, strides=(16, 4, 1), maxit=3000, verbose=True, K=3, tol=1e-7):
    """strided cutting planes (see interval_class_lp.IntervalClassLP.loop_strided)."""
    it = 0
    for s_ in strides:
        clean = 0; off = 0
        while clean < s_ and it < maxit:
            t0 = time.time()
            M = self.solve()
            W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
            nviol = 0
            for ci, cl in enumerate(self.classes):
                g = 1.0 if ci == 0 else self.G[ci]
                for box in cl['boxes']:
                    for mirror in cl.get('mirrors', (False, True)):
                        for iv in cl.get('ivs', self.ivs)[off::s_]:
                            for v, p in self.sweep(iv, box, mirror, W, g - tol, K):
                                if v < g - tol:
                                    self.add_row(ci, p, iv['b']); nviol += 1
            clean = clean + 1 if nviol == 0 else 0
            if verbose and (it % 10 == 0 or (s_ == 1 and clean == s_)):
                print(f'  it {it} stride {s_} off {off} obj={M:.6f} G={np.round(self.G, 4)} rows={self.nrows} viol={nviol} t={time.time()-t0:.1f}', flush=True)
            off = (off + 1) % s_; it += 1
    return self.solve()


UntiedClassLP.loop_strided = _loop_strided


# ---------------------------------------------------------------------------------
# Faster cutting-plane loop: capped row additions (most violated first) and purging of
# rows that have been non-binding for several consecutive solves.
def _solve_track(self):
    self.h.run()
    sol = self.h.getSolution()
    x = np.array(sol.col_value)
    self.w = np.maximum(x[:self.K], 0); self.G = x[self.K:]
    duals = np.abs(np.array(sol.row_dual))
    self.mu = duals
    if not hasattr(self, 'age'):
        self.age = []
    while len(self.age) < len(duals):
        self.age.append(0)
    rv = np.array(sol.row_value)
    for i in range(len(duals)):
        if duals[i] > 1e-10 or rv[i] < 1e-7:
            self.age[i] = 0
        else:
            self.age[i] += 1
    return self.h.getInfo().objective_function_value


def _purge(self, max_age=3, keep_min=None):
    keep_min = keep_min or 2 * self.K
    n = len(self.placements)
    if n <= keep_min:
        return 0
    idx = [i for i in range(n) if self.age[i] >= max_age]
    if not idx:
        return 0
    self.h.deleteRows(len(idx), np.array(idx, dtype=np.int32))
    s = set(idx)
    self.placements = [p for i, p in enumerate(self.placements) if i not in s]
    self.age = [a for i, a in enumerate(self.age) if i not in s]
    self.nrows = len(self.placements)
    return len(idx)


def _loop_fast(self, strides=(16, 4, 1), maxit=3000, verbose=True, K=3, tol=1e-7, cap=600, every=5):
    """strided cutting planes with capped additions and purging; returns final objective."""
    it = 0; M = None
    for s_ in strides:
        clean = 0; off = 0
        while clean < s_ and it < maxit:
            t0 = time.time()
            M = self.solve_track()
            W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
            cands = []
            for ci, cl in enumerate(self.classes):
                g = 1.0 if ci == 0 else self.G[ci]
                for box in cl['boxes']:
                    for mirror in cl.get('mirrors', (False, True)):
                        for iv in cl.get('ivs', self.ivs)[off::s_]:
                            for v, p in self.sweep(iv, box, mirror, W, g - tol, K):
                                if v < g - tol:
                                    cands.append((v - g, ci, p, iv['b']))
            cands.sort(key=lambda t: t[0])
            for _, ci, p, b in cands[:cap]:
                self.add_row(ci, p, b)
                self.age.append(0)
            npg = self.purge()
            clean = clean + 1 if not cands else 0
            if verbose and (it % every == 0 or (s_ == 1 and clean == s_)):
                print(f'  it {it} stride {s_} obj={M:.6f} rows={self.nrows} viol={len(cands)} purged={npg} t={time.time()-t0:.1f}', flush=True)
            off = (off + 1) % s_; it += 1
    return self.solve_track()


UntiedClassLP.solve_track = _solve_track
UntiedClassLP.purge = _purge
UntiedClassLP.loop_fast = _loop_fast


def _full_deficit(self, tol=1e-9):
    """one full pass (all intervals, both mirrors, all classes): per-class minimum charge of the
    current weights (float sweep); returns (list of minima, list of G targets)."""
    W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
    mins = []; gs = []
    for ci, cl in enumerate(self.classes):
        g = 1.0 if ci == 0 else self.G[ci]
        m = np.inf
        for box in cl['boxes']:
            for mirror in cl.get('mirrors', (False, True)):
                for iv in cl.get('ivs', self.ivs):
                    for v, p in self.sweep(iv, box, mirror, W, 1e300, 1):
                        m = min(m, v)
        mins.append(m); gs.append(g)
    return mins, gs


def _loop_fast_early(self, need, strides=(16, 4, 1), maxit=3000, verbose=True, K=3, tol=1e-7, cap=600, every=5,
                     check_every=15, safety=0.02):
    """loop_fast with an early exit: every check_every iterations, if the LP value is well
    below `need`, compute the true (float) class minima of the current weights on the full
    interval set; if sum_k n_k min_k > cost.w + safety (i.e. the current weights already
    exclude the profile), stop.  Returns (objective, excluded_early_flag)."""
    it = 0; M = None
    for s_ in strides:
        clean = 0; off = 0
        while clean < s_ and it < maxit:
            t0 = time.time()
            M = self.solve_track()
            if it % check_every == check_every - 1 and M < need - 0.1:
                mins, gs = self.full_deficit()
                Mw = float(self.S.cost @ self.w)
                tot = sum(cl['n'] * m for cl, m in zip(self.classes, mins))
                if verbose:
                    print(f'  early-check it {it}: sum n*min = {tot:.4f} vs cost {Mw:.4f}', flush=True)
                if tot > Mw + safety * Mw / max(1.0, sum(cl['n'] for cl in self.classes)):
                    return M, True
            W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
            cands = []
            for ci, cl in enumerate(self.classes):
                g = 1.0 if ci == 0 else self.G[ci]
                for box in cl['boxes']:
                    for mirror in cl.get('mirrors', (False, True)):
                        for iv in cl.get('ivs', self.ivs)[off::s_]:
                            for v, p in self.sweep(iv, box, mirror, W, g - tol, K):
                                if v < g - tol:
                                    cands.append((v - g, ci, p, iv['b']))
            cands.sort(key=lambda t: t[0])
            for _, ci, p, b in cands[:cap]:
                self.add_row(ci, p, b)
                self.age.append(0)
            npg = self.purge()
            clean = clean + 1 if not cands else 0
            if verbose and (it % every == 0 or (s_ == 1 and clean == s_)):
                print(f'  it {it} stride {s_} obj={M:.6f} rows={self.nrows} viol={len(cands)} purged={npg} t={time.time()-t0:.1f}', flush=True)
            off = (off + 1) % s_; it += 1
    return self.solve_track(), False


UntiedClassLP.full_deficit = _full_deficit
UntiedClassLP.loop_fast_early = _loop_fast_early
