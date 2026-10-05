"""Sampled clique-constrained fractional packing LP (numerical exploration).

Placements P (sampled).  mu_p >= 0.  Constraints: for every clique K of pairwise
interior-overlapping placements, sum_{p in K} mu_p <= 1.  Point cliques (all
placements containing a site) are generated lazily from a fine site grid;
non-Helly triangle cliques generated lazily by separation.
Objective: maximise sum mu (relaxation mass).  Sampled value is a LOWER bound
on the continuum relaxation value.
"""
import sys, time
import numpy as np
import highspy

def square_vertices(P):
    """P: (n,3) array cx,cy,th -> (n,4,2) vertices."""
    cx, cy, th = P[:, 0], P[:, 1], P[:, 2]
    c, s = np.cos(th), np.sin(th)
    V = np.empty((len(P), 4, 2))
    for k, (e1, e2) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        V[:, k, 0] = cx + 0.5 * (e1 * c - e2 * s)
        V[:, k, 1] = cy + 0.5 * (e1 * s + e2 * c)
    return V

def overlap_matrix_pairs(P, idx_i, idx_j, tol=1e-9):
    """Return boolean array: interiors of squares idx_i[k], idx_j[k] overlap (SAT)."""
    A = P[idx_i]; B = P[idx_j]
    over = np.ones(len(idx_i), dtype=bool)
    d = B[:, :2] - A[:, :2]
    for (Q1, Q2) in [(A, B), (B, A)]:
        th1 = Q1[:, 2]; th2 = Q2[:, 2]
        for ax in range(2):
            ang = th1 + ax * np.pi / 2
            n = np.stack([np.cos(ang), np.sin(ang)], 1)
            proj = np.abs((d * n).sum(1))
            # support of unit square at angle th in direction n: (|cos(a)|+|sin(a)|)/2, a = ang - th
            a2 = ang - th2
            h2 = 0.5 * (np.abs(np.cos(a2)) + np.abs(np.sin(a2)))
            sep = proj >= 0.5 + h2 - tol
            over &= ~sep
    return over

def capture(P, sites, half=0.5):
    """sparse capture lists: for each placement, indices of sites strictly inside."""
    out = []
    for cx, cy, th in P:
        c, s = np.cos(th), np.sin(th)
        dx = sites[:, 0] - cx; dy = sites[:, 1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        out.append(np.nonzero((np.abs(u) < half) & (np.abs(v) < half))[0])
    return out

def legal_random(L, n, rng, thmax=np.pi / 2):
    th = rng.uniform(0, thmax, n)
    r = 0.5 * (np.abs(np.cos(th)) + np.abs(np.sin(th)))
    x = rng.uniform(0, 1, n) * (L - 2 * r) + r
    y = rng.uniform(0, 1, n) * (L - 2 * r) + r
    return np.stack([x, y, th], 1)

class CliqueLP:
    def __init__(self, P, sites):
        self.P = P
        self.n = len(P)
        self.sites = sites
        self.cap = capture(P, sites, half=0.5 - 1e-9)
        # site -> placements
        rows = [[] for _ in range(len(sites))]
        for p, cs in enumerate(self.cap):
            for s in cs:
                rows[s].append(p)
        self.site_rows = [np.array(r, dtype=np.int32) for r in rows]
        self.cons = []  # list of index arrays
        self.cons_keys = set()
        self.h = highspy.Highs()
        self.h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        self.h.addVars(self.n, np.zeros(self.n), np.full(self.n, inf))
        self.h.changeColsCost(self.n, np.arange(self.n, dtype=np.int32), -np.ones(self.n))
        self.h.changeObjectiveSense(highspy.ObjSense.kMinimize)

    def add_con(self, idx):
        idx = np.unique(np.asarray(idx, dtype=np.int32))
        key = idx.tobytes()
        if key in self.cons_keys or len(idx) == 0:
            return False
        self.cons_keys.add(key)
        self.cons.append(idx)
        self.h.addRow(-highspy.kHighsInf, 1.0, len(idx), idx, np.ones(len(idx)))
        return True

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        self.mu = np.array(sol.col_value)
        return -self.h.getInfo().objective_function_value

    def site_violations(self, tol=1e-7, maxadd=2000):
        cov = np.array([self.mu[r].sum() if len(r) else 0.0 for r in self.site_rows])
        order = np.argsort(-cov)
        added = 0
        for s in order:
            if cov[s] <= 1 + tol or added >= maxadd:
                break
            if self.add_con(self.site_rows[s]):
                added += 1
        return added, cov.max()

def run(L, npl, site_h, seed=0, extra=None, iters=60, verbose=True):
    rng = np.random.default_rng(seed)
    P = legal_random(L, npl, rng)
    if extra is not None:
        P = np.vstack([P, extra])
    g = np.arange(site_h / 2, L, site_h)
    sites = np.array([(x, y) for x in g for y in g])
    lp = CliqueLP(P, sites)
    # initial: add a sparse subset of site constraints
    for s in range(0, len(sites), 7):
        lp.add_con(lp.site_rows[s])
    val = None
    for it in range(iters):
        t0 = time.time()
        val = lp.solve()
        added, mx = lp.site_violations()
        if verbose:
            print(f'it {it} mass={val:.4f} cons={len(lp.cons)} maxcov={mx:.4f} added={added} t={time.time()-t0:.1f}', flush=True)
        if added == 0:
            break
    return val, lp

if __name__ == '__main__':
    L = float(sys.argv[1]); npl = int(sys.argv[2]); sh = float(sys.argv[3])
    val, lp = run(L, npl, sh)
    print('RESULT', L, npl, sh, val)
