import numpy as np
from frac import FracLP, D4, TRIV, inside, bbox_half, overlap
from fastgeo import PointMeasure
from scipy.signal import fftconvolve

class FracLP2(FracLP):
    """exact pricing with numba kernel + raster candidates + random + local search"""
    def point_measure(self, y):
        px, py, pw = [], [], []
        g = len(self.G)
        for r, yv in zip(self.rows, y):
            if yv <= 1e-12 or r['type'] != 'pt':
                continue
            for M in self.G:
                q = M @ r['p']
                px.append(q[0]); py.append(q[1]); pw.append(yv / g)
        if not px:
            px, py, pw = [0.0], [0.0], [0.0]
        return PointMeasure(np.array(px), np.array(py), np.array(pw), self.L)

    def exact_charge(self, pm, y, P):
        ch = pm.charge(P[:, 0], P[:, 1], P[:, 2])
        for r, yv in zip(self.rows, y):
            if yv > 1e-12 and r['type'] != 'pt':
                ch += yv * self.row_coefs(r, (P[:, 0], P[:, 1], P[:, 2]))
        return ch

    def valid(self, P):
        hw = bbox_half(P[:, 2])
        lim = self.L / 2 - hw
        ok = (np.abs(P[:, 0]) <= lim) & (np.abs(P[:, 1]) <= lim)
        if self.full:
            ok &= (P[:, 0] >= 0) & (P[:, 1] >= 0) & (P[:, 2] >= 0) & (P[:, 2] <= np.pi / 4 + 1e-12)
        else:
            ok &= (P[:, 2] >= 0) & (P[:, 2] < np.pi / 2)
        for (fx, fy, ft) in self.fixed:
            ok &= ~overlap(P[:, 0], P[:, 1], P[:, 2], fx, fy, ft)
        return ok

    def random_poses(self, n, rng):
        tmax = np.pi / 4 if self.full else np.pi / 2
        th = rng.uniform(0, tmax, n)
        lim = self.L / 2 - bbox_half(th)
        if self.full:
            cx = rng.uniform(0, 1, n) * lim; cy = rng.uniform(0, 1, n) * lim
        else:
            cx = rng.uniform(-1, 1, n) * lim; cy = rng.uniform(-1, 1, n) * lim
        P = np.stack([cx, cy, th], 1)
        return P[self.valid(P)]

    def price(self, y, tol=1e-6, maxnew=150, cand_per_theta=25, nrand=40000, nloc=300, rng=None):
        rng = rng or np.random.default_rng(len(self.cols))
        pm = self.point_measure(y)
        W = self.dual_raster(y)
        C = []
        for th in self.thetas:
            Cth = fftconvolve(W, self.kernel(th), mode='same')
            m = self.feasible_center_mask(th)
            if not m.any():
                continue
            vals = np.where(m, Cth, np.inf)
            flat = np.argsort(vals, axis=None)[:cand_per_theta]
            ii, jj = np.unravel_index(flat, vals.shape)
            C.append(np.stack([self.xs[ii], self.xs[jj], np.full(len(ii), th)], 1))
        C.append(self.random_poses(nrand, rng))
        P = np.concatenate(C)
        ch = self.exact_charge(pm, y, P)
        order = np.argsort(ch)[:nloc]
        P, ch = P[order], ch[order]
        # local search
        for scale in (2.0, 0.5, 0.1):
            for rep in range(6):
                Q = P + rng.normal(size=P.shape) * np.array([scale * self.d, scale * self.d, np.deg2rad(0.5 * scale)])
                ok = self.valid(Q)
                cq = np.full(len(Q), np.inf)
                if ok.any():
                    cq[ok] = self.exact_charge(pm, y, Q[ok])
                better = cq < ch
                P[better] = Q[better]; ch[better] = cq[better]
        order = np.argsort(ch)
        out = []
        for k in order:
            if ch[k] >= 1 - tol:
                break
            p = P[k]
            if any((abs(p[0] - q[0]) < self.d and abs(p[1] - q[1]) < self.d and abs(p[2] - q[2]) < np.deg2rad(0.25)) for q in out):
                continue
            out.append(p)
            if len(out) >= maxnew:
                break
        self.last_min_charge = ch.min() if len(ch) else None
        return out
