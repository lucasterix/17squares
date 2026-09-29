"""Faster sampled clique LP: point cliques from support coverage on a fine site grid,
plus triangle (non-Helly) cliques among support placements.  Numerical only.

Supports restrictions: class constraints on groups of placements (e.g. angle
classes, 'no placement covers point x').
"""
import sys, time
import numpy as np
import highspy
from scipy.spatial import cKDTree
from clique_lp import overlap_matrix_pairs, legal_random

def contains(P, x, y, half=0.5):
    c, s = np.cos(P[:, 2]), np.sin(P[:, 2])
    dx = x - P[:, 0]; dy = y - P[:, 1]
    u = c * dx + s * dy; v = -s * dx + c * dy
    return (np.abs(u) < half) & (np.abs(v) < half)

class LP3:
    def __init__(self, P, maximize_mass=True):
        self.P = np.asarray(P, float)
        self.n = len(self.P)
        self.tree = cKDTree(self.P[:, :2])
        self.keys = set()
        self.ncons = 0
        h = highspy.Highs()
        h.setOptionValue('output_flag', False)
        inf = highspy.kHighsInf
        h.addVars(self.n, np.zeros(self.n), np.full(self.n, inf))
        h.changeColsCost(self.n, np.arange(self.n, dtype=np.int32), -np.ones(self.n))
        self.h = h
        self.mu = np.zeros(self.n)

    def add_row(self, idx, lo, hi):
        idx = np.unique(np.asarray(idx, dtype=np.int32))
        key = (idx.tobytes(), lo, hi)
        if key in self.keys or len(idx) == 0:
            return False
        self.keys.add(key)
        self.ncons += 1
        self.h.addRow(lo, hi, len(idx), idx, np.ones(len(idx)))
        return True

    def point_clique(self, x, y):
        J = np.array(self.tree.query_ball_point((x, y), np.sqrt(2) / 2 + 1e-12), dtype=np.int64)
        if len(J) == 0:
            return J
        return J[contains(self.P[J], x, y)]

    def solve(self):
        self.h.run()
        sol = self.h.getSolution()
        self.mu = np.array(sol.col_value)
        st = self.h.getModelStatus()
        return -self.h.getInfo().objective_function_value, st

    def separate_points(self, L, h=0.02, tol=1e-6, maxadd=400):
        S = np.nonzero(self.mu > 1e-9)[0]
        g = np.arange(h / 2, L, h)
        X, Y = np.meshgrid(g, g, indexing='ij')
        cov = np.zeros_like(X)
        for i in S:
            cx, cy, th = self.P[i]
            c, s = np.cos(th), np.sin(th)
            # bounding box of square
            r = 0.5 * (abs(c) + abs(s))
            i0 = max(0, int((cx - r) / h) - 1); i1 = min(len(g), int((cx + r) / h) + 2)
            j0 = max(0, int((cy - r) / h) - 1); j1 = min(len(g), int((cy + r) / h) + 2)
            dx = X[i0:i1, j0:j1] - cx; dy = Y[i0:i1, j0:j1] - cy
            u = c * dx + s * dy; v = -s * dx + c * dy
            cov[i0:i1, j0:j1] += self.mu[i] * ((np.abs(u) < 0.5) & (np.abs(v) < 0.5))
        order = np.argsort(-cov, axis=None)
        added = 0
        mx = cov.max()
        for f in order:
            a, b = np.unravel_index(f, cov.shape)
            if cov[a, b] <= 1 + tol or added >= maxadd:
                break
            if self.add_row(self.point_clique(X[a, b], Y[a, b]), -highspy.kHighsInf, 1.0):
                added += 1
        return added, mx

    def separate_triangles(self, tol=1e-6, maxadd=400):
        S = np.nonzero(self.mu > 1e-9)[0]
        if len(S) < 3:
            return 0, 0.0
        sub = cKDTree(self.P[S, :2])
        pairs = np.array(sorted(sub.query_pairs(np.sqrt(2) - 1e-12)), dtype=np.int64)
        if len(pairs) == 0:
            return 0, 0.0
        ov = overlap_matrix_pairs(self.P, S[pairs[:, 0]], S[pairs[:, 1]])
        E = pairs[ov]
        adj = {}
        for a, b in E:
            adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
        viol = []
        best = 0.0
        for a, b in E:
            common = adj[a] & adj[b]
            for c in common:
                if c > b:
                    w = self.mu[S[a]] + self.mu[S[b]] + self.mu[S[c]]
                    best = max(best, w)
                    if w > 1 + tol:
                        viol.append((w, (S[a], S[b], S[c])))
        viol.sort(key=lambda t: -t[0])
        added = 0
        for w, tri in viol[:maxadd]:
            cl = self.extend(list(tri))
            if self.add_row(cl, -highspy.kHighsInf, 1.0):
                added += 1
        return added, best

    def extend(self, cl):
        cand = None
        for v in cl:
            J = np.array(self.tree.query_ball_point(self.P[v, :2], np.sqrt(2) - 1e-12), dtype=np.int64)
            s = set(J.tolist())
            cand = s if cand is None else cand & s
        cand -= set(cl)
        cand = np.array(sorted(cand, key=lambda j: -self.mu[j]), dtype=np.int64)
        for j in cand:
            ok = overlap_matrix_pairs(self.P, np.full(len(cl), j), np.array(cl, dtype=np.int64))
            if ok.all():
                cl.append(int(j))
        return cl

def iterate(lp, L, iters=100, verbose=True, h=0.02):
    val = None
    for it in range(iters):
        t0 = time.time()
        val, st = lp.solve()
        a1, m1 = lp.separate_points(L, h=h)
        a2, m2 = (0, 0.0)
        if a1 == 0:
            a2, m2 = lp.separate_triangles()
        if verbose:
            print(f'it {it} mass={val:.4f} cons={lp.ncons} maxcov={m1:.3f} tri={m2:.3f} add={a1}+{a2} t={time.time()-t0:.1f}', flush=True)
        if a1 + a2 == 0:
            break
    return val

if __name__ == '__main__':
    L = float(sys.argv[1]); npl = int(sys.argv[2])
    rng = np.random.default_rng(1)
    P = legal_random(L, npl, rng)
    lp = LP3(P)
    g = np.arange(0.05, L, 0.1)
    for x in g:
        for y in g:
            lp.add_row(lp.point_clique(x, y), -highspy.kHighsInf, 1.0)
    val = iterate(lp, L)
    print('RESULT', L, npl, val)
