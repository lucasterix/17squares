"""p2-s12a-strut4: FLOAT exploration model (own code).

Relaxed per-configuration model around square 4's slot:
  core squares in CORE_S move independently in their delta-boxes (|dx|,|dy|,|dth| <= delta; NO core-core constraints),
  non-core squares in NC_S are free; every pair (noncore, core) and (noncore, noncore) must be interior-disjoint
  (vertex form of SAT with a chosen separating line, re-selected in rounds); non-core squares inside [0, LMAX]^2.
Quantities (local_e1_v2.tex, Sec. strut):  H=8, S=4, K=16, P=P_{16,1}, n=-v_8, phi=th4-th8 (rep. in (-pi/4,pi/4]),
  h = n.(P-a8), beta = u_4.(P-a4), slack = 1/2-|beta|-tan(|phi|/2).
Status of everything computed here: FLOAT.
"""
import json
import numpy as np
from scipy.optimize import minimize

E1_PATH = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
_d = json.load(open(E1_PATH))
E1 = np.zeros((17, 3))
for s in _d["squares"]:
    x, y, c, sn = s["float"]
    E1[s["i"]] = [x, y, np.arctan2(sn, c)]
U = 4.675530093604551
EPS = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], dtype=float) / 2.0
N0 = np.array([(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)])
J = np.array([[0.0, -1.0], [1.0, 0.0]])


def rot(th):
    c, s = np.cos(th), np.sin(th)
    return np.array([[c, -s], [s, c]])


def verts(p):
    return p[:2] + EPS @ rot(p[2]).T


def angrep(a, ref):
    """representative of a (mod pi/2) closest to ref, returned as a - ref in (-pi/4, pi/4]."""
    return (a - ref + np.pi / 4) % (np.pi / 2) - np.pi / 4


def G_line(po, m, pq):
    n = rot(po[2]) @ N0[m]
    ph = pq[2] - po[2]
    return n @ (pq[:2] - po[:2]) - 0.5 - 0.5 * (abs(np.cos(ph)) + abs(np.sin(ph)))


def pair_G(pi, pj):
    best = -1e9
    arg = None
    for (o, q, po, pq) in ((0, 1, pi, pj), (1, 0, pj, pi)):
        for m in range(4):
            g = G_line(po, m, pq)
            if g > best:
                best, arg = g, (o, m)
    return best, arg


def strut_quant(X):
    """X: dict idx->pose. returns h, beta, phi, slack, f"""
    p8, p4, p16 = X[8], X[4], X[16]
    th8 = p8[2]
    n = -np.array([-np.sin(th8), np.cos(th8)])
    t = np.array([np.cos(th8), np.sin(th8)])
    P = verts(p16)[1]
    h = n @ (P - p8[:2])
    f = t @ (P - p8[:2])
    phi = angrep(p4[2], th8)
    th4 = th8 + phi
    u4 = np.array([np.cos(th4), np.sin(th4)])
    beta = u4 @ (P - p4[:2])
    return h, beta, phi, 0.5 - abs(beta) - np.tan(abs(phi) / 2), f


class Model:
    def __init__(self, core_s, nc_s, delta, lmax=U + 1e-3, near=2.3, fixed=None):
        self.core = list(core_s)
        self.nc = list(nc_s)
        self.delta = delta
        self.lmax = lmax
        self.fixed = fixed or {}      # idx -> pose for squares held fixed (not variables)
        self.sq = self.core + self.nc
        self.idx = {s: k for k, s in enumerate(self.sq)}
        self.nv = 3 * len(self.sq)
        pairs = []
        for a in range(len(self.sq)):
            for b in range(a + 1, len(self.sq)):
                i, j = self.sq[a], self.sq[b]
                if i in self.core and j in self.core:
                    continue
                if np.linalg.norm(E1[i, :2] - E1[j, :2]) > near:
                    continue
                pairs.append((i, j))
        self.pairs = pairs
        lo, hi = [], []
        for s in self.sq:
            if s in self.core:
                lo += list(E1[s] - delta); hi += list(E1[s] + delta)
            else:
                lo += [0.5, 0.5, E1[s, 2] - np.pi / 4]; hi += [lmax - 0.5, lmax - 0.5, E1[s, 2] + np.pi / 4]
        self.bounds = list(zip(lo, hi))

    def X(self, v):
        return {s: v[3 * k:3 * k + 3] for k, s in enumerate(self.sq)}

    def select(self, v, rng=None, slack=0.0):
        X = self.X(v)
        rows = []
        for (i, j) in self.pairs:
            cands = []
            for (o, q) in ((i, j), (j, i)):
                for m in range(4):
                    cands.append((G_line(X[o], m, X[q]), o, m, q))
            cands.sort(reverse=True)
            if rng is not None and slack > 0:
                pool = [c for c in cands if c[0] >= cands[0][0] - slack]
                c = pool[rng.integers(len(pool))]
            else:
                c = cands[0]
            for k in range(4):
                rows.append((self.idx[c[1]], c[2], self.idx[c[3]], k))
        return np.array(rows, dtype=int)

    def cons(self, v, rows):
        P = v.reshape(-1, 3)
        o, m, q, k = rows.T
        tho, thq = P[o, 2], P[q, 2]
        co, so = np.cos(tho), np.sin(tho)
        n = np.stack([co * N0[m, 0] - so * N0[m, 1], so * N0[m, 0] + co * N0[m, 1]], 1)
        cq, sq = np.cos(thq), np.sin(thq)
        r = EPS[k]
        Rr = np.stack([cq * r[:, 0] - sq * r[:, 1], sq * r[:, 0] + cq * r[:, 1]], 1)
        Pv = P[q, :2] + Rr
        c1 = np.einsum('ij,ij->i', n, Pv - P[o, :2]) - 0.5
        # walls for noncore squares
        c2 = []
        for s in self.nc:
            V = verts(P[self.idx[s]])
            c2 += list(V.ravel()) + list((self.lmax - V).ravel())
        return np.concatenate([c1, np.array(c2)])

    def jac(self, v, rows):
        P = v.reshape(-1, 3)
        o, m, q, k = rows.T
        nr = len(rows)
        tho, thq = P[o, 2], P[q, 2]
        co, so = np.cos(tho), np.sin(tho)
        n = np.stack([co * N0[m, 0] - so * N0[m, 1], so * N0[m, 0] + co * N0[m, 1]], 1)
        cq, sq = np.cos(thq), np.sin(thq)
        r = EPS[k]
        Rr = np.stack([cq * r[:, 0] - sq * r[:, 1], sq * r[:, 0] + cq * r[:, 1]], 1)
        Pv = P[q, :2] + Rr
        Jn = np.stack([-n[:, 1], n[:, 0]], 1)
        JRr = np.stack([-Rr[:, 1], Rr[:, 0]], 1)
        Jm = np.zeros((nr, self.nv))
        idx = np.arange(nr)
        np.add.at(Jm, (idx, 3 * q), n[:, 0]); np.add.at(Jm, (idx, 3 * q + 1), n[:, 1])
        np.add.at(Jm, (idx, 3 * o), -n[:, 0]); np.add.at(Jm, (idx, 3 * o + 1), -n[:, 1])
        np.add.at(Jm, (idx, 3 * q + 2), np.einsum('ij,ij->i', n, JRr))
        np.add.at(Jm, (idx, 3 * o + 2), np.einsum('ij,ij->i', Jn, Pv - P[o, :2]))
        W = []
        for s in self.nc:
            kk = self.idx[s]
            th = P[kk, 2]
            R = rot(th)
            dR = np.array([[-np.sin(th), -np.cos(th)], [np.cos(th), -np.sin(th)]])
            dV = EPS @ dR.T
            for sign in (1.0, -1.0):
                for vtx in range(4):
                    for comp in range(2):
                        row = np.zeros(self.nv)
                        row[3 * kk + comp] = sign
                        row[3 * kk + 2] = sign * dV[vtx, comp]
                        W.append(row)
        # order must match cons: V.ravel() gives (vtx, comp) order; then (lmax-V).ravel()
        return np.vstack([Jm, np.array(W)])

    def check(self, v, tol=1e-9):
        X = self.X(v)
        worst = 1e9
        for (i, j) in self.pairs:
            g, _ = pair_G(X[i], X[j])
            worst = min(worst, g)
        ww = 1e9
        for s in self.nc:
            V = verts(X[s])
            ww = min(ww, V.min(), (self.lmax - V).min())
        cb = max(0.0, max(max(l - x, x - h) for x, (l, h) in zip(v, self.bounds)))
        return worst >= -tol and ww >= -tol and cb <= 1e-12, worst, ww

    def start(self, rng, jit=0.02):
        v = []
        for s in self.sq:
            if s in self.core:
                v += list(E1[s] + rng.uniform(-self.delta, self.delta, 3))
            else:
                v += list(E1[s] + np.r_[rng.uniform(-jit, jit, 2), rng.uniform(-0.02, 0.02)])
        return np.array(v)

    def solve(self, v0, obj, objgrad=None, extra=(), rounds=4, rng=None, slack=0.0):
        v = v0.copy()
        res = None
        for rd in range(rounds):
            rows = self.select(v, rng if rd == 0 else None, slack)
            cons = [{"type": "ineq", "fun": lambda w, rows=rows: self.cons(w, rows),
                     "jac": lambda w, rows=rows: self.jac(w, rows)}]
            cons += list(extra)
            res = minimize(obj, v, jac=objgrad, bounds=self.bounds, constraints=cons, method="SLSQP",
                           options={"maxiter": 400, "ftol": 1e-12})
            v = res.x
        return v, res
