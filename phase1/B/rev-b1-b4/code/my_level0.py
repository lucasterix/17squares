"""rev-b1-b4: INDEPENDENT level-0 mechanism bound (rules R0 wall, R1 propagation with exact overlap correction,
R2 corner turn; b4 Definition 2.1), own code, own direction set (axes + exact face normals + optional uniform grid,
de-duplicated at 1e-6 deg; no group means), value-only max-plus iteration at fixed L and bisection on
G(L) = max_{k,i} [v_k,i(L) + w_i(d_k) + v_{-k},i(L) - L(|d1|+|d2|)] (decreasing in L; best bound = sup{L: G(L) >= 0}).
FLOAT.  Usage as module: best_bound(P, Ltrue, grid_deg) -> dict."""
import math
import numpy as np


def verts(P):
    V = np.zeros((len(P), 4, 2))
    for i, (x, y, t) in enumerate(P):
        c, s = math.cos(t), math.sin(t)
        for k, (ex, ey) in enumerate(((.5, .5), (-.5, .5), (-.5, -.5), (.5, -.5))):
            V[i, k] = (x + ex * c - ey * s, y + ex * s + ey * c)
    return V


def dirset(P, grid_deg=None, extra=()):
    base = [0.0, 90.0]
    for t in P[:, 2]:
        x = math.degrees(t) % 90.0
        base += [x, x + 90.0]
    if grid_deg:
        base += list(np.arange(0.0, 180.0, grid_deg))
    base += list(extra)
    uniq = []
    for x in sorted(v % 180.0 for v in base):
        if not any(min(abs(x - y), 180 - abs(x - y)) < 1e-6 for y in uniq):
            uniq.append(x)
    degs = np.array(uniq + [u + 180.0 for u in uniq])
    return degs


class Level0:
    def __init__(self, P, degs, tol=1e-7):
        P = np.asarray(P, float)
        self.P = P
        self.degs = degs
        K = len(degs); n = len(P)
        D = np.stack([np.cos(np.radians(degs)), np.sin(np.radians(degs))], 1)
        D[np.abs(D) < 1e-15] = 0.0
        self.D = D
        V = verts(P)
        pr = np.einsum('ikx,dx->dik', V, D)
        self.a = pr.min(2); self.b = pr.max(2); self.w = self.b - self.a
        self.m = np.minimum(0, D[:, 0]) + np.minimum(0, D[:, 1])
        self.wf = np.abs(D[:, 0]) + np.abs(D[:, 1])
        half = K // 2
        self.neg = np.array([(k + half) % K for k in range(K)])
        # propagation weights W[k, j, i] = w_j + min(0, a_i - b_j) if b_j <= a_i + tol else -inf
        gap = self.a[:, None, :] - self.b[:, :, None]          # [k, j, i] = a_i - b_j
        W = self.w[:, :, None] + np.minimum(0.0, gap)
        W[gap < -tol] = -np.inf
        idx = np.arange(n)
        W[:, idx, idx] = -np.inf
        self.W = W
        # corner-turn rules
        rk, r1, r2, ra, rb, rl = [], [], [], [], [], []
        for k in range(K):
            d = D[k]
            for k1 in range(K):
                for k2 in range(k1 + 1, K):
                    if k in (k1, k2):
                        continue
                    M = np.array([D[k1], D[k2]]).T
                    det = np.linalg.det(M)
                    if abs(det) < 1e-9:
                        continue
                    al, be = np.linalg.solve(M, d)
                    if al > 1e-12 and be > 1e-12:
                        rk.append(k); r1.append(k1); r2.append(k2); ra.append(al); rb.append(be)
                        rl.append(al * self.m[k1] + be * self.m[k2] - self.m[k])
        self.rk = np.array(rk); self.r1 = np.array(r1); self.r2 = np.array(r2)
        self.ra = np.array(ra); self.rb = np.array(rb); self.rl = np.array(rl)
        assert np.all(self.rl <= 1e-12), 'L-coefficient of a corner turn must be <= 0'

    def values(self, L, maxsweep=3000, eps=1e-13):
        K, n = self.a.shape
        v = np.zeros((K, n))
        for sweep in range(maxsweep):
            old = v.copy()
            v = np.maximum(v, np.max(v[:, :, None] + self.W, axis=1))
            cand = self.ra[:, None] * v[self.r1] + self.rb[:, None] * v[self.r2] + L * self.rl[:, None]
            np.maximum.at(v, self.rk, cand)
            if not np.all(np.isfinite(v)) or np.max(v) > 1e6:
                return None, -1          # divergent: G(L) = +inf (positive cycle at this L; impossible at a valid L)
            if np.max(v - old) < eps:
                return v, sweep
        return v, maxsweep

    def G(self, L):
        v, sw = self.values(L)
        if v is None:
            return float('inf'), sw
        tot = v + self.w + v[self.neg] - L * self.wf[:, None]
        return float(tot.max()), sw

    def best_bound(self, Lhi, Llo=None, it=45):
        g, sw = self.G(Lhi)
        if g >= 0:
            return Lhi, g  # tight (or invalid)
        lo = Llo if Llo is not None else 3.0
        assert self.G(lo)[0] >= 0
        hi = Lhi
        for _ in range(it):
            mid = 0.5 * (lo + hi)
            if self.G(mid)[0] >= 0:
                lo = mid
            else:
                hi = mid
        return lo, g
