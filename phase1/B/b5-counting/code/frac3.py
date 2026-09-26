import numpy as np
from frac2 import FracLP2, D4, TRIV, inside, bbox_half, overlap
from vsep import vertex_separation

class FracLP3(FracLP2):
    def support_images(self, x, thr=1e-10):
        cx, cy, th, m = [], [], [], []
        g = len(self.G)
        for (px, py, pt), xv in zip(self.cols, x):
            if xv <= thr:
                continue
            for M in self.G:
                c = M @ np.array([px, py])
                det = round(np.linalg.det(M))
                t = pt if det > 0 else (-pt) % (np.pi / 2)
                cx.append(c[0]); cy.append(c[1]); th.append(t); m.append(xv / g)
        return np.array(cx), np.array(cy), np.array(th), np.array(m)

    def separate_points(self, x, tol=1e-6, maxnew=200, sep=0.004):
        cx, cy, th, m = self.support_images(x)
        # fixed squares: points inside them cannot be covered by free squares; ignore
        mx, pts = vertex_separation(cx, cy, th, m, self.L, fund=self.full, tol=tol)
        if not pts:
            return [], mx
        pts.sort(key=lambda t: -t[0])
        chosen, P = [], []
        for v, zx, zy in pts:
            p = np.array([zx, zy])
            if self.full:
                p = np.abs(p)
                if p[1] > p[0]:
                    p = p[::-1]
            if any(np.max(np.abs(p - q)) < sep for q in P):
                continue
            P.append(p)
            chosen.append({'type': 'pt', 'p': p, 'cap': 1.0})
            if len(chosen) >= maxnew:
                break
        return chosen, mx

    def run(self, iters=300, tol=1e-6, log_every=10, extra_sep=None, nrand=300000):
        for it in range(iters):
            obj, x, y = self.solve()
            newc = self.price(y, tol=tol, nrand=nrand)
            newr, mx = self.separate_points(x, tol=tol)
            extra = extra_sep(self, x, y) if extra_sep else []
            if self.verbose and (it % log_every == 0 or (not newc and not newr and not extra)):
                print(f"it {it} obj {obj:.5f} rows {len(self.rows)} cols {len(self.cols)} "
                      f"newc {len(newc)} newr {len(newr)} extra {len(extra)} maxcov {mx:.5f} minch {self.last_min_charge:.4f}", flush=True)
            if not newc and not newr and not extra:
                break
            if newc:
                P = np.array(newc)
                self.add_cols((P[:, 0], P[:, 1], P[:, 2]))
            self.add_rows(newr + extra)
        obj, x, y = self.solve()
        cx, cy, th, m = self.support_images(x)
        mx, _ = vertex_separation(cx, cy, th, m, self.L, fund=self.full)
        self.x, self.y, self.obj = x, y, obj
        return obj, obj / max(1.0, mx), mx

    def dual_check(self, y, nsamp=10_000_000, seed=5):
        pm = self.point_measure(y)
        rng = np.random.default_rng(seed)
        mn = 9e9
        for rep in range(max(1, nsamp // 1_000_000)):
            P = self.random_poses(1_000_000, rng)
            ch = self.exact_charge(pm, y, P)
            mn = min(mn, ch.min())
        return mn
