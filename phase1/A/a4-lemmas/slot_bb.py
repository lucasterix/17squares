"""a4-lemmas SLOT step 1+2 (single-square exclusion B&B + capacity), FLOAT with rigorous-by-construction
first-order bounds (mean value theorem with sup of partial derivatives); float rounding NOT controlled
(margins ~1e-9 added).  Core squares C13 perturbed by rho (centres and angles), container [0, U+dL].
Cells (x,y,theta), theta in [-pi/4, pi/4].  A cell is EXCLUDED if some vertex is certainly outside the container or
some core square certainly overlaps (all 8 SAT lines certainly fail); FREE-certain cells are kept without refinement;
undecided cells are refined to the leaf size and kept.  Output: kept cells, split into the 4-region (x>2.5 & y>1.35)
and the pocket (rest); diameter of 4-region centre set; 4-clique test on the pocket centre cover.
Usage: python slot_bb.py rho leaf"""
import numpy as np, sys, json, time
from geom import Z0, U
rho = float(sys.argv[1]) if len(sys.argv) > 1 else 0.002
leaf = float(sys.argv[2]) if len(sys.argv) > 2 else 0.005
dL = 1e-4; L = U + dL; MARG = 1e-9
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
import os
if os.environ.get("DROP_CORE"): CORE = [i for i in CORE if i != int(os.environ["DROP_CORE"])]  # negative control
W = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float) / 2
S2 = np.sqrt(2)
cores = []
OBS = [(i, 0.0, 0.0, 0.0, rho) for i in CORE]
for tok in filter(None, os.environ.get("EXTRA", "").split(",")):
    i, dx, dy, dth, rad = tok.split(":"); OBS.append((int(i), float(dx), float(dy), float(dth), float(rad)))
for (i, dx, dy, dth, rr) in OBS:
    cx, cy, ca = Z0[3*i] + dx, Z0[3*i+1] + dy, Z0[3*i+2] + dth
    R = np.array([[np.cos(ca), -np.sin(ca)], [np.sin(ca), np.cos(ca)]])
    V = np.array([cx, cy]) + W @ R.T
    Nm = np.array([[np.cos(ca + m*np.pi/2), np.sin(ca + m*np.pi/2)] for m in range(4)])
    cores.append((np.array([cx, cy]), V, Nm, rr))
def classify(xc, yc, tc, hx, hy, ht):
    n = len(xc); excl = np.zeros(n, bool); free = np.ones(n, bool)
    c, s = np.cos(tc), np.sin(tc)
    # Q vertices at centre pose: (n,4,2)
    QV = np.stack([xc[:, None] + W[:, 0]*c[:, None] - W[:, 1]*s[:, None], yc[:, None] + W[:, 0]*s[:, None] + W[:, 1]*c[:, None]], -1)
    dv = hx[:, None] + (S2/2)*ht[:, None]    # vertex coordinate uncertainty (x); same for y with hy
    dvy = hy[:, None] + (S2/2)*ht[:, None]
    # container
    lo_x = QV[..., 0] - dv; hi_x = QV[..., 0] + dv; lo_y = QV[..., 1] - dvy; hi_y = QV[..., 1] + dvy
    excl |= ((hi_x < -MARG) | (lo_x > L + MARG) | (hi_y < -MARG) | (lo_y > L + MARG)).any(-1)
    free &= ((lo_x >= MARG) & (hi_x <= L - MARG) & (lo_y >= MARG) & (hi_y <= L - MARG)).all(-1)
    rc = np.hypot(hx, hy)
    QN = np.stack([np.stack([np.cos(tc + m*np.pi/2), np.sin(tc + m*np.pi/2)], -1) for m in range(4)], 1)  # (n,4,2)
    for (aC, VC, NC, rho) in cores:
        d = np.hypot(xc - aC[0], yc - aC[1])
        near = d <= S2 + rc + S2*rho + 1e-9
        if not near.any(): continue
        idx = np.nonzero(near)[0]
        # certain overlap by inscribed discs
        disc = d[idx] + rc[idx] + S2*rho < 1 - MARG
        fail_all = np.ones(len(idx), bool); sep_any = np.zeros(len(idx), bool)
        # lines of C
        for m in range(4):
            nx, ny = NC[m]
            g0 = (QV[idx, :, 0] - aC[0])*nx + (QV[idx, :, 1] - aC[1])*ny - 0.5        # (k,4)
            D = np.hypot(QV[idx, :, 0] - aC[0], QV[idx, :, 1] - aC[1]) + (hx[idx] + hy[idx] + (S2/2)*ht[idx])[:, None] + S2*rho
            e = (abs(nx) + rho)*hx[idx, None] + (abs(ny) + rho)*hy[idx, None] + (S2/2)*ht[idx, None] + rho*(abs(nx) + abs(ny) + 2*rho) + rho*D
            ub = g0 + e; lb = g0 - e
            fail_all &= (ub < -MARG).any(-1)
            sep_any |= (lb > MARG).all(-1)
        # lines of Q
        for m in range(4):
            nx = QN[idx, m, 0]; ny = QN[idx, m, 1]
            g0 = (VC[None, :, 0] - xc[idx, None])*nx[:, None] + (VC[None, :, 1] - yc[idx, None])*ny[:, None] - 0.5
            D = np.hypot(VC[None, :, 0] - xc[idx, None], VC[None, :, 1] - yc[idx, None]) + (hx[idx] + hy[idx])[:, None] + 2.2*rho
            e = ((abs(nx) + ht[idx])*hx[idx] + (abs(ny) + ht[idx])*hy[idx])[:, None] + D*ht[idx, None] \
                + (rho*(abs(nx) + abs(ny) + 2*ht[idx]) + (S2/2)*rho)[:, None]
            ub = g0 + e; lb = g0 - e
            fail_all &= (ub < -MARG).any(-1)
            sep_any |= (lb > MARG).all(-1)
        ex = disc | fail_all
        excl[idx[ex]] = True
        fr = free[idx]; fr &= sep_any; free[idx] = fr
    free &= ~excl
    return excl, free
t0 = time.time()
# initial grid
h0 = 0.1
xs = np.arange(0.5, U - 0.5, h0); ts = np.linspace(-np.pi/4, np.pi/4, 17)
X0, Y0, T0 = np.meshgrid(xs, xs, ts[:-1], indexing='ij')
cells = np.stack([X0.ravel(), np.minimum(X0.ravel() + h0, U - 0.5 + dL), Y0.ravel(), np.minimum(Y0.ravel() + h0, U - 0.5 + dL),
                  T0.ravel(), T0.ravel() + (ts[1] - ts[0])], 1)
kept_free = []; kept_leaf = []; nvisit = 0; nexcl = 0
level = 0
while len(cells):
    xc = (cells[:, 0] + cells[:, 1])/2; yc = (cells[:, 2] + cells[:, 3])/2; tc = (cells[:, 4] + cells[:, 5])/2
    hx = (cells[:, 1] - cells[:, 0])/2; hy = (cells[:, 3] - cells[:, 2])/2; ht = (cells[:, 5] - cells[:, 4])/2
    ex, fr = classify(xc, yc, tc, hx, hy, ht)
    nvisit += len(cells); nexcl += ex.sum()
    kept_free.append(cells[fr])
    und = cells[~ex & ~fr]
    small = (np.maximum(hx, hy)[~ex & ~fr] <= leaf/2) & (ht[~ex & ~fr] <= leaf/2)
    kept_leaf.append(und[small])
    und = und[~small]
    # split in all 3 dims
    if len(und):
        x0, x1, y0, y1, a0, a1 = und.T; xm = (x0 + x1)/2; ym = (y0 + y1)/2; am = (a0 + a1)/2
        ch = []
        for (p, q) in ((x0, xm), (xm, x1)):
            for (r, t) in ((y0, ym), (ym, y1)):
                for (u, v) in ((a0, am), (am, a1)):
                    ch.append(np.stack([p, q, r, t, u, v], 1))
        cells = np.concatenate(ch)
    else:
        cells = np.zeros((0, 6))
    level += 1
    print("level %d: visited %d, excluded %d, free %d, leaves %d, next %d  (%.1fs)" % (level, nvisit, nexcl, sum(len(k) for k in kept_free), sum(len(k) for k in kept_leaf), len(cells), time.time()-t0), flush=True)
K = np.concatenate(kept_free + kept_leaf)
if not os.environ.get("DROP_CORE"): np.savez_compressed("slot_bb_cells_%s.npz" % os.environ.get("TAG", "rho%g_leaf%g" % (rho, leaf)), K=K)
cx = (K[:, 0] + K[:, 1])/2; cy = (K[:, 2] + K[:, 3])/2
in4 = (cx > 2.5) & (cy > 1.35)
def bbox(M): return [float(M[:, 0].min()), float(M[:, 1].max()), float(M[:, 2].min()), float(M[:, 3].max())]
b4 = bbox(K[in4]); bP = bbox(K[~in4])
diam4 = np.hypot(b4[1]-b4[0], b4[3]-b4[2])
print("kept cells %d (free %d, leaves %d); 4-region: %d cells, centre bbox %s, diameter %.4f ; pocket: %d cells, bbox %s" % (
    len(K), sum(len(k) for k in kept_free), sum(len(k) for k in kept_leaf), in4.sum(), b4, diam4, (~in4).sum(), bP))
# pocket capacity: cover centre set of pocket cells by a 0.02 grid (all grid cells meeting a kept cell's centre box)
g = 0.02
P = K[~in4]
occ = set()
for r in P:
    for i in range(int(np.floor(r[0]/g)), int(np.floor(r[1]/g)) + 1):
        for j in range(int(np.floor(r[2]/g)), int(np.floor(r[3]/g)) + 1):
            occ.add((i, j))
C = np.array(sorted(occ), float) * g + g/2     # grid-cell centres; each grid cell has half-diagonal g/sqrt2
dmax_add = g*np.sqrt(2)                         # max distance between two grid cells <= centre distance + g*sqrt2
Dm = np.linalg.norm(C[:, None] - C[None], axis=-1) + dmax_add
A = Dm >= 1.0
n = len(C); found = None; best = 0
for a in range(n):
    Na = np.nonzero(A[a])[0]; Na = Na[Na > a]
    for b in Na:
        Nab = Na[A[b, Na]]; Nab = Nab[Nab > b]
        if len(Nab): best = max(best, 3)
        else: best = max(best, 2)
        for c in Nab:
            Nabc = Nab[A[c, Nab]]; Nabc = Nabc[Nabc > c]
            if len(Nabc): found = (C[a], C[b], C[c], C[Nabc[0]]); best = 4; break
        if found is not None: break
    if found is not None: break
print("pocket centre cover: %d grid cells (g=%.2f); max possible clique of mutually-possibly->=1 cells: %s" % (n, g, "4 FOUND " + str(found) if found is not None else str(best)))
ok = diam4 < 1 and found is None
res = dict(rho=rho, leaf=leaf, L=float(L), visited=int(nvisit), kept=int(len(K)), cells4=int(in4.sum()), bbox4=b4, diam4=float(diam4),
           cellsP=int((~in4).sum()), bboxP=bP, pocket_cover=int(n), clique4=found is not None, PASS=bool(ok))
json.dump(res, open("slot_bb_rho%g_leaf%g%s.json" % (rho, leaf, ("_negctl_drop%s" % os.environ["DROP_CORE"]) if os.environ.get("DROP_CORE") else ""), "w"), indent=1)
print("RESULT", "PASS (cap(4-region)=1, cap(pocket)<=3)" if ok else "FAIL"); sys.exit(0 if ok else 1)
