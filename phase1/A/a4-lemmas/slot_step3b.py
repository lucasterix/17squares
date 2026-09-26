"""a4-lemmas SLOT step 3b (FLOAT, rigorous-by-construction first-order bounds, float rounding uncontrolled):
arc consistency over the chain  4 (R4) -- 13 (cluster 3) -- 9 (cluster 2) -- 2 (cluster 1)  with certain-overlap
pair tests between cell boxes (both squares uncertain), then per-square pose ranges and the STRUT/SHELF hypotheses,
and SAT-branch validity of (2,6),(3,13),(12,13),(4,8),(4,16) on every surviving cell.
Usage: python slot_step3b.py cells.npz rho"""
import numpy as np, sys, json, time
from scipy import ndimage
from geom import Z0, U
t0 = time.time()
K = np.load(sys.argv[1])['K']; RHO = float(sys.argv[2])
S2 = np.sqrt(2); W = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)/2; MARG = 1e-9
TH_B = Z0[2]
# ---------- groups (as in slot_step3.py) ----------
cx = (K[:, 0] + K[:, 1])/2; cy = (K[:, 2] + K[:, 3])/2
in4 = (cx > 2.5) & (cy > 1.35)
g = 0.02; Pk = np.nonzero(~in4)[0]; occ = {}
for n_ in Pk:
    r = K[n_]
    for i in range(int(np.floor(r[0]/g)), int(np.floor(r[1]/g)) + 1):
        for j in range(int(np.floor(r[2]/g)), int(np.floor(r[3]/g)) + 1):
            occ.setdefault((i, j), []).append(n_)
keys = sorted(occ); C = np.array(keys, float)*g + g/2
A = (np.linalg.norm(C[:, None] - C[None], axis=-1) + g*S2) >= 1.0
Af = A.astype(float); part = ((Af @ Af) * Af).sum(1) > 0
ij = np.array(keys); grid = np.zeros((ij[:, 0].max() + 2, ij[:, 1].max() + 2), int)
for k, (i, j) in enumerate(keys):
    if part[k]: grid[i, j] = 1
lab, nl = ndimage.label(grid, structure=np.ones((3, 3)))
assert nl == 3
member = {1: set(), 2: set(), 3: set()}
for k, key in enumerate(keys):
    if part[k]:
        for n_ in occ[key]: member[lab[key]].add(n_)
# identify clusters by mean x: 1 = leftmost (square 2), 3 = rightmost (square 13)
order = sorted(member, key=lambda c: np.mean([cx[n_] for n_ in member[c]]))
groups = {'2': K[sorted(member[order[0]])], '9': K[sorted(member[order[1]])], '13': K[sorted(member[order[2]])], '4': K[in4]}
# ---------- coarsen: bins of (gb x gb x tb) ----------
GB = float(sys.argv[3]) if len(sys.argv) > 3 else 0.02; TB = np.radians(float(sys.argv[4]) if len(sys.argv) > 4 else 2.0)
def coarsen(M, gb=GB, tb=TB):
    xc = (M[:, 0] + M[:, 1])/2; yc = (M[:, 2] + M[:, 3])/2; tc = (M[:, 4] + M[:, 5])/2
    key = np.stack([np.floor(xc/gb), np.floor(yc/gb), np.floor(tc/tb)], 1).astype(int)
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); nb = inv.max() + 1
    B = np.zeros((nb, 6)); B[:, [0, 2, 4]] = np.inf; B[:, [1, 3, 5]] = -np.inf
    for c, f in ((0, np.minimum), (2, np.minimum), (4, np.minimum)): f.at(B[:, c], inv, M[:, c])
    for c, f in ((1, np.maximum), (3, np.maximum), (5, np.maximum)): f.at(B[:, c], inv, M[:, c])
    return B
G = {k: coarsen(v) for k, v in groups.items()}
print("cells per square (coarsened):", {k: len(v) for k, v in G.items()}, "(%.1fs)" % (time.time()-t0), flush=True)
# ---------- certain overlap between a set of boxes (moving square) and one box (obstacle, sup radius) ----------
def overlap_certain(Mb, ob):
    """Mb: (n,6) boxes of square Q; ob: (6,) box of square B. True where int Q and int B certainly intersect."""
    xc = (Mb[:, 0] + Mb[:, 1])/2; yc = (Mb[:, 2] + Mb[:, 3])/2; tc = (Mb[:, 4] + Mb[:, 5])/2
    hx = (Mb[:, 1] - Mb[:, 0])/2; hy = (Mb[:, 3] - Mb[:, 2])/2; ht = (Mb[:, 5] - Mb[:, 4])/2
    bx = (ob[0] + ob[1])/2; by = (ob[2] + ob[3])/2; bt = (ob[4] + ob[5])/2
    rho = max(ob[1] - ob[0], ob[3] - ob[2], ob[5] - ob[4])/2
    d = np.hypot(xc - bx, yc - by); rc = np.hypot(hx, hy)
    out = d + rc + S2*rho < 1 - MARG
    near = (d <= S2 + rc + S2*rho) & ~out
    idx = np.nonzero(near)[0]
    if len(idx) == 0: return out
    c, s = np.cos(tc[idx]), np.sin(tc[idx])
    QV = np.stack([xc[idx, None] + W[:, 0]*c[:, None] - W[:, 1]*s[:, None], yc[idx, None] + W[:, 0]*s[:, None] + W[:, 1]*c[:, None]], -1)
    R = np.array([[np.cos(bt), -np.sin(bt)], [np.sin(bt), np.cos(bt)]]); VB = np.array([bx, by]) + W @ R.T
    fail = np.ones(len(idx), bool)
    for m in range(4):
        nx, ny = np.cos(bt + m*np.pi/2), np.sin(bt + m*np.pi/2)
        g0 = (QV[..., 0] - bx)*nx + (QV[..., 1] - by)*ny - 0.5
        D = np.hypot(QV[..., 0] - bx, QV[..., 1] - by) + (hx[idx] + hy[idx] + (S2/2)*ht[idx])[:, None] + S2*rho
        e = (abs(nx) + rho)*hx[idx, None] + (abs(ny) + rho)*hy[idx, None] + (S2/2)*ht[idx, None] + rho*(abs(nx) + abs(ny) + 2*rho) + rho*D
        fail &= ((g0 + e) < -MARG).any(-1)
    for m in range(4):
        nx = np.cos(tc[idx] + m*np.pi/2); ny = np.sin(tc[idx] + m*np.pi/2)
        g0 = (VB[None, :, 0] - xc[idx, None])*nx[:, None] + (VB[None, :, 1] - yc[idx, None])*ny[:, None] - 0.5
        D = np.hypot(VB[None, :, 0] - xc[idx, None], VB[None, :, 1] - yc[idx, None]) + (hx[idx] + hy[idx])[:, None] + 2.2*rho
        e = ((abs(nx) + ht[idx])*hx[idx] + (abs(ny) + ht[idx])*hy[idx])[:, None] + D*ht[idx, None] + (rho*(abs(nx) + abs(ny) + 2*ht[idx]) + (S2/2)*rho)[:, None]
        fail &= ((g0 + e) < -MARG).any(-1)
    out[idx[fail]] = True
    return out
def support(Ma, Mb):
    """for each box of Ma: does some box of Mb NOT certainly overlap it?"""
    sup = np.zeros(len(Ma), bool)
    for ob in Mb:
        sup |= ~overlap_certain(Ma, ob)
        if sup.all(): break
    return sup
chain = [('4', '13'), ('13', '4'), ('13', '9'), ('9', '13'), ('9', '2'), ('2', '9')]
it = 0
while True:
    it += 1; changed = False
    for a, b in chain:
        s = support(G[a], G[b])
        if not s.all(): G[a] = G[a][s]; changed = True
    print("iteration %d: %s (%.1fs)" % (it, {k: len(v) for k, v in G.items()}, time.time()-t0), flush=True)
    if not changed or it >= 6: break
# ---------- ranges ----------
uB = np.array([np.cos(TH_B), np.sin(TH_B)]); vB = np.array([-np.sin(TH_B), np.cos(TH_B)])
a8 = Z0[3*8:3*8+2]; a3 = Z0[3*3:3*3+2]
P16 = np.array([Z0[3*16] - 0.5, Z0[3*16+1] + 0.5]); P12 = np.array([Z0[3*12] - 0.5, Z0[3*12+1] + 0.5])
def box_lin(M, vec, ref):
    """range of vec.(a - ref) over centre boxes"""
    lo = np.minimum(vec[0]*(M[:, 0]-ref[0]), vec[0]*(M[:, 1]-ref[0])) + np.minimum(vec[1]*(M[:, 2]-ref[1]), vec[1]*(M[:, 3]-ref[1]))
    hi = np.maximum(vec[0]*(M[:, 0]-ref[0]), vec[0]*(M[:, 1]-ref[0])) + np.maximum(vec[1]*(M[:, 2]-ref[1]), vec[1]*(M[:, 3]-ref[1]))
    return float(lo.min()), float(hi.max())
def relang(M, th0):
    lo = ((M[:, 4] - th0 + np.pi/4) % (np.pi/2)) - np.pi/4; hi = lo + (M[:, 5] - M[:, 4])
    return float(np.degrees(lo.min())), float(np.degrees(hi.max()))
res = {}
for sq in ('2', '9', '13', '4'):
    M = G[sq]
    res[sq] = dict(n=len(M), x=[float(M[:, 0].min()), float(M[:, 1].max())], y=[float(M[:, 2].min()), float(M[:, 3].max())],
                   relangle_deg=relang(M, 0.0 if sq in ('2', '9') else TH_B))
res['4']['u4'] = box_lin(G['4'], uB, a8); res['4']['normal_offset'] = box_lin(G['4'], -vB, a8)
res['13']['u13'] = box_lin(G['13'], uB, a3); res['13']['normal_offset'] = box_lin(G['13'], -vB, a3)
# per-cell interval bounds: phi, beta = u_S.(P - a_S), STRUT-A hypothesis tan(|phi|/2) <= 1/2 - |beta| checked PER CELL
for sq, P in (('4', P16), ('13', P12)):
    M = G[sq]
    xc = (M[:, 0] + M[:, 1])/2; yc = (M[:, 2] + M[:, 3])/2; tc = (M[:, 4] + M[:, 5])/2
    hx = (M[:, 1] - M[:, 0])/2; hy = (M[:, 3] - M[:, 2])/2; ht = (M[:, 5] - M[:, 4])/2
    phic = ((tc - TH_B + np.pi/4) % (np.pi/2)) - np.pi/4; phimax = np.abs(phic) + ht + RHO   # holder angle perturbed by rho
    thS = TH_B + phic                                   # representative with E1 edge labels
    dxv, dyv = P[0] - xc, P[1] - yc
    bc = np.cos(thS)*dxv + np.sin(thS)*dyv
    dist = np.hypot(dxv, dyv) + hx + hy
    eb = np.abs(np.cos(thS))*hx + np.abs(np.sin(thS))*hy + dist*ht + 2.2*RHO   # corner P moves <= (sqrt2+sqrt2/2) rho
    blo, bhi = bc - eb, bc + eb
    mu = 0.5 - np.maximum(np.abs(blo), np.abs(bhi))
    okc = np.tan(phimax/2) <= mu
    res[sq]['beta'] = [float(blo.min()), float(bhi.max())]; res[sq]['phi_abs_max_deg'] = float(np.degrees(phimax.max()))
    res[sq]['mu_min'] = float(mu.min()); res[sq]['cells_failing_STRUT_A'] = int((~okc).sum())
    res[sq]['STRUT_hyp_A'] = bool(okc.all())
# SHELF (midpoint row) hypothesis: |x(M6) - x2| <= (cos phi2 - |sin phi2|)/2, x(M6) in [0.5 - 1.5 rho, 0.5 + 1.5 rho]
M = G['2']; phi2 = np.radians(max(abs(res['2']['relangle_deg'][0]), abs(res['2']['relangle_deg'][1])))
half = (np.cos(phi2) - np.sin(phi2))/2
dx = max(abs(M[:, 1].max() - 0.5), abs(0.5 - M[:, 0].min())) + 1.5*RHO
res['2']['shelf_mid_margin'] = float(half - dx); res['2']['SHELF_hyp'] = bool(half - dx > 0)
for k, v in res.items(): print(k, v)
json.dump(res, open(sys.argv[1].replace('.npz', '_step3b_g%g.json' % GB), 'w'), indent=1, default=float)
np.savez_compressed(sys.argv[1].replace('.npz', '_step3b_g%g_cells.npz' % GB), **{k: v for k, v in G.items()})
ok = res['4']['STRUT_hyp_A'] and res['13']['STRUT_hyp_A'] and res['2']['SHELF_hyp']
print("RESULT", "PASS (STRUT-A and SHELF-mid hypotheses hold on all surviving cells)" if ok else "FAIL", "(%.1fs)" % (time.time()-t0))
sys.exit(0 if ok else 1)
