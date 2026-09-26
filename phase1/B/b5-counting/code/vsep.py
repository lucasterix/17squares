"""Exact(-ish) max-depth separation for a finite weighted family of open unit squares:
probe around every arrangement vertex (square corners and edge-edge crossings)."""
import numpy as np, math
from numba import njit, prange

@njit(cache=True)
def _buckets(cx, cy, L, nb):
    bs = L / nb
    cnt = np.zeros(nb * nb + 1, np.int64)
    bid = np.empty(len(cx), np.int64)
    for i in range(len(cx)):
        a = min(max(int((cx[i] + L / 2) / bs), 0), nb - 1)
        b = min(max(int((cy[i] + L / 2) / bs), 0), nb - 1)
        bid[i] = a * nb + b
        cnt[bid[i] + 1] += 1
    for k in range(nb * nb):
        cnt[k + 1] += cnt[k]
    idx = np.empty(len(cx), np.int64)
    fill = cnt[:-1].copy()
    for i in range(len(cx)):
        idx[fill[bid[i]]] = i
        fill[bid[i]] += 1
    return cnt, idx

@njit(cache=True)
def _cov(zx, zy, cx, cy, cs, sn, m, start, idx, L, nb):
    bs = L / nb
    R = 0.70711
    i0 = max(0, int((zx - R + L / 2) / bs)); i1 = min(nb - 1, int((zx + R + L / 2) / bs))
    j0 = max(0, int((zy - R + L / 2) / bs)); j1 = min(nb - 1, int((zy + R + L / 2) / bs))
    acc = 0.0
    for bi in range(i0, i1 + 1):
        for bj in range(j0, j1 + 1):
            b = bi * nb + bj
            for t in range(start[b], start[b + 1]):
                q = idx[t]
                dx = zx - cx[q]; dy = zy - cy[q]
                u = dx * cs[q] + dy * sn[q]; v = -dx * sn[q] + dy * cs[q]
                if abs(u) < 0.5 and abs(v) < 0.5:
                    acc += m[q]
    return acc

@njit(parallel=True, cache=True)
def _sep(cx, cy, th, m, L, nb, eps, fund, tol, maxper):
    n = len(cx)
    cs = np.cos(th); sn = np.sin(th)
    start, idx = _buckets(cx, cy, L, nb)
    bestv = np.zeros(n); bestx = np.zeros(n); besty = np.zeros(n)
    nviol = np.zeros(n, np.int64)
    vx = np.zeros((n, maxper)); vy = np.zeros((n, maxper)); vv = np.zeros((n, maxper))
    bs = L / nb
    # probe directions
    pdx = np.empty(8); pdy = np.empty(8)
    for k in range(8):
        a = 0.3927 + 0.7854 * k + 0.0123
        pdx[k] = math.cos(a) * eps; pdy[k] = math.sin(a) * eps
    for i in prange(n):
        # corners of i
        ex = np.empty(4); ey = np.empty(4)
        sx = (1.0, -1.0, -1.0, 1.0); sy = (1.0, 1.0, -1.0, -1.0)
        for k in range(4):
            ex[k] = cx[i] + 0.5 * (sx[k] * cs[i] - sy[k] * sn[i])
            ey[k] = cy[i] + 0.5 * (sx[k] * sn[i] + sy[k] * cs[i])
        # candidate vertex list: corners + crossings with neighbours j>i
        R = 1.41422
        i0 = max(0, int((cx[i] - R + L / 2) / bs)); i1 = min(nb - 1, int((cx[i] + R + L / 2) / bs))
        j0 = max(0, int((cy[i] - R + L / 2) / bs)); j1 = min(nb - 1, int((cy[i] + R + L / 2) / bs))
        # process corners first
        for k in range(4):
            px = ex[k]; py = ey[k]
            for d in range(8):
                zx = px + pdx[d]; zy = py + pdy[d]
                if abs(zx) >= L / 2 or abs(zy) >= L / 2:
                    continue
                if fund and not (zy >= 0 and zx >= zy):
                    continue
                c = _cov(zx, zy, cx, cy, cs, sn, m, start, idx, L, nb)
                if c > bestv[i]:
                    bestv[i] = c; bestx[i] = zx; besty[i] = zy
                if c > 1 + tol and nviol[i] < maxper:
                    vx[i, nviol[i]] = zx; vy[i, nviol[i]] = zy; vv[i, nviol[i]] = c; nviol[i] += 1
        for bi in range(i0, i1 + 1):
            for bj in range(j0, j1 + 1):
                b = bi * nb + bj
                for t in range(start[b], start[b + 1]):
                    j = idx[t]
                    if j <= i:
                        continue
                    if (cx[j] - cx[i]) ** 2 + (cy[j] - cy[i]) ** 2 >= 2.0:
                        continue
                    fx = np.empty(4); fy = np.empty(4)
                    for k in range(4):
                        fx[k] = cx[j] + 0.5 * (sx[k] * cs[j] - sy[k] * sn[j])
                        fy[k] = cy[j] + 0.5 * (sx[k] * sn[j] + sy[k] * cs[j])
                    for a in range(4):
                        ax = ex[a]; ay = ey[a]; bx = ex[(a + 1) % 4]; by = ey[(a + 1) % 4]
                        for bb in range(4):
                            qx = fx[bb]; qy = fy[bb]; rx = fx[(bb + 1) % 4]; ry = fy[(bb + 1) % 4]
                            d1x = bx - ax; d1y = by - ay; d2x = rx - qx; d2y = ry - qy
                            den = d1x * d2y - d1y * d2x
                            if abs(den) < 1e-14:
                                continue
                            s_ = ((qx - ax) * d2y - (qy - ay) * d2x) / den
                            t_ = ((qx - ax) * d1y - (qy - ay) * d1x) / den
                            if s_ < 0 or s_ > 1 or t_ < 0 or t_ > 1:
                                continue
                            px = ax + s_ * d1x; py = ay + s_ * d1y
                            for d in range(8):
                                zx = px + pdx[d]; zy = py + pdy[d]
                                if abs(zx) >= L / 2 or abs(zy) >= L / 2:
                                    continue
                                if fund and not (zy >= 0 and zx >= zy):
                                    continue
                                c = _cov(zx, zy, cx, cy, cs, sn, m, start, idx, L, nb)
                                if c > bestv[i]:
                                    bestv[i] = c; bestx[i] = zx; besty[i] = zy
                                if c > 1 + tol and nviol[i] < maxper:
                                    vx[i, nviol[i]] = zx; vy[i, nviol[i]] = zy; vv[i, nviol[i]] = c; nviol[i] += 1
    return bestv, bestx, besty, nviol, vx, vy, vv

def vertex_separation(cx, cy, th, m, L, eps=1e-7, fund=False, tol=1e-6, maxper=8):
    cx = np.ascontiguousarray(cx, float); cy = np.ascontiguousarray(cy, float)
    th = np.ascontiguousarray(th, float); m = np.ascontiguousarray(m, float)
    nb = max(1, int(L / 0.75))
    bestv, bestx, besty, nviol, vx, vy, vv = _sep(cx, cy, th, m, L, nb, eps, fund, tol, maxper)
    pts = []
    for i in range(len(cx)):
        for k in range(nviol[i]):
            pts.append((vv[i, k], vx[i, k], vy[i, k]))
    mx = bestv.max() if len(bestv) else 0.0
    return mx, pts
