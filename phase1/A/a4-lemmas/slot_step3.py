"""a4-lemmas SLOT step 3a (FLOAT, from the kept cells of slot_bb.py): which triples of pocket positions are possible?
Pocket centre cover (grid g), graph A = 'two cells can contain centres >= 1 apart'. Cells in some triangle of A are
clustered (8-neighbourhood); if there are exactly 3 clusters and no A-edge inside a cluster, the three pocket squares
occupy one cluster each.  For each cluster report the pose ranges of the kept 3-D cells whose centre box meets it.
Usage: python slot_step3.py cells.npz"""
import numpy as np, sys, json
from scipy import ndimage
from geom import Z0
K = np.load(sys.argv[1])['K']
cx = (K[:, 0] + K[:, 1])/2; cy = (K[:, 2] + K[:, 3])/2
in4 = (cx > 2.5) & (cy > 1.35); P = K[~in4]
g = 0.02
occ = {}
for n_, r in enumerate(P):
    for i in range(int(np.floor(r[0]/g)), int(np.floor(r[1]/g)) + 1):
        for j in range(int(np.floor(r[2]/g)), int(np.floor(r[3]/g)) + 1):
            occ.setdefault((i, j), []).append(n_)
keys = sorted(occ); C = np.array(keys, float)*g + g/2; n = len(C)
A = (np.linalg.norm(C[:, None] - C[None], axis=-1) + g*np.sqrt(2)) >= 1.0
Af = A.astype(float); T = (Af @ Af) * Af
part = T.sum(1) > 0
print("pocket cover cells %d, cells in some triangle %d" % (n, part.sum()))
ij = np.array(keys); grid = np.zeros((ij[:, 0].max() + 2, ij[:, 1].max() + 2), int)
for k, (i, j) in enumerate(keys):
    if part[k]: grid[i, j] = 1
lab, nl = ndimage.label(grid, structure=np.ones((3, 3)))
cl = np.array([lab[i, j] for (i, j) in keys])
out = []
TH = Z0[2]
for c in range(1, nl + 1):
    idx = np.nonzero(cl == c)[0]
    inner = A[np.ix_(idx, idx)].any()
    cells3 = sorted(set(sum((occ[keys[k]] for k in idx), [])))
    Q = P[cells3]
    th = np.concatenate([Q[:, 4], Q[:, 5]])
    phiB = ((np.concatenate([Q[:, 4], Q[:, 5]]) - TH + np.pi/4) % (np.pi/2)) - np.pi/4
    d = dict(cluster=c, ncells=len(idx), centre_x=[float(C[idx, 0].min() - g/2), float(C[idx, 0].max() + g/2)],
             centre_y=[float(C[idx, 1].min() - g/2), float(C[idx, 1].max() + g/2)], inner_edge=bool(inner),
             n3d=len(cells3), x=[float(Q[:, 0].min()), float(Q[:, 1].max())], y=[float(Q[:, 2].min()), float(Q[:, 3].max())],
             theta_deg=[float(np.degrees(Q[:, 4].min())), float(np.degrees(Q[:, 5].max()))],
             absphiB_deg_max=float(np.degrees(np.abs(phiB).max())))
    out.append(d); print(d)
# every triangle must use three different clusters: true iff no inner edges and exactly 3 clusters
ok = (nl == 3) and not any(d['inner_edge'] for d in out)
print("clusters %d ; RESULT %s" % (nl, "PASS (one pocket square per cluster)" if ok else "FAIL"))
json.dump(dict(clusters=out, PASS=bool(ok)), open(sys.argv[1].replace('.npz', '_step3.json'), 'w'), indent=1)
