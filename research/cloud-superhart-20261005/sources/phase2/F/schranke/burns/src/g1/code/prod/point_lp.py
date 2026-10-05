"""Fractional piercing LP with point sites only (numerical exploration).
min sum_sites w  s.t. every unit square in [0,L]^2 captures total weight >= 1.
Value M* = fractional packing number (numerical, sampled). M*<17 => (numerically)
17 squares cannot be packed at side L by this relaxation."""
import sys, time
import numpy as np
import highspy
from engine import charge_grid, captured_sites

def grid_sites(L, s, off=0.0, margin=0.0):
    c = L / 2
    n = int(np.ceil(c / s)) + 2
    vals = [c + (i + off) * s for i in range(-n, n + 1)]
    vals = [v for v in vals if margin < v < L - margin]
    pts = [(x, y) for x in vals for y in vals]
    return np.array(pts)

def orbit_ids(sites, L, digits=7):
    c = L / 2
    keys = {}
    ids = []
    for x, y in sites:
        a, b = abs(round(x - c, digits)), abs(round(y - c, digits))
        key = (min(a, b), max(a, b))
        if key not in keys:
            keys[key] = len(keys)
        ids.append(keys[key])
    return np.array(ids), len(keys)

class PointLP:
    def __init__(self, L, sites):
        self.L = L
        self.sites = sites
        self.oid, self.K = orbit_ids(sites, L)
        self.osize = np.bincount(self.oid, minlength=self.K).astype(float)
        self.rows = []  # list of count vectors (sparse dict)
        self.w = None

    def add_placement(self, p):
        cap = captured_sites(self.sites, p, half=0.5 - 1e-7)
        cnt = np.bincount(self.oid[cap], minlength=self.K)
        nz = np.nonzero(cnt)[0]
        self.rows.append((nz, cnt[nz].astype(float)))

    def solve(self):
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        K = self.K
        inf = highspy.kHighsInf
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K), self.osize)
        for nz, vals in self.rows:
            h.addRow(1.0, inf, len(nz), nz.astype(np.int32), vals)
        h.run()
        sol = h.getSolution()
        self.w = np.array(sol.col_value)
        self.duals = np.array(sol.row_dual)
        info = h.getInfo()
        return info.objective_function_value

    def site_weights(self):
        return self.w[self.oid]

    def find_violations(self, thetas, h=0.01, tol=1e-6, per_theta=3):
        sw = self.site_weights()
        found = []
        minval = np.inf
        minval_exact = [np.inf]
        for th in thetas:
            Q, legal, X, Y = charge_grid(sw, self.sites, self.L, th, h=h)
            Qm = np.where(legal, Q, np.inf)
            m = Qm.min()
            minval = min(minval, m)
            if m < 1 - tol:
                flat = np.argsort(Qm, axis=None)[:per_theta * 20]
                chosen = []
                for f in flat:
                    i, j = np.unravel_index(f, Qm.shape)
                    if Qm[i, j] >= 1 - tol:
                        break
                    p = (X[i, j], Y[i, j], th)
                    cap = captured_sites(self.sites, p, half=0.5 - 1e-7)
                    ex = sw[cap].sum()
                    minval_exact[0] = min(minval_exact[0], ex)
                    if ex < 1 - tol and all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.05 ** 2 for q in chosen):
                        chosen.append(p)
                    if len(chosen) >= per_theta:
                        break
                found.extend(chosen)
        self.min_exact = minval_exact[0]
        return found, minval

def run(L, s, off, nth=91, iters=30, h=0.01, verbose=True):
    sites = grid_sites(L, s, off)
    lp = PointLP(L, sites)
    rng = np.random.default_rng(0)
    # initial placements: random
    for _ in range(3000):
        th = rng.uniform(0, np.pi / 4)
        r = (np.cos(th) + np.sin(th)) / 2
        lp.add_placement((rng.uniform(r, L - r), rng.uniform(r, L - r), th))
    thetas = np.linspace(0, np.pi / 4, nth)
    val = None
    for it in range(iters):
        t0 = time.time()
        val = lp.solve()
        viol, mv = lp.find_violations(thetas, h=h)
        if verbose:
            print(f'it {it} LP={val:.5f} rows={len(lp.rows)} gridMin={mv:.5f} exMin={lp.min_exact:.5f} newviol={len(viol)} t={time.time()-t0:.1f}s', flush=True)
        if not viol:
            break
        for p in viol:
            lp.add_placement(p)
    # certified-ish ratio: M / min charge on grid
    return val, mv, lp

if __name__ == '__main__':
    L = float(sys.argv[1]); s = float(sys.argv[2]); off = float(sys.argv[3])
    val, mv, lp = run(L, s, off)
    print('RESULT L', L, 's', s, 'LP', val, 'min charge', mv, 'ratio M/min', val / mv)
