"""Dual charge optimizer (Kleddamag-style features), numerical exploration.

Features (all budget 1):
  'pt'  : single site captured
  'tri' : at least 2 of 3 sites captured
Charge F(p) = sum_f w_f * [p fires f].  D4-invariant weights (orbits).
LP: min sum_f w_f * nimg_f  s.t.  F(p) >= 1 for critical placements p.
Critical placements from charge-map search over theta grid (Moebius box expansion).
"""
import time
import numpy as np
import highspy
from scipy.spatial import cKDTree

def d4_maps(L):
    c = L / 2.0
    def mk(f):
        return lambda x, y: tuple(np.array(f(x - c, y - c)) + c)
    fs = [lambda X, Y: (X, Y), lambda X, Y: (-X, Y), lambda X, Y: (X, -Y), lambda X, Y: (-X, -Y),
          lambda X, Y: (Y, X), lambda X, Y: (-Y, X), lambda X, Y: (Y, -X), lambda X, Y: (-Y, -X)]
    return [mk(f) for f in fs]

class SiteSet:
    def __init__(self, pts, L, tol=1e-9):
        """pts: candidate points (will be closed under D4)."""
        self.L = L
        maps = d4_maps(L)
        allp = []
        for x, y in pts:
            for m in maps:
                allp.append(m(x, y))
        allp = np.array(allp)
        # dedupe
        key = np.round(allp / tol).astype(np.int64)
        _, idx = np.unique(key, axis=0, return_index=True)
        self.xy = allp[np.sort(idx)]
        self.tree = cKDTree(self.xy)
        self.maps = maps

    def index(self, x, y, tol=1e-7):
        d, i = self.tree.query((x, y))
        assert d < tol, (x, y, d)
        return int(i)

    def orbit_of_tuple(self, tup):
        """images of a site tuple under D4, deduped as frozensets."""
        imgs = set()
        for m in self.maps:
            im = frozenset(self.index(*m(*self.xy[s])) for s in tup)
            imgs.add(im)
        return [tuple(sorted(im)) for im in imgs]

class Feature:
    __slots__ = ('kind', 'images', 'thr')
    def __init__(self, kind, images, thr):
        self.kind = kind; self.images = images; self.thr = thr

def rot_coords(xy, th):
    c, s = np.cos(th), np.sin(th)
    return c * xy[:, 0] + s * xy[:, 1], -s * xy[:, 0] + c * xy[:, 1]

class ChargeModel:
    def __init__(self, L, sites):
        self.L = L
        self.S = sites
        self.feats = []
        self.fkeys = set()
        self.w = np.zeros(0)

    def add_feature(self, kind, tup):
        imgs = self.S.orbit_of_tuple(tup)
        key = (kind, min(imgs))
        if key in self.fkeys:
            return False
        self.fkeys.add(key)
        thr = 1 if kind == 'pt' else 2
        self.feats.append(Feature(kind, imgs, thr))
        return True

    # ---- exact evaluation at placements ----
    def captured(self, p, half=0.5 - 1e-12):
        cx, cy, th = p
        c, s = np.cos(th), np.sin(th)
        J = self.S.tree.query_ball_point((cx, cy), np.sqrt(2) / 2 + 1e-9)
        if not J:
            return set()
        J = np.array(J)
        dx = self.S.xy[J, 0] - cx; dy = self.S.xy[J, 1] - cy
        u = c * dx + s * dy; v = -s * dx + c * dy
        return set(J[(np.abs(u) < half) & (np.abs(v) < half)].tolist())

    def fire_counts(self, p):
        cap = self.captured(p)
        cnt = np.zeros(len(self.feats))
        for k, f in enumerate(self.feats):
            n = 0
            for im in f.images:
                if sum(1 for s in im if s in cap) >= f.thr:
                    n += 1
            cnt[k] = n
        return cnt

    def charge(self, p):
        return float(self.fire_counts(p) @ self.w)

    # ---- charge map for fixed theta ----
    def boxes(self, th):
        """signed boxes in rotated centre coords: list of (u0,u1,v0,v1,weight)."""
        u, v = rot_coords(self.S.xy, th)
        B = []
        for k, f in enumerate(self.feats):
            wk = self.w[k]
            if wk <= 1e-12:
                continue
            for im in f.images:
                if f.kind == 'pt':
                    s = im[0]
                    B.append((u[s] - .5, u[s] + .5, v[s] - .5, v[s] + .5, wk))
                else:
                    a, b, c = im
                    for (x1, x2, sg) in [((a, b), None, 1), ((a, c), None, 1), ((b, c), None, 1), ((a, b, c), None, -2)]:
                        idx = list(x1)
                        u0 = max(u[i] for i in idx) - .5; u1 = min(u[i] for i in idx) + .5
                        v0 = max(v[i] for i in idx) - .5; v1 = min(v[i] for i in idx) + .5
                        if u0 < u1 and v0 < v1:
                            B.append((u0, u1, v0, v1, sg * wk))
        return np.array(B) if B else np.zeros((0, 5))

    def charge_map(self, th, h=0.01):
        L = self.L
        B = self.boxes(th)
        c, s = np.cos(th), np.sin(th)
        corners = np.array([[0, 0], [L, 0], [0, L], [L, L]], float)
        cu, cv = rot_coords(corners, th)
        umin, vmin = cu.min(), cv.min()
        nu = int(np.ceil((cu.max() - umin) / h)) + 2
        nv = int(np.ceil((cv.max() - vmin) / h)) + 2
        D = np.zeros((nu + 1, nv + 1))
        if len(B):
            # cell centres at umin+(i+0.5)h ; box covers centres with u0 < uc < u1
            i0 = np.clip(np.floor((B[:, 0] - umin) / h - 0.5).astype(int) + 1, 0, nu)
            i1 = np.clip(np.ceil((B[:, 1] - umin) / h - 0.5).astype(int), 0, nu)
            j0 = np.clip(np.floor((B[:, 2] - vmin) / h - 0.5).astype(int) + 1, 0, nv)
            j1 = np.clip(np.ceil((B[:, 3] - vmin) / h - 0.5).astype(int), 0, nv)
            wv = B[:, 4]
            np.add.at(D, (i0, j0), wv)
            np.add.at(D, (i1, j0), -wv)
            np.add.at(D, (i0, j1), -wv)
            np.add.at(D, (i1, j1), wv)
        Q = D.cumsum(0).cumsum(1)[:nu, :nv]
        ii = np.arange(nu); jj = np.arange(nv)
        CU, CV = np.meshgrid(umin + (ii + 0.5) * h, vmin + (jj + 0.5) * h, indexing='ij')
        X = c * CU - s * CV; Y = s * CU + c * CV
        r = 0.5 * (abs(c) + abs(s))
        legal = (X >= r) & (X <= L - r) & (Y >= r) & (Y <= L - r)
        return Q, legal, X, Y

    def search_min(self, thetas, h=0.01, per_theta=4, tol=1e-6, sep=0.05):
        cands = []
        gmin = np.inf
        for th in thetas:
            Q, legal, X, Y = self.charge_map(th, h)
            Qm = np.where(legal, Q, np.inf)
            order = np.argsort(Qm, axis=None)[:200]
            chosen = []
            for f in order:
                i, j = np.unravel_index(f, Qm.shape)
                val = Qm[i, j]
                gmin = min(gmin, val)
                if val >= 1 - tol and chosen:
                    break
                p = (X[i, j], Y[i, j], th)
                if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > sep ** 2 for q in chosen):
                    chosen.append(p)
                if len(chosen) >= per_theta:
                    break
            cands.extend(chosen)
        return cands, gmin

class DualLP:
    def __init__(self, model):
        self.m = model
        self.rows = []   # (placement, fire count vector (dense over current feats))
        self.P = []

    def add_placement(self, p):
        self.P.append(p)

    def solve(self):
        m = self.m
        K = len(m.feats)
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        cost = np.array([len(f.images) for f in m.feats], float)
        h.addVars(K, np.zeros(K), np.full(K, inf))
        h.changeColsCost(K, np.arange(K, dtype=np.int32), cost)
        self.F = []
        for p in self.P:
            fc = m.fire_counts(p)
            self.F.append(fc)
            nz = np.nonzero(fc)[0]
            h.addRow(1.0, inf, len(nz), nz.astype(np.int32), fc[nz])
        h.run()
        sol = h.getSolution()
        m.w = np.array(sol.col_value)
        self.mu = np.array(sol.row_dual)
        return h.getInfo().objective_function_value
