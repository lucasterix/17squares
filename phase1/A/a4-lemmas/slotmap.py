"""a4-lemmas (FLOAT): free pose map of ONE unit square against the fixed 13-square E1 core C13 in [0,U]^2.
Grid in (x,y) step h, theta in [-45,45) deg step dth (angles mod 90 deg: square's own symmetry, no reflection).
A pose is free if the square lies in the container and its SAT gap to every core square is >= -tol.
Reports connected components (26-neighbourhood, theta periodic) with their extents."""
import numpy as np, sys, json
from scipy import ndimage
from geom import Z0, U
CORE = [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16]
h = float(sys.argv[1]) if len(sys.argv) > 1 else 0.01
dth = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
xs = np.arange(0.5, U - 0.5 + 1e-12, h); ys = xs.copy()
ths = np.radians(np.arange(-45.0, 45.0, dth))
X, Y = np.meshgrid(xs, ys, indexing='ij')
EK = np.array([(1,1),(-1,1),(-1,-1),(1,-1)], float) / 2
def verts(x, y, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([x[..., None] + EK[:, 0]*c - EK[:, 1]*s, y[..., None] + EK[:, 0]*s + EK[:, 1]*c], -1)  # (...,4,2)
core = [(Z0[3*i], Z0[3*i+1], Z0[3*i+2]) for i in CORE]
coreV = [verts(np.array(cx), np.array(cy), ca) for (cx, cy, ca) in core]
free = np.zeros((len(xs), len(ys), len(ths)), bool)
for it, a in enumerate(ths):
    V = verts(X, Y, a)
    ok = (V[..., 0].min(-1) >= -tol) & (V[..., 1].min(-1) >= -tol) & (V[..., 0].max(-1) <= U + tol) & (V[..., 1].max(-1) <= U + tol)
    for (cx, cy, ca), CV in zip(core, coreV):
        d2 = (X - cx)**2 + (Y - cy)**2
        cand = ok & (d2 < 2.0)            # centres >= sqrt(2) apart: always separable
        idx = np.nonzero(cand)
        if len(idx[0]) == 0: continue
        x, y = X[idx], Y[idx]; Vq = V[idx]            # (n,4,2)
        best = np.full(len(x), -9.0)
        for m in range(4):   # core square's edge lines
            nv = np.array([np.cos(ca + m*np.pi/2), np.sin(ca + m*np.pi/2)])
            g = ((Vq - np.array([cx, cy])) @ nv).min(-1) - 0.5
            best = np.maximum(best, g)
        for m in range(4):   # the free square's edge lines
            nv = np.array([np.cos(a + m*np.pi/2), np.sin(a + m*np.pi/2)])
            g = ((CV[None, :, :] - np.stack([x, y], -1)[:, None, :]) @ nv).min(-1) - 0.5
            best = np.maximum(best, g)
        sub = ok[idx]; sub &= best >= -tol; ok[idx] = sub
    free[:, :, it] = ok
lab, nlab = ndimage.label(free, structure=np.ones((3, 3, 3)))
# theta periodicity: merge labels across -45/+45 boundary
parent = list(range(nlab + 1))
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
A0, A1 = lab[:, :, 0], lab[:, :, -1]
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        B = np.roll(np.roll(A1, dx, 0), dy, 1)
        m = (A0 > 0) & (B > 0)
        for p, q in set(zip(A0[m].tolist(), B[m].tolist())): parent[find(p)] = find(q)
comps = {}
for l in range(1, nlab + 1):
    r = find(l); comps.setdefault(r, []).append(l)
res = []
for r, ls in comps.items():
    mask = np.isin(lab, ls); ii, jj, kk = np.nonzero(mask)
    res.append(dict(n=int(mask.sum()), x=[float(xs[ii].min()), float(xs[ii].max())], y=[float(ys[jj].min()), float(ys[jj].max())],
                    th_deg=sorted(set(np.round(np.degrees(ths[kk]), 3).tolist()))))
res.sort(key=lambda d: -d['n'])
print("grid h=%g dth=%g tol=%g : free poses %d, components %d" % (h, dth, tol, int(free.sum()), len(res)))
for d in res:
    th = d['th_deg']
    print("  n=%7d  x[%.3f,%.3f] y[%.3f,%.3f] theta in [%g,%g] (%d values)" % (d['n'], *d['x'], *d['y'], th[0], th[-1], len(th)))
json.dump(dict(h=h, dth=dth, tol=tol, comps=res), open("slotmap_h%g_d%g_t%g.json" % (h, dth, tol), "w"))
