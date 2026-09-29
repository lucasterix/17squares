s=open('genopt.py').read()
old="""    def separate(self, max_new=150):
        idx, mu, P = self.support()
        G, E = self.conflict_graph(P)
        new = 0"""
new="""    def coverage_points(self, P, mu, h=0.01, tol=1e-4, max_pts=300):
        L = self.L
        g = np.arange(h / 2, L, h)
        X, Y = np.meshgrid(g, g, indexing='ij')
        cov = np.zeros_like(X)
        for (cx, cy, th), m in zip(P, mu):
            c, s = np.cos(th), np.sin(th)
            r = 0.5 * (abs(c) + abs(s))
            i0 = max(0, int((cx - r) / h) - 1); i1 = min(len(g), int((cx + r) / h) + 2)
            j0 = max(0, int((cy - r) / h) - 1); j1 = min(len(g), int((cy + r) / h) + 2)
            dx = X[i0:i1, j0:j1] - cx; dy = Y[i0:i1, j0:j1] - cy
            u = c * dx + s * dy; v = -s * dx + c * dy
            cov[i0:i1, j0:j1] += m * ((np.abs(u) < 0.4999) & (np.abs(v) < 0.4999))
        # restrict to fundamental domain x<=y<=L-x (D4)
        fd = (X <= Y + 1e-12) & (Y <= L - X + 1e-12)
        cand = np.argwhere(fd & (cov > 1 + tol))
        vals = cov[cand[:, 0], cand[:, 1]]
        order = np.argsort(-vals)
        chosen = []
        for o in order:
            i, j = cand[o]
            p = (X[i, j], Y[i, j])
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > 0.03 ** 2 for q in chosen):
                chosen.append(p)
            if len(chosen) >= max_pts:
                break
        return chosen, cov.max()

    def separate(self, max_new=150):
        idx, mu, P = self.support()
        pts, cmax = self.coverage_points(P, mu)
        npt = 0
        for (x, y) in pts:
            if self.pool.add_orbit('pt', [(x, y)], 1):
                npt += 1
        self.last_cov = (cmax, npt)
        G, E = self.conflict_graph(P)
        new = npt"""
assert s.count(old)==1; s=s.replace(old,new)
s=s.replace("""        print(f'round {r}: M*={M:.5f} orbits={len(g.pool.orbits)} sites={len(g.pool.xy)} rows={len(g.P)} newfeat={new} viol_tri={ntri} cycles={ncyc} t={time.time()-t0:.1f}', flush=True)""","""        print(f'round {r}: M*={M:.5f} orbits={len(g.pool.orbits)} sites={len(g.pool.xy)} rows={len(g.P)} newfeat={new} (points {g.last_cov[1]}, maxcov {g.last_cov[0]:.3f}) viol_tri={ntri} cycles={ncyc} t={time.time()-t0:.1f}', flush=True)""")
open('genopt.py','w').write(s)
print('ok')
