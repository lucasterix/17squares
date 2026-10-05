"""Float sweep that reports the EXTENT of the low-charge region (numerical proposal only).

For a fixed core angle, returns the world bounding box of all centre positions in the legal
region whose charge is <= thr (union over x-slabs of the rotated arrangement; within a slab the
v-range between the lowest and highest leaf with value <= thr, clipped to the legal range).
Used by bnb.py to propose domain reductions; every reduction is certified separately (the
cut-away pieces become B&B children that must be excluded exactly)."""
import numpy as np
import numba as nb
from sweep import _inc, _query, _leafval, add_sentinel
from anchor_lp import box_lines


@nb.njit(cache=True)
def sweep_extent(u0, u1, v0, v1, w, vcoords, cu_lo, cu_hi, lo_a, lo_b, hi_a, hi_b, nlegal, thr, c, s):
    nbx = u0.shape[0]
    V = vcoords.shape[0]
    nvalid = V - 1
    n = 1; h = 0
    while n < nvalid:
        n *= 2; h += 1
    t = np.zeros(2 * n); d = np.zeros(n)
    for i in range(nvalid, n):
        t[n + i] = 1e300
    for p in range(n - 1, 0, -1):
        a = t[2 * p]; b = t[2 * p + 1]
        t[p] = a if a < b else b
    ev = np.empty(2 * nbx); typ = np.empty(2 * nbx, dtype=np.int64); idx = np.empty(2 * nbx, dtype=np.int64)
    for i in range(nbx):
        ev[2 * i] = u0[i]; typ[2 * i] = 0; idx[2 * i] = i
        ev[2 * i + 1] = u1[i]; typ[2 * i + 1] = 1; idx[2 * i + 1] = i
    order = np.argsort(ev, kind='mergesort')
    vl = np.searchsorted(vcoords, v0); vr = np.searchsorted(vcoords, v1)
    xmin = 1e300; xmax = -1e300; ymin = 1e300; ymax = -1e300; best = 1e300
    k = 0; n_ev = 2 * nbx
    pts3 = np.empty(4)
    while k < n_ev:
        e = ev[order[k]]
        j = k
        while j < n_ev and ev[order[j]] == e:
            tt = order[j]; b = idx[tt]
            if vr[b] > vl[b]:
                if typ[tt] == 0:
                    _inc(t, d, n, vl[b], vr[b], w[b])
                else:
                    _inc(t, d, n, vl[b], vr[b], -w[b])
            j += 1
        k = j
        if k >= n_ev:
            break
        enext = ev[order[k]]
        if enext <= cu_lo or e >= cu_hi:
            continue
        sa = e if e > cu_lo else cu_lo
        sb = enext if enext < cu_hi else cu_hi
        pts3[0] = sa; pts3[1] = sb; npt = 2
        if nlegal == 2:
            if lo_a[0] != lo_a[1]:
                kc = (lo_b[1] - lo_b[0]) / (lo_a[0] - lo_a[1])
                if kc > sa and kc < sb:
                    pts3[npt] = kc; npt += 1
            if hi_a[0] != hi_a[1]:
                kc = (hi_b[1] - hi_b[0]) / (hi_a[0] - hi_a[1])
                if kc > sa and kc < sb:
                    pts3[npt] = kc; npt += 1
        lo = 1e300; hi = -1e300
        for pi in range(npt):
            cu = pts3[pi]
            l_ = -1e300; h_ = 1e300
            for q in range(nlegal):
                vlo = lo_a[q] * cu + lo_b[q]
                if vlo > l_:
                    l_ = vlo
                vhi = hi_a[q] * cu + hi_b[q]
                if vhi < h_:
                    h_ = vhi
            if l_ < lo:
                lo = l_
            if h_ > hi:
                hi = h_
        if lo > hi:
            continue
        li = np.searchsorted(vcoords, lo, 'right') - 1
        ri = np.searchsorted(vcoords, hi, 'left') - 1
        if li < 0:
            li = 0
        if ri > nvalid - 1:
            ri = nvalid - 1
        if ri < li:
            continue
        val, node = _query(t, d, n, h, li, ri + 1)
        if val < best:
            best = val
        if val > thr:
            continue
        first = -1; last = -1
        for leaf in range(li, ri + 1):
            if _leafval(t, d, n, h, leaf) <= thr:
                if first < 0:
                    first = leaf
                last = leaf
        va = vcoords[first] if vcoords[first] > lo else lo
        vb = vcoords[last + 1] if vcoords[last + 1] < hi else hi
        for cu in (sa, sb):
            for vv in (va, vb):
                x = c * cu - s * vv; y = s * cu + c * vv
                if x < xmin:
                    xmin = x
                if x > xmax:
                    xmax = x
                if y < ymin:
                    ymin = y
                if y > ymax:
                    ymax = y
    return best, xmin, xmax, ymin, ymax


def extent(sysx, W, L, iv, box, mirror, thr):
    """(min value, world bbox of {charge <= thr}) for one interval (original coordinates)."""
    th = iv['theta']; b = iv['b']; r = iv['rf']
    bx = box
    if mirror:
        bx = (L - box[1], L - box[0], box[2], box[3])
    ll = box_lines(L, th, r, bx)
    if ll is None:
        return None
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = ll
    u0, u1, v0, v1, w = sysx.fs.boxes(th, b, W)
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    best, x0, x1, y0, y1 = sweep_extent(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr,
                                        np.cos(th), np.sin(th))
    if x0 > x1:
        return best, None
    if mirror:
        x0, x1 = L - x1, L - x0
    return best, (x0, x1, y0, y1)
