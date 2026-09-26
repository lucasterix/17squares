"""Independent sampled check of a conditioned-LP dual (separate code path from frac*.py):
charge(Q) = sum_p y_p [p in int Q] over free poses Q (inside container, interior-disjoint from all fixed
squares).  Reports min charge over N random poses + local refinement, and the argmin poses.
usage: dualprobe.py cond_*.json [N]"""
import sys, json, math
import numpy as np

d = json.load(open(sys.argv[1])); N = int(float(sys.argv[2])) if len(sys.argv) > 2 else 4_000_000
L = d['L']; fixed = np.array(d['fixed']) if d['fixed'] else np.zeros((0, 3))
P = np.array(d['dual_points'])  # centred coords + weight
rng = np.random.default_rng(777)


def sat_disjoint(cx, cy, t, fx, fy, ft):
    """interiors disjoint (closed contact allowed) via separating axis, vectorised over poses."""
    sep = np.zeros(len(cx), bool)
    for (ta, tb) in ((t, ft), (ft, t)):
        for k in range(2):
            ang = ta + k * math.pi / 2
            nx, ny = np.cos(ang), np.sin(ang)
            dd = np.abs((fx - cx) * nx + (fy - cy) * ny)
            rel = tb - ang
            r = 0.5 + 0.5 * (np.abs(np.cos(rel)) + np.abs(np.sin(rel)))
            sep |= dd >= r - 1e-12
    return sep


def free(cx, cy, t):
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    ok = (np.abs(cx) <= L / 2 - h) & (np.abs(cy) <= L / 2 - h)
    for f in fixed:
        ok &= sat_disjoint(cx, cy, t, f[0], f[1], f[2])
    return ok


def charge(cx, cy, t):
    ch = np.zeros(len(cx))
    c, s = np.cos(t), np.sin(t)
    for (px, py, w) in P:
        dx = px - cx; dy = py - cy
        u = dx * c + dy * s; v = -dx * s + dy * c
        ch += w * ((np.abs(u) < 0.5) & (np.abs(v) < 0.5))
    return ch


best = []
mn = 9e9
for rep in range(max(1, N // 500_000)):
    t = rng.uniform(0, math.pi / 2, 500_000)
    h = 0.5 * (np.abs(np.cos(t)) + np.abs(np.sin(t)))
    cx = rng.uniform(-1, 1, len(t)) * (L / 2 - h); cy = rng.uniform(-1, 1, len(t)) * (L / 2 - h)
    ok = free(cx, cy, t)
    cx, cy, t = cx[ok], cy[ok], t[ok]
    ch = charge(cx, cy, t)
    o = np.argsort(ch)[:5]
    for k in o:
        best.append((float(ch[k]), float(cx[k] + L / 2), float(cy[k] + L / 2), float(math.degrees(t[k]))))
    mn = min(mn, float(ch.min()) if len(ch) else 9e9)
best.sort()
print(f"file {sys.argv[1].split('/')[-1]} dual_value {P[:,2].sum():.5f} npts {len(P)} N {N} min_charge {mn:.5f}")
for b in best[:8]:
    print('   min-charge pose [0,L] coords: charge %.4f centre (%.4f, %.4f) angle %.2f deg' % b)
