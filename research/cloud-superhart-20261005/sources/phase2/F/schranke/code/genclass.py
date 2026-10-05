"""Feature generation for class-restricted problems (e.g. k<=5: >=12 near-axis squares +
m free squares).  Maximises class-0 mass subject to fixed counts of other classes.
Separation from the primal (row duals): coverage points, triangles.
"""
import sys, time, pickle
import numpy as np, highspy
from genopt import GenOpt, build_system
from anchor_lp import MaxGenLP

class ClassGen(GenOpt):
    def __init__(self, L, classes, with_lines=True):
        super().__init__(L, with_lines=with_lines)
        self.classes = classes
        self.rows_by_class = [[] for _ in classes]

    def run_lp(self, verbose=False, maxit=300):
        S = build_system(self.pool)
        lp = MaxGenLP(S, self.L, self.classes)
        self.lp = lp; self.S = S
        rng = self.rng
        if not any(self.rows_by_class):
            for ci, cl in enumerate(self.classes):
                for _ in range(200):
                    th = rng.choice(cl['thetas']); r = (np.cos(th) + np.sin(th)) / 2
                    self.rows_by_class[ci].append((rng.uniform(r, self.L - r), rng.uniform(r, self.L - r), th))
        self.row_list = []
        for ci, rows in enumerate(self.rows_by_class):
            for p in rows:
                lp.add_row(ci, p); self.row_list.append((ci, p))
        # cutting plane loop (record new rows)
        for it in range(maxit):
            M = lp.solve()
            W = {o: float(lp.w[o]) for o in range(lp.K) if lp.w[o] > 0}
            nviol = 0
            from anchor_lp import sweep_class
            for ci, cl in enumerate(self.classes):
                gci = lp.G[ci]
                for th in cl['thetas']:
                    r = 0.5 * (abs(np.cos(th)) + abs(np.sin(th)))
                    for v, p in sweep_class(S.fs, W, self.L, th, 0.4999, r, cl.get('box'), cl.get('forbid'), gci - 1e-7, 6):
                        if v < gci - 1e-7:
                            lp.add_row(ci, p); self.rows_by_class[ci].append(p); self.row_list.append((ci, p)); nviol += 1
            if verbose and it % 5 == 0:
                print(f'   it {it} M={M:.5f} G={np.round(lp.G,4)} rows={len(self.row_list)} viol={nviol}', flush=True)
            if nviol == 0:
                break
        # primal = duals of rows (first row of LP is the dummy? MaxGenLP has no normalisation row)
        sol = lp.h.getSolution()
        duals = np.abs(np.array(sol.row_dual))
        self.mu_rows = duals[-len(self.row_list):] if len(duals) >= len(self.row_list) else duals
        return M

    def support(self):
        mu = self.mu_rows
        idx = np.nonzero(mu > 1e-7)[0]
        P = np.array([self.row_list[i][1] for i in idx])
        return idx, mu[idx], P

if __name__ == '__main__':
    L = 4.675530093604551
    eps = float(sys.argv[1]); m = int(sys.argv[2]); rounds = int(sys.argv[3]); tag = sys.argv[4]
    th_axis = np.radians(np.linspace(0, eps, max(3, int(eps / 0.25) + 1)))
    th_free = np.linspace(0, np.pi / 4, 46)
    classes = [dict(n=17 - m, thetas=th_axis, box=None, forbid=None),
               dict(n=m, thetas=th_free, box=None, forbid=None)]
    g = ClassGen(L, classes)
    for r in range(rounds):
        t0 = time.time()
        M = g.run_lp()
        new, ntri, ncyc = g.separate()
        print(f'round {r}: max near-axis mass={M:.5f} (need {17-m}) orbits={len(g.pool.orbits)} rows={len(g.row_list)} new={new} pts={g.last_cov[1]} maxcov={g.last_cov[0]:.3f} tri={ntri} t={time.time()-t0:.1f}', flush=True)
        if new == 0 or M < 17 - m - 1e-6:
            break
    pickle.dump({'pool_xy': g.pool.xy, 'orbits': g.pool.orbits, 'w': g.lp.w, 'G': g.lp.G, 'M': M}, open(f'genclass_{tag}.pkl', 'wb'))
