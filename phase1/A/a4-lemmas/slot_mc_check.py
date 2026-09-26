"""a4-lemmas: independent Monte Carlo falsification test of the SLOT producer (slot_bb.py / slot_step3b.py).
(1) 3e6 random poses (x,y,theta) of one unit square and, per sample, a random core perturbation of sup-size <= rho;
    exact (double) SAT feasibility against the 13 perturbed core squares and the container [0,U]; every feasible
    sample must lie in a kept cell of slot_bb (else the exclusion was unsound).
(2) random members of the equality family (u4,u13,s2, pose of 9 with rejection sampling) with the core at E1: the
    poses of 2,4,13 must lie in surviving cells of slot_step3b.
Written independently of slot_bb.py (own SAT routine, no Lipschitz bounds). Usage: python slot_mc_check.py rho cells.npz step3b_cells.npz"""
import numpy as np, sys
from e1 import SQ
rho = float(sys.argv[1]); K = np.load(sys.argv[2])["K"]; G = np.load(sys.argv[3])
import os
if os.environ.get("TAMPER"): K = K[::2]   # negative control: tampered certificate (every second kept cell removed)
U = float(SQ[14][0] + 0.5)
Z = np.array([[float(v) for v in sq] for sq in SQ])
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
E = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)/2
def verts(p):   # p (...,3) -> (...,4,2)
    c, s = np.cos(p[..., 2]), np.sin(p[..., 2])
    return np.stack([p[..., None, 0] + E[:, 0]*c[..., None] - E[:, 1]*s[..., None],
                     p[..., None, 1] + E[:, 0]*s[..., None] + E[:, 1]*c[..., None]], -1)
def sat_gap(p, q):   # max over 8 lines of min over 4 vertices (vectorised over leading dims)
    Vp, Vq = verts(p), verts(q); best = None
    for (a, Va, Vb) in ((p, Vp, Vq), (q, Vq, Vp)):
        for m in range(4):
            ang = a[..., 2] + m*np.pi/2; n = np.stack([np.cos(ang), np.sin(ang)], -1)
            g = ((Vb - a[..., None, :2]) * n[..., None, :]).sum(-1).min(-1) - 0.5
            best = g if best is None else np.maximum(best, g)
    return best
rng = np.random.default_rng(12345)
# ---- (1) single-square soundness ----
def in_cells(P, cells):
    """True where pose P (n,3) lies in some cell (theta taken mod pi/2 into [-pi/4,pi/4])"""
    th = ((P[:, 2] + np.pi/4) % (np.pi/2)) - np.pi/4
    h = 0.05; key = lambda x, y: (np.floor(x/h).astype(int), np.floor(y/h).astype(int))
    buckets = {}
    kx0, ky0 = key(cells[:, 0], cells[:, 2]); kx1, ky1 = key(cells[:, 1], cells[:, 3])
    for idx in range(len(cells)):
        for i in range(kx0[idx], kx1[idx] + 1):
            for j in range(ky0[idx], ky1[idx] + 1): buckets.setdefault((i, j), []).append(idx)
    out = np.zeros(len(P), bool); px, py = key(P[:, 0], P[:, 1])
    for n_ in range(len(P)):
        for idx in buckets.get((px[n_], py[n_]), []):
            c = cells[idx]
            if c[0] <= P[n_, 0] <= c[1] and c[2] <= P[n_, 1] <= c[3] and c[4] <= th[n_] <= c[5]: out[n_] = True; break
    return out
N = int(sys.argv[4]) if len(sys.argv) > 4 else 3_000_000; feas_all = []; B = 250_000
for b in range(N // B):
    P = np.stack([rng.uniform(0.5, U - 0.5, B), rng.uniform(0.5, U - 0.5, B), rng.uniform(-np.pi/4, np.pi/4, B)], 1)
    V = verts(P)
    ok = (V[..., 0].min(-1) >= 0) & (V[..., 1].min(-1) >= 0) & (V[..., 0].max(-1) <= U) & (V[..., 1].max(-1) <= U)
    for i in CORE:
        idx = np.nonzero(ok)[0]
        if len(idx) == 0: break
        Ci = Z[i][None].repeat(len(idx), 0) + rng.uniform(-rho, rho, (len(idx), 3))
        ok[idx] &= sat_gap(P[idx], Ci) >= 0
    feas_all.append(P[ok])
F = np.concatenate(feas_all)
inside = in_cells(F, K)
print("(1) samples %d, feasible %d, feasible outside kept cells: %d" % (N, len(F), (~inside).sum()))
# ---- (2) family members must survive step 3b ----
th = Z[8, 2]; uB = np.array([np.cos(th), np.sin(th)]); vB = np.array([-np.sin(th), np.cos(th)])
a8, a3 = Z[8, :2], Z[3, :2]; u4p = uB @ (Z[5, :2] - a8) - 1
nfam = 0; miss = {'2': 0, '4': 0, '13': 0}; tries = 0
g913 = 0.02405192645650294; cB = np.cos(th)
def family_member(u4, u13, s2, dx9=0.0, w9=0.0):
    X = Z.copy(); X[4, :2] = a8 - vB + u4*uB; X[13, :2] = a3 - vB + u13*uB; X[2, 0] = 0.5 + s2
    X[9] = np.array([1.5 + s2 + dx9, 0.5 + 0.5*(np.cos(w9) + abs(np.sin(w9))) - 0.5, w9]); return X
cands = []
for (u4, u13) in [(-0.08, -0.104), (u4p, u4p), (u4p, -0.1280519), (-0.1280519, -0.1280519), (u4p, -0.104)]:
    s2max = (g913 + (u13 + 0.104))/cB
    for s2 in (0.0, 0.5*s2max, s2max - 1e-9):
        cands.append((u4, u13, max(s2, 0.0), 0.0, 0.0))
for _ in range(3000):
    u4 = rng.uniform(-0.1280519, u4p); u13 = rng.uniform(-0.1280519, u4); s2max = (g913 + (u13 + 0.104))/cB
    s2 = rng.uniform(0, max(s2max, 0)); w9 = rng.uniform(-0.03, 0.03); cands.append((u4, u13, s2, rng.uniform(0, 0.02), w9))
for c in cands:
    tries += 1; X = family_member(*c)
    V9 = verts(X[9])
    if V9[:, 0].min() < 0 or V9[:, 1].min() < 0: continue
    if min(sat_gap(X[i], X[j]) for i in range(17) for j in range(i + 1, 17)) < -1e-12: continue
    nfam += 1
    for sq in ('2', '4', '13'):
        if not in_cells(X[int(sq)][None], G[sq])[0]: miss[sq] += 1
    if nfam >= 300: break
print("(2) family members sampled %d (tries %d); not inside surviving step-3b cells: %s" % (nfam, tries, miss))
ok = (~inside).sum() == 0 and sum(miss.values()) == 0
print("RESULT", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
