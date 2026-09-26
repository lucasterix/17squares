"""Exhaustive interval branch-and-bound (float64 with outward safety margin EPS; NOT exact rational):
check that every unit square pose (theta in [0,pi/2], centre c) in [-L/2,L/2]^2 is
  (a) not inside the container, or (b) interior-overlapping some fixed square for the whole box, or
  (c) contains some dual point p (weight 1) in its open interior for the whole box.
If all boxes close, the dual points pierce every free square (Lemma 2 of the note => residual <= |P|).
usage: pierce_bb.py cond.json [maxboxes]
"""
import sys, json, math, time
import numpy as np

EPS = 1e-9
d = json.load(open(sys.argv[1]))
MAXB = int(float(sys.argv[2])) if len(sys.argv) > 2 else 3e8
L = d['L']
F = [tuple(f) for f in d['fixed']]
P = [(p[0], p[1]) for p in d['dual_points'] if p[2] >= 1 - 1e-9]
assert all(abs(p[2] - 1) < 1e-9 for p in d['dual_points']), 'this checker assumes unit weights'
H = L / 2


def imul(a0, a1, b0, b1):
    c = np.stack([a0 * b0, a0 * b1, a1 * b0, a1 * b1])
    return c.min(0), c.max(0)


def check(t0, t1, x0, x1, y0, y1):
    """returns boolean array closed[] for the boxes"""
    c0, c1 = np.cos(t1), np.cos(t0)          # cos decreasing on [0,pi/2]
    s0, s1 = np.sin(t0), np.sin(t1)
    c0 -= 1e-15; c1 += 1e-15; s0 -= 1e-15; s1 += 1e-15
    closed = np.zeros(len(t0), bool)
    # (a) outside container
    hmin = np.minimum(np.cos(t0) + np.sin(t0), np.cos(t1) + np.sin(t1)) / 2 - 1e-15
    ax = np.where((x0 <= 0) & (x1 >= 0), 0.0, np.minimum(np.abs(x0), np.abs(x1)))
    ay = np.where((y0 <= 0) & (y1 >= 0), 0.0, np.minimum(np.abs(y0), np.abs(y1)))
    closed |= (ax > H - hmin + EPS) | (ay > H - hmin + EPS)
    # (c) point in interior for all poses
    for (px, py) in P:
        dx0, dx1 = px - x1, px - x0
        dy0, dy1 = py - y1, py - y0
        a0, a1 = imul(dx0, dx1, c0, c1); b0, b1 = imul(dy0, dy1, s0, s1)
        u0, u1 = a0 + b0, a1 + b1
        a0, a1 = imul(dx0, dx1, s0, s1); b0, b1 = imul(dy0, dy1, c0, c1)
        v0, v1 = b0 - a1, b1 - a0
        closed |= (u1 < 0.5 - EPS) & (u0 > -0.5 + EPS) & (v1 < 0.5 - EPS) & (v0 > -0.5 + EPS)
    # (b) overlap with a fixed square for all poses
    for (fx, fy, ft) in F:
        dx0, dx1 = x0 - fx, x1 - fx
        dy0, dy1 = y0 - fy, y1 - fy
        dl0, dl1 = t0 - ft, t1 - ft
        # g = |cos|+|sin| lower bound on [dl0,dl1]
        k0 = np.floor(dl0 / (math.pi / 2)); k1 = np.floor(dl1 / (math.pi / 2))
        g = lambda z: np.abs(np.cos(z)) + np.abs(np.sin(z))
        glo = np.where(k0 != k1, 1.0, np.minimum(g(dl0), g(dl1))) - 1e-15
        r = 0.5 + 0.5 * glo
        ov = np.ones(len(t0), bool)
        for (nx, ny) in ((math.cos(ft), math.sin(ft)), (-math.sin(ft), math.cos(ft))):
            p0 = np.minimum(dx0 * nx, dx1 * nx) + np.minimum(dy0 * ny, dy1 * ny)
            p1 = np.maximum(dx0 * nx, dx1 * nx) + np.maximum(dy0 * ny, dy1 * ny)
            ov &= np.maximum(np.abs(p0), np.abs(p1)) < r - EPS
        a0, a1 = imul(dx0, dx1, c0, c1); b0, b1 = imul(dy0, dy1, s0, s1)
        p0, p1 = a0 + b0, a1 + b1
        ov &= np.maximum(np.abs(p0), np.abs(p1)) < r - EPS
        a0, a1 = imul(dx0, dx1, s0, s1); b0, b1 = imul(dy0, dy1, c0, c1)
        p0, p1 = b0 - a1, b1 - a0
        ov &= np.maximum(np.abs(p0), np.abs(p1)) < r - EPS
        closed |= ov
    return closed


t_start = time.time()
nt, nx = 90, 18
tg = np.linspace(0, math.pi / 2, nt + 1)
xg = np.linspace(-H + 0.5, H - 0.5, nx + 1)
T0, X0, Y0 = np.meshgrid(np.arange(nt), np.arange(nx), np.arange(nx), indexing='ij')
T0, X0, Y0 = T0.ravel(), X0.ravel(), Y0.ravel()
B = np.stack([tg[T0], tg[T0 + 1], xg[X0], xg[X0 + 1], xg[Y0], xg[Y0 + 1]], 1)
total = 0; fails = []
depth_max = 0
it = 0
while len(B):
    it += 1
    total += len(B)
    cl = check(*B.T)
    B = B[~cl]
    if not len(B):
        break
    w = np.stack([(B[:, 1] - B[:, 0]) * 0.75, B[:, 3] - B[:, 2], B[:, 5] - B[:, 4]], 1)
    tiny = w.max(1) < 1e-6
    if tiny.any():
        fails.extend(B[tiny].tolist()); B = B[~tiny]
        if len(fails) > 50:
            break
    j = w[~tiny].argmax(1) if len(B) else np.zeros(0, int)
    lo = B.copy(); hi = B.copy()
    for k in range(3):
        m = j == k
        mid = (B[m, 2 * k] + B[m, 2 * k + 1]) / 2
        lo[m, 2 * k + 1] = mid; hi[m, 2 * k] = mid
    B = np.concatenate([lo, hi])
    if it % 5 == 0:
        print(f"iter {it} open {len(B)} processed {total} fails {len(fails)} t {time.time()-t_start:.0f}s", flush=True)
    if total > MAXB:
        print('box budget exhausted', flush=True); break
status = 'ALL_CLOSED' if (not len(B) and not fails) else 'OPEN'
print(f"RESULT {status} file {sys.argv[1].split('/')[-1]} L {L} npoints {len(P)} boxes {total} fails {len(fails)} open {len(B)} time {time.time()-t_start:.0f}s", flush=True)
for f in fails[:10]:
    print('  fail box theta[deg] %.6f-%.6f x %.6f-%.6f y %.6f-%.6f ([0,L] coords)' %
          (math.degrees(f[0]), math.degrees(f[1]), f[2] + H, f[3] + H, f[4] + H, f[5] + H))
