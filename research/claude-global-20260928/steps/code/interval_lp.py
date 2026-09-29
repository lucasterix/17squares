"""Cutting-plane LP over exact per-interval sweeps, consistent with Kleddamag-style
interval certificates (core at rational midpoint half-angle t, core side B, centre
envelope r = A*min_endpoints(c+s)/2), in NORMALIZED units (parent side 1).

Classes: list of (count, list_of_intervals).  Maximise class-0 mass (count ignored)
subject to fixed counts of the other classes (dual form: min cost.w - sum n_c G_c).
"""
import numpy as np, highspy, time
from fractions import Fraction as F
from sweep import sweep_multi, add_sentinel, legal_point_in_cell, legal_lines

def trig(t):
    t = F(t)
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)

def make_intervals(t_lo, t_hi, width, A=F(1)):
    """half-angle tangent intervals [a,b] covering [t_lo,t_hi]; returns list of
    dict(a,b,t,B,r) with exact rationals (normalized, parent side A=1)."""
    out = []
    a = F(t_lo)
    width = F(width)
    t_hi = F(t_hi)
    while a < t_hi:
        b = min(a + width, t_hi)
        t = (a + b) / 2
        cc, ss = trig(t)
        g = []; f = []
        for u in (a, b):
            c0, s0 = trig(u)
            dot = cc * c0 + ss * s0; cross = abs(cc * s0 - ss * c0)
            assert dot > 0 and dot >= cross
            g.append(dot + cross); f.append(c0 + s0)
        gmax = max(g)
        # B slightly below A/gmax, rational with bounded denominator
        Bf = A / gmax
        B = F(int(Bf * 10**12) - 1, 10**12)
        assert A - B * gmax > 0
        r = A * min(f) / 2
        assert B * (cc + ss) / 2 <= r
        out.append(dict(a=a, b=b, t=t, B=B, r=r))
        a = b
    return out

class IntervalLP:
    def __init__(self, osys, L, classes):
        """classes: list of dict(n, intervals) ; class 0 maximised."""
        self.S = osys; self.L = L; self.classes = classes
        K = len(osys.orbits); C = len(classes)
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), osys.cost)
        lo = np.array([1.0] + [-inf] * (C - 1)); hi = np.array([1.0] + [inf] * (C - 1))
        h.addVars(C, lo, hi)
        costs = np.array([0.0] + [-cl['n'] for cl in classes[1:]])
        h.changeColsCost(C, np.arange(K, K + C, dtype=np.int32), costs)
        self.h = h; self.K = K; self.C = C; self.nrows = 0
        # float interval data
        for cl in classes:
            for iv in cl['intervals']:
                tt = float(iv['t'])
                iv['theta'] = 2 * np.arctan(tt)
                iv['b'] = float(iv['B']) / 2
                iv['rf'] = float(iv['r'])

    def add_row(self, ci, p, b):
        if not hasattr(self, 'placements'):
            self.placements = []
        self.placements.append((ci, p))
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

    def sweep_iv(self, iv, W, thr, K=6):
        th = iv['theta']; b = iv['b']; r = iv['rf']
        u0, u1, v0, v1, w = self.S.fs.boxes(th, b, W)
        lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(self.L, th, r)
        u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
        vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
        vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, 0.05)
        out = []
        for val, cell in zip(vals, cb):
            if val < 1e299:
                p = legal_point_in_cell(cell, th, self.L, r)
                if p is not None:
                    out.append((val, p))
        return out

    def loop(self, maxit=500, verbose=True, K=6, tol=1e-7):
        for it in range(maxit):
            t0 = time.time()
            M = self.solve()
            W = {o: float(self.w[o]) for o in range(self.K) if self.w[o] > 0}
            nviol = 0; mins = []
            for ci, cl in enumerate(self.classes):
                g = self.G[ci]; cm = np.inf
                for iv in cl['intervals']:
                    for v, p in self.sweep_iv(iv, W, g - tol, K):
                        cm = min(cm, v)
                        if v < g - tol:
                            self.add_row(ci, p, iv['b']); nviol += 1
                mins.append(cm)
            if verbose:
                print(f'  it {it} obj={M:.6f} G={np.round(self.G,6)} classmins={np.round(mins,6)} rows={self.nrows} viol={nviol} t={time.time()-t0:.1f}', flush=True)
            if nviol == 0:
                return M
        return M

    def class_mins(self, W):
        res = []
        for ci, cl in enumerate(self.classes):
            cm = np.inf
            for iv in cl['intervals']:
                for v, p in self.sweep_iv(iv, W, 1e300, 1):
                    cm = min(cm, v)
            res.append(cm)
        return res
