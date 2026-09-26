import numpy as np
from numba import njit, prange
import math

@njit(cache=True)
def build_buckets(px, py, L, nb):
    bs = L / nb
    cnt = np.zeros(nb * nb + 1, np.int64)
    bid = np.empty(len(px), np.int64)
    for i in range(len(px)):
        a = int((px[i] + L / 2) / bs); b = int((py[i] + L / 2) / bs)
        a = min(max(a, 0), nb - 1); b = min(max(b, 0), nb - 1)
        bid[i] = a * nb + b
        cnt[bid[i] + 1] += 1
    for k in range(nb * nb):
        cnt[k + 1] += cnt[k]
    idx = np.empty(len(px), np.int64)
    fill = cnt[:-1].copy()
    for i in range(len(px)):
        idx[fill[bid[i]]] = i
        fill[bid[i]] += 1
    return cnt, idx

@njit(parallel=True, cache=True)
def charges(cx, cy, th, px, py, pw, start, idx, L, nb, half):
    bs = L / nb
    out = np.zeros(len(cx))
    R = half * 1.41422 + 1e-9
    for k in prange(len(cx)):
        c = math.cos(th[k]); s = math.sin(th[k])
        i0 = max(0, int((cx[k] - R + L / 2) / bs)); i1 = min(nb - 1, int((cx[k] + R + L / 2) / bs))
        j0 = max(0, int((cy[k] - R + L / 2) / bs)); j1 = min(nb - 1, int((cy[k] + R + L / 2) / bs))
        acc = 0.0
        for bi in range(i0, i1 + 1):
            for bj in range(j0, j1 + 1):
                b = bi * nb + bj
                for t in range(start[b], start[b + 1]):
                    q = idx[t]
                    dx = px[q] - cx[k]; dy = py[q] - cy[k]
                    u = dx * c + dy * s; v = -dx * s + dy * c
                    if abs(u) < half and abs(v) < half:
                        acc += pw[q]
        out[k] = acc
    return out

class PointMeasure:
    def __init__(self, px, py, pw, L, nb=None):
        self.px = np.ascontiguousarray(px, dtype=np.float64)
        self.py = np.ascontiguousarray(py, dtype=np.float64)
        self.pw = np.ascontiguousarray(pw, dtype=np.float64)
        self.L = L
        self.nb = nb or max(1, int(L / 0.25))
        self.start, self.idx = build_buckets(self.px, self.py, L, self.nb)
    def charge(self, cx, cy, th, half=0.5):
        cx = np.ascontiguousarray(cx, dtype=np.float64); cy = np.ascontiguousarray(cy, dtype=np.float64)
        th = np.ascontiguousarray(th, dtype=np.float64)
        return charges(cx, cy, th, self.px, self.py, self.pw, self.start, self.idx, self.L, self.nb, half)
