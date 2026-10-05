"""Exact arrangement sweep (floating point) for minimum charge at a fixed core angle.

Charge = sum of signed weights of CLOSED boxes (rotated centre coords) containing the
centre.  Minimum is taken over open cells of the arrangement (valid for monotone
feature systems with closed cores).  Centre domain: union over the slab of the rotated
legal square (conservative superset).
"""
import numpy as np
import numba as nb

@nb.njit(cache=True)
def _apply(t, d, n, p, val):
    t[p] += val
    if p < n:
        d[p] += val

@nb.njit(cache=True)
def _build(t, d, n, p):
    while p > 1:
        p >>= 1
        a = t[2 * p]; b = t[2 * p + 1]
        t[p] = (a if a < b else b) + d[p]

@nb.njit(cache=True)
def _push(t, d, n, h, p):
    for s in range(h, 0, -1):
        i = p >> s
        if d[i] != 0.0:
            _apply(t, d, n, 2 * i, d[i])
            _apply(t, d, n, 2 * i + 1, d[i])
            d[i] = 0.0

@nb.njit(cache=True)
def _inc(t, d, n, l, r, val):
    # [l, r)
    l += n; r += n
    l0 = l; r0 = r
    while l < r:
        if l & 1:
            _apply(t, d, n, l, val); l += 1
        if r & 1:
            r -= 1; _apply(t, d, n, r, val)
        l >>= 1; r >>= 1
    _build(t, d, n, l0)
    _build(t, d, n, r0 - 1)

@nb.njit(cache=True)
def _query(t, d, n, h, l, r):
    l += n; r += n
    _push(t, d, n, h, l)
    _push(t, d, n, h, r - 1)
    res = 1e300; arg = -1
    while l < r:
        if l & 1:
            if t[l] < res:
                res = t[l]; arg = l
            l += 1
        if r & 1:
            r -= 1
            if t[r] < res:
                res = t[r]; arg = r
        l >>= 1; r >>= 1
    return res, arg

@nb.njit(cache=True)
def _leafval(t, d, n, h, leaf):
    p = leaf + n
    _push(t, d, n, h, p)
    return t[p]

@nb.njit(cache=True)
def sweep_min(u0, u1, v0, v1, w, vcoords, cu_lo, cu_hi, lo_a, lo_b, hi_a, hi_b, nlegal):
    nbx = u0.shape[0]
    V = vcoords.shape[0]
    nvalid = V - 1
    n = 1
    h = 0
    while n < nvalid:
        n *= 2
        h += 1
    t = np.zeros(2 * n)
    d = np.zeros(n)
    for i in range(nvalid, n):
        t[n + i] = 1e300
    for p in range(n - 1, 0, -1):
        a = t[2 * p]; b = t[2 * p + 1]
        t[p] = a if a < b else b
    ev = np.empty(2 * nbx)
    typ = np.empty(2 * nbx, dtype=np.int64)
    idx = np.empty(2 * nbx, dtype=np.int64)
    for i in range(nbx):
        ev[2 * i] = u0[i]; typ[2 * i] = 0; idx[2 * i] = i
        ev[2 * i + 1] = u1[i]; typ[2 * i + 1] = 1; idx[2 * i + 1] = i
    order = np.argsort(ev, kind='mergesort')
    vl = np.searchsorted(vcoords, v0)
    vr = np.searchsorted(vcoords, v1)
    best = 1e300; bu = 0.0; bv = 0.0
    k = 0
    n_ev = 2 * nbx
    pts3 = np.empty(4)
    while k < n_ev:
        e = ev[order[k]]
        j = k
        while j < n_ev and ev[order[j]] == e:
            tt = order[j]
            b = idx[tt]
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
            bu = 0.5 * (sa + sb)
            bl = 1e300; bestleaf = li
            for leaf in range(li, ri + 1):
                s_ = _leafval(t, d, n, h, leaf)
                if s_ < bl:
                    bl = s_; bestleaf = leaf
            cvl = vcoords[bestleaf]; cvr = vcoords[bestleaf + 1]
            m1 = cvl if cvl > lo else lo
            m2_ = cvr if cvr < hi else hi
            bv = 0.5 * (m1 + m2_)
    return best, bu, bv

@nb.njit(cache=True)
def sweep_multi(u0, u1, v0, v1, w, vcoords, cu_lo, cu_hi, lo_a, lo_b, hi_a, hi_b, nlegal, thr, K, mindist):
    nbx = u0.shape[0]
    V = vcoords.shape[0]
    nvalid = V - 1
    n = 1
    h = 0
    while n < nvalid:
        n *= 2
        h += 1
    t = np.zeros(2 * n)
    d = np.zeros(n)
    for i in range(nvalid, n):
        t[n + i] = 1e300
    for p in range(n - 1, 0, -1):
        a = t[2 * p]; b = t[2 * p + 1]
        t[p] = a if a < b else b
    ev = np.empty(2 * nbx)
    typ = np.empty(2 * nbx, dtype=np.int64)
    idx = np.empty(2 * nbx, dtype=np.int64)
    for i in range(nbx):
        ev[2 * i] = u0[i]; typ[2 * i] = 0; idx[2 * i] = i
        ev[2 * i + 1] = u1[i]; typ[2 * i + 1] = 1; idx[2 * i + 1] = i
    order = np.argsort(ev, kind='mergesort')
    vl = np.searchsorted(vcoords, v0)
    vr = np.searchsorted(vcoords, v1)
    vals = np.full(K, 1e300); cus = np.zeros(K); cvs = np.zeros(K)
    cb = np.zeros((K, 4))
    k = 0
    n_ev = 2 * nbx
    pts3 = np.empty(4)
    while k < n_ev:
        e = ev[order[k]]
        j = k
        while j < n_ev and ev[order[j]] == e:
            tt = order[j]
            b = idx[tt]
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
        wi = 0
        for q in range(K):
            if vals[q] > vals[wi]:
                wi = q
        if val < thr or val < vals[wi]:
            cu_m = 0.5 * (sa + sb)
            near = -1
            for q in range(K):
                if vals[q] < 1e299 and abs(cus[q] - cu_m) < mindist:
                    near = q
                    break
            if near >= 0:
                if val >= vals[near]:
                    continue
                slot = near
            else:
                if val >= vals[wi]:
                    continue
                slot = wi
            bl = 1e300; bestleaf = li
            for leaf in range(li, ri + 1):
                s_ = _leafval(t, d, n, h, leaf)
                if s_ < bl:
                    bl = s_; bestleaf = leaf
            cvl = vcoords[bestleaf]; cvr = vcoords[bestleaf + 1]
            m1 = cvl if cvl > lo else lo
            m2_ = cvr if cvr < hi else hi
            vals[slot] = val; cus[slot] = cu_m; cvs[slot] = 0.5 * (m1 + m2_)
            cb[slot, 0] = sa; cb[slot, 1] = sb; cb[slot, 2] = cvl; cb[slot, 3] = cvr
    return vals, cus, cvs, cb

def legal_lines(L, th, r):
    """Rotated legal square: world (x,y)=R(th)(cu,cv) in [r,L-r]^2.
    x = c*cu - s*cv ; y = s*cu + c*cv.  For th in [0,pi/2): s>=0,c>0.
    Constraints on cv given cu:  from x: cv <= (c*cu - r)/s , cv >= (c*cu-(L-r))/s  (if s>0)
    from y: cv >= (r - s*cu)/c , cv <= (L-r - s*cu)/c."""
    c, s = np.cos(th), np.sin(th)
    lo_a = []; lo_b = []; hi_a = []; hi_b = []
    lo_a.append(-s / c); lo_b.append(r / c)
    hi_a.append(-s / c); hi_b.append((L - r) / c)
    if s > 1e-15:
        hi_a.append(c / s); hi_b.append(-r / s)
        lo_a.append(c / s); lo_b.append(-(L - r) / s)
    # cu range: legal square corners
    corners = np.array([[r, r], [L - r, r], [r, L - r], [L - r, L - r]])
    cu = c * corners[:, 0] + s * corners[:, 1]
    return (np.array(lo_a), np.array(lo_b), np.array(hi_a), np.array(hi_b), cu.min(), cu.max())

from itertools import combinations

def mobius_terms(nsites, rule):
    """rule: function(frozenset of local indices)->0/1 monotone. returns list of (subset tuple, coeff)."""
    subsets = []
    for k in range(1, nsites + 1):
        subsets.extend(combinations(range(nsites), k))
    val = {(): rule(frozenset())}
    for S in subsets:
        val[S] = rule(frozenset(S))
    out = []
    for S in subsets:
        m = 0
        for k in range(0, len(S) + 1):
            for U in combinations(S, k):
                m += (-1) ** (len(S) - len(U)) * val[U]
        if m != 0:
            out.append((S, m))
    return out

class FeatureSystem:
    """features: list of dict(sites=[global site idx...] (one image), rule=('thr',k,coeffs) ), weight per image"""
    def __init__(self, xy):
        self.xy = np.asarray(xy, float)
        self.imgs = []   # (sites tuple, terms list, feature id)
        self.fid = []
        self._cache = {}

    def add_image(self, sites, k, coeffs, fid):
        key = (len(sites), k, tuple(coeffs))
        if key not in self._cache:
            n = len(sites)
            self._cache[key] = mobius_terms(n, lambda T: 1 if sum(coeffs[i] for i in T) >= k else 0)
        self.imgs.append((tuple(sites), self._cache[key]))
        self.fid.append(fid)

    def boxes(self, th, b, weights):
        """weights per feature id. returns arrays u0,u1,v0,v1,w."""
        c, s = np.cos(th), np.sin(th)
        u = c * self.xy[:, 0] + s * self.xy[:, 1]
        v = -s * self.xy[:, 0] + c * self.xy[:, 1]
        U0 = []; U1 = []; V0 = []; V1 = []; W = []
        for (sites, terms), f in zip(self.imgs, self.fid):
            wf = weights.get(f, 0.0)
            if wf == 0:
                continue
            su = u[list(sites)]; sv = v[list(sites)]
            for S, m in terms:
                idx = list(S)
                a0 = su[idx].max() - b; a1 = su[idx].min() + b
                c0 = sv[idx].max() - b; c1 = sv[idx].min() + b
                if a0 <= a1 and c0 <= c1:
                    U0.append(a0); U1.append(a1); V0.append(c0); V1.append(c1); W.append(m * wf)
        return (np.array(U0), np.array(U1), np.array(V0), np.array(V1), np.array(W, float))

def min_charge(fs, weights, L, th, b, r):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    val, bu, bv = sweep_min(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a))
    c, s = np.cos(th), np.sin(th)
    x = c * bu - s * bv; y = s * bu + c * bv
    return val, (x, y, th)


def add_sentinel(u0, u1, v0, v1, w, culo, cuhi):
    return (np.concatenate([u0, [culo - 1.0]]), np.concatenate([u1, [cuhi + 1.0]]),
            np.concatenate([v0, [-1e8]]), np.concatenate([v1, [1e8]]), np.concatenate([w, [0.0]]))

def multi_charge(fs, weights, L, th, b, r, thr=1.0, K=8, mindist=0.05):
    u0, u1, v0, v1, w = fs.boxes(th, b, weights)
    lo_a, lo_b, hi_a, hi_b, culo, cuhi = legal_lines(L, th, r)
    u0, u1, v0, v1, w = add_sentinel(u0, u1, v0, v1, w, culo, cuhi)
    vc = np.unique(np.concatenate([v0, v1, [-1e9, 1e9]]))
    vals, cus, cvs, cb = sweep_multi(u0, u1, v0, v1, w, vc, culo, cuhi, lo_a, lo_b, hi_a, hi_b, len(lo_a), thr, K, mindist)
    out = []
    for val, cell in zip(vals, cb):
        if val < 1e299:
            p = legal_point_in_cell(cell, th, L, r)
            if p is not None:
                out.append((val, p))
    out.sort(key=lambda t: t[0])
    return out


def _finalize(fs):
    """Build vectorised term arrays for fast box generation."""
    rows_sites = []; coeffs = []; fids = []
    for (sites, terms), f in zip(fs.imgs, fs.fid):
        for S, m in terms:
            rows_sites.append([sites[i] for i in S]); coeffs.append(m); fids.append(f)
    T = len(rows_sites)
    smax = max(len(r) for r in rows_sites) if T else 1
    arr = np.full((T, smax), -1, dtype=np.int64)
    for i, r in enumerate(rows_sites):
        arr[i, :len(r)] = r
    fs._T_sites = arr
    fs._T_valid = arr >= 0
    fs._T_coeff = np.array(coeffs, float)
    fs._T_fid = np.array(fids, dtype=np.int64)
    fs._T_n = len(fs.imgs)

def fast_boxes(fs, th, b, weights):
    if getattr(fs, '_T_n', -1) != len(fs.imgs):
        _finalize(fs)
    nf = int(fs._T_fid.max()) + 1 if len(fs._T_fid) else 0
    if isinstance(weights, dict):
        wv = np.zeros(nf)
        for k, v in weights.items():
            if k < nf:
                wv[k] = v
    else:
        wv = np.asarray(weights, float)
    wt = fs._T_coeff * wv[fs._T_fid]
    sel = wt != 0
    A = fs._T_sites[sel]; V = fs._T_valid[sel]; wt = wt[sel]
    c, s = np.cos(th), np.sin(th)
    u = c * fs.xy[:, 0] + s * fs.xy[:, 1]
    v = -s * fs.xy[:, 0] + c * fs.xy[:, 1]
    Au = u[np.where(V, A, 0)]; Av = v[np.where(V, A, 0)]
    umax = np.where(V, Au, -np.inf).max(1); umin = np.where(V, Au, np.inf).min(1)
    vmax = np.where(V, Av, -np.inf).max(1); vmin = np.where(V, Av, np.inf).min(1)
    u0 = umax - b; u1 = umin + b; v0 = vmax - b; v1 = vmin + b
    ok = (u0 <= u1) & (v0 <= v1)
    return u0[ok], u1[ok], v0[ok], v1[ok], wt[ok]

FeatureSystem.boxes = lambda self, th, b, weights: fast_boxes(self, th, b, weights)


def legal_point_in_cell(cell, th, L, r, box=None, forbid=None, b=None, n=7, conservative=True):
    """Return a placement representing the open arrangement cell `cell`=(sa,sb,vl,vr)
    (rotated coords) that intersects the closed legal centre region.  Prefers a legal
    interior point; if the legal part of the cell has no interior sample, returns a point
    of the open cell next to the legal region (possibly illegal by ~1e-12), which is the
    conservative choice for certificate construction.  None if the cell misses the region."""
    c, s = np.cos(th), np.sin(th)
    sa, sb, vl, vr = cell
    xl, xh, yl, yh = r, L - r, r, L - r
    if box is not None:
        xl = max(xl, box[0]); xh = min(xh, box[1]); yl = max(yl, box[2]); yh = min(yh, box[3])
    fr = np.linspace(0.02, 0.98, n)
    def ok_forbid(cu, cv):
        if forbid is None or not len(forbid):
            return True
        fu = c * forbid[:, 0] + s * forbid[:, 1] - cu; fv = -s * forbid[:, 0] + c * forbid[:, 1] - cv
        return not np.any((np.abs(fu) < 0.5) & (np.abs(fv) < 0.5))
    for a in fr:
        for bb in fr:
            cu = sa + a * (sb - sa); cv = vl + bb * (vr - vl)
            x = c * cu - s * cv; y = s * cu + c * cv
            if xl <= x <= xh and yl <= y <= yh and ok_forbid(cu, cv):
                return (x, y, th)
    if not conservative:
        return None
    # clip the cell rectangle by the legal square (world constraints) in rotated coords
    poly = [(sa, vl), (sb, vl), (sb, vr), (sa, vr)]
    def clip(poly, f):
        out = []
        for i in range(len(poly)):
            P = poly[i]; Q = poly[(i + 1) % len(poly)]
            fp = f(*P); fq = f(*Q)
            if fp >= 0:
                out.append(P)
            if (fp >= 0) != (fq >= 0):
                tt = fp / (fp - fq)
                out.append((P[0] + tt * (Q[0] - P[0]), P[1] + tt * (Q[1] - P[1])))
        return out
    eps = 1e-12
    for f in [lambda u, v: (c * u - s * v) - xl + eps, lambda u, v: xh - (c * u - s * v) + eps,
              lambda u, v: (s * u + c * v) - yl + eps, lambda u, v: yh - (s * u + c * v) + eps]:
        poly = clip(poly, f)
        if not poly:
            return None
    cu = sum(p[0] for p in poly) / len(poly); cv = sum(p[1] for p in poly) / len(poly)
    # nudge strictly into the open cell
    mcu = 0.5 * (sa + sb); mcv = 0.5 * (vl + vr)
    cu = cu + 1e-9 * (mcu - cu); cv = cv + 1e-9 * (mcv - cv)
    if not (sa < cu < sb and vl < cv < vr):
        cu = min(max(cu, sa + 1e-15 * max(1, abs(sa))), sb - 1e-15 * max(1, abs(sb)))
        cv = min(max(cv, vl + 1e-15 * max(1, abs(vl))), vr - 1e-15 * max(1, abs(vr)))
    if not ok_forbid(cu, cv):
        return None
    return (c * cu - s * cv, s * cu + c * cv, th)


# =====================================================================================================
# fa-perf C: exact (bit-identical) accelerations of the per-interval sweep.  Switch off with FAST_SWEEP=0.
#  (1) fast_boxes: the weight-dependent selection (wt, sel, term sites) is computed once per weight dict
#      (not once per interval/class); the per-term extremes of the rotated site coordinates are computed
#      by a numba loop.  Same float operations (c*x + s*y, (-s)*x + c*y, max/min, -b/+b), same order.
#  (2) boxes_vc: boxes and the sorted unique v-coordinates (np.unique) depend on (weights, theta, b) only,
#      not on the class box; they are cached for the last few (weights, theta, b) keys and shared by the
#      classes of one iteration (the callers visit the intervals interval-major).
#  (3) sweep_multi_fast: sweep_multi with the leaf loop (argmin leaf of the cell range, pushing lazy
#      values down every leaf path) replaced by one top-down level pass that performs exactly the same
#      pushes (each ancestor of the range once, parents before children, same operands) followed by a
#      linear scan (first strict minimum).  The tree state and all outputs are identical.
#  (4) legal_point_in_cell: the 7x7 grid search in numba (same arithmetic); the clipping fallback stays
#      in Python (the original function is called when the grid finds no legal point).
# =====================================================================================================
import os as _os
from collections import OrderedDict as _OD

FAST_SWEEP = _os.environ.get('FAST_SWEEP', '1') == '1'
_fast_boxes_orig = fast_boxes
_WPREP = {'W': None, 'fs': None, 'data': None}


def _weights_prep(fs, weights):
    if _WPREP['W'] is weights and _WPREP['fs'] is fs:
        return _WPREP['data']
    if getattr(fs, '_T_n', -1) != len(fs.imgs):
        _finalize(fs)
    nf = int(fs._T_fid.max()) + 1 if len(fs._T_fid) else 0
    wv = np.zeros(nf)
    for k, v in weights.items():
        if k < nf:
            wv[k] = v
    wt = fs._T_coeff * wv[fs._T_fid]
    sel = wt != 0
    A = np.ascontiguousarray(fs._T_sites[sel]); nv = fs._T_valid[sel].sum(1).astype(np.int64); wt = np.ascontiguousarray(wt[sel])
    if getattr(fs, '_xs', None) is None:
        fs._xs = np.ascontiguousarray(fs.xy[:, 0]); fs._ys = np.ascontiguousarray(fs.xy[:, 1])
    data = (A, nv, wt)
    _WPREP.update(W=weights, fs=fs, data=data)
    return data


@nb.njit(cache=True)
def _boxes_nb(A, nv, wt, xs, ys, c, s, b):
    ns = xs.shape[0]
    u = np.empty(ns); v = np.empty(ns)
    for i in range(ns):
        u[i] = c * xs[i] + s * ys[i]
        v[i] = -s * xs[i] + c * ys[i]
    m = A.shape[0]
    o0 = np.empty(m); o1 = np.empty(m); o2 = np.empty(m); o3 = np.empty(m); ow = np.empty(m)
    cnt = 0
    for i in range(m):
        s0 = A[i, 0]
        umx = u[s0]; umn = umx; vmx = v[s0]; vmn = vmx
        for q in range(1, nv[i]):
            sq = A[i, q]
            x = u[sq]
            if x > umx:
                umx = x
            if x < umn:
                umn = x
            y = v[sq]
            if y > vmx:
                vmx = y
            if y < vmn:
                vmn = y
        a0 = umx - b; a1 = umn + b; c0 = vmx - b; c1 = vmn + b
        if a0 <= a1 and c0 <= c1:
            o0[cnt] = a0; o1[cnt] = a1; o2[cnt] = c0; o3[cnt] = c1; ow[cnt] = wt[i]
            cnt += 1
    return o0[:cnt].copy(), o1[:cnt].copy(), o2[:cnt].copy(), o3[:cnt].copy(), ow[:cnt].copy()


def fast_boxes2(fs, th, b, weights):
    if not FAST_SWEEP or not isinstance(weights, dict):
        return _fast_boxes_orig(fs, th, b, weights)
    A, nv, wt = _weights_prep(fs, weights)
    c, s = np.cos(th), np.sin(th)
    return _boxes_nb(A, nv, wt, fs._xs, fs._ys, float(c), float(s), float(b))


FeatureSystem.boxes = lambda self, th, b, weights: fast_boxes2(self, th, b, weights)

_BOXC = _OD()
_BOXC_MAX = int(_os.environ.get('BOXC_MAX', '8'))


def boxes_vc(fs, th, b, W):
    """(u0, u1, v0, v1, w, vc) with vc = np.unique(v0 u v1 u {+-1e8 (sentinel), +-1e9}), cached per (W, theta, b)"""
    key = (id(fs), th, b)
    ent = _BOXC.get(key)
    if ent is not None and ent[0] is W and ent[1] is fs:
        _BOXC.move_to_end(key)
        return ent[2]
    u0, u1, v0, v1, w = fs.boxes(th, b, W)
    vc = np.unique(np.concatenate([v0, v1, [-1e8, 1e8, -1e9, 1e9]]))
    data = (u0, u1, v0, v1, w, vc)
    _BOXC[key] = (W, fs, data)
    _BOXC.move_to_end(key)
    while len(_BOXC) > _BOXC_MAX:
        _BOXC.popitem(last=False)
    return data


@nb.njit(cache=True)
def _leaf_argmin(t, d, n, h, li, ri):
    for s_ in range(h, 0, -1):
        a = (li + n) >> s_; e = (ri + n) >> s_
        for i in range(a, e + 1):
            if d[i] != 0.0:
                _apply(t, d, n, 2 * i, d[i])
                _apply(t, d, n, 2 * i + 1, d[i])
                d[i] = 0.0
    bl = 1e300; best = li
    for leaf in range(li, ri + 1):
        x = t[n + leaf]
        if x < bl:
            bl = x; best = leaf
    return bl, best


@nb.njit(cache=True)
def sweep_multi_fast(u0, u1, v0, v1, w, vcoords, cu_lo, cu_hi, lo_a, lo_b, hi_a, hi_b, nlegal, thr, K, mindist):
    nbx = u0.shape[0]
    V = vcoords.shape[0]
    nvalid = V - 1
    n = 1
    h = 0
    while n < nvalid:
        n *= 2
        h += 1
    t = np.zeros(2 * n)
    d = np.zeros(n)
    for i in range(nvalid, n):
        t[n + i] = 1e300
    for p in range(n - 1, 0, -1):
        a = t[2 * p]; b = t[2 * p + 1]
        t[p] = a if a < b else b
    ev = np.empty(2 * nbx)
    typ = np.empty(2 * nbx, dtype=np.int64)
    idx = np.empty(2 * nbx, dtype=np.int64)
    for i in range(nbx):
        ev[2 * i] = u0[i]; typ[2 * i] = 0; idx[2 * i] = i
        ev[2 * i + 1] = u1[i]; typ[2 * i + 1] = 1; idx[2 * i + 1] = i
    order = np.argsort(ev, kind='mergesort')
    vl = np.searchsorted(vcoords, v0)
    vr = np.searchsorted(vcoords, v1)
    vals = np.full(K, 1e300); cus = np.zeros(K); cvs = np.zeros(K)
    cb = np.zeros((K, 4))
    k = 0
    n_ev = 2 * nbx
    pts3 = np.empty(4)
    while k < n_ev:
        e = ev[order[k]]
        j = k
        while j < n_ev and ev[order[j]] == e:
            tt = order[j]
            b = idx[tt]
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
        wi = 0
        for q in range(K):
            if vals[q] > vals[wi]:
                wi = q
        if val < thr or val < vals[wi]:
            cu_m = 0.5 * (sa + sb)
            near = -1
            for q in range(K):
                if vals[q] < 1e299 and abs(cus[q] - cu_m) < mindist:
                    near = q
                    break
            if near >= 0:
                if val >= vals[near]:
                    continue
                slot = near
            else:
                if val >= vals[wi]:
                    continue
                slot = wi
            bl, bestleaf = _leaf_argmin(t, d, n, h, li, ri)
            cvl = vcoords[bestleaf]; cvr = vcoords[bestleaf + 1]
            m1 = cvl if cvl > lo else lo
            m2_ = cvr if cvr < hi else hi
            vals[slot] = val; cus[slot] = cu_m; cvs[slot] = 0.5 * (m1 + m2_)
            cb[slot, 0] = sa; cb[slot, 1] = sb; cb[slot, 2] = cvl; cb[slot, 3] = cvr
    return vals, cus, cvs, cb


_LP_FR = np.linspace(0.02, 0.98, 7)


@nb.njit(cache=True)
def _grid_point_nb(sa, sb, vl, vr, c, s, xl, xh, yl, yh, fr):
    for ia in range(fr.shape[0]):
        a = fr[ia]
        for ib in range(fr.shape[0]):
            bb = fr[ib]
            cu = sa + a * (sb - sa); cv = vl + bb * (vr - vl)
            x = c * cu - s * cv; y = s * cu + c * cv
            if xl <= x and x <= xh and yl <= y and y <= yh:
                return True, x, y
    return False, 0.0, 0.0


def legal_point_in_cell_fast(cell, th, L, r, box=None, forbid=None, b=None, n=7, conservative=True):
    """legal_point_in_cell with the grid search in numba (identical result); other cases: the original"""
    if not FAST_SWEEP or forbid is not None or n != 7:
        return legal_point_in_cell(cell, th, L, r, box=box, forbid=forbid, b=b, n=n, conservative=conservative)
    c, s = np.cos(th), np.sin(th)
    sa, sb, vl, vr = cell
    xl, xh, yl, yh = r, L - r, r, L - r
    if box is not None:
        xl = max(xl, box[0]); xh = min(xh, box[1]); yl = max(yl, box[2]); yh = min(yh, box[3])
    ok, x, y = _grid_point_nb(float(sa), float(sb), float(vl), float(vr), float(c), float(s), float(xl), float(xh),
                              float(yl), float(yh), _LP_FR)
    if ok:
        return (np.float64(x), np.float64(y), th)
    return legal_point_in_cell(cell, th, L, r, box=box, forbid=forbid, b=b, n=n, conservative=conservative)


# ---- (5) shared event order: the box events of (W, theta, b) are sorted once (stable) and reused by every class;
# the two sentinel events of a class are merged in at their stable positions (after all equal keys, as the
# sentinel has the largest index in the original concatenation).  Same event sequence => identical sweep.
FAST_EVORD = _os.environ.get('FAST_EVORD', '1') == '1'


def boxes_ev(fs, th, b, W):
    """boxes_vc plus the stably sorted box events (keys, event ids) and the v-index ranges of the boxes (cached)"""
    key = (id(fs), th, b)
    data = boxes_vc(fs, th, b, W)
    ent = _BOXC.get(key)
    if len(ent) > 3:
        return ent[3]
    u0, u1, v0, v1, w, vc = data
    nbx = len(u0)
    ev = np.empty(2 * nbx); ev[0::2] = u0; ev[1::2] = u1
    order = np.argsort(ev, kind='stable').astype(np.int64)
    pre = (np.ascontiguousarray(ev[order]), order, np.searchsorted(vc, v0).astype(np.int64), np.searchsorted(vc, v1).astype(np.int64), w, vc)
    _BOXC[key] = ent + (pre,)
    return pre


@nb.njit(cache=True)
def sweep_multi_pre(evs_b, ord_b, vl_b, vr_b, w_b, vcoords, cu_lo, cu_hi, lo_a, lo_b, hi_a, hi_b, nlegal, thr, K, mindist):
    nb_ = w_b.shape[0]
    s0 = cu_lo - 1.0; s1 = cu_hi + 1.0
    n_ev = 2 * nb_ + 2
    evs = np.empty(n_ev); ords = np.empty(n_ev, np.int64)
    p1 = np.searchsorted(evs_b, s0, 'right'); p2 = np.searchsorted(evs_b, s1, 'right')
    q = 0
    for i in range(2 * nb_ + 1):
        if i == p1:
            evs[q] = s0; ords[q] = 2 * nb_; q += 1
        if i == p2:
            evs[q] = s1; ords[q] = 2 * nb_ + 1; q += 1
        if i < 2 * nb_:
            evs[q] = evs_b[i]; ords[q] = ord_b[i]; q += 1
    vl = np.empty(nb_ + 1, np.int64); vr = np.empty(nb_ + 1, np.int64); w = np.empty(nb_ + 1)
    for i in range(nb_):
        vl[i] = vl_b[i]; vr[i] = vr_b[i]; w[i] = w_b[i]
    vl[nb_] = np.searchsorted(vcoords, -1e8); vr[nb_] = np.searchsorted(vcoords, 1e8); w[nb_] = 0.0
    V = vcoords.shape[0]
    nvalid = V - 1
    n = 1
    h = 0
    while n < nvalid:
        n *= 2
        h += 1
    t = np.zeros(2 * n)
    d = np.zeros(n)
    for i in range(nvalid, n):
        t[n + i] = 1e300
    for p in range(n - 1, 0, -1):
        a = t[2 * p]; bb = t[2 * p + 1]
        t[p] = a if a < bb else bb
    vals = np.full(K, 1e300); cus = np.zeros(K); cvs = np.zeros(K)
    cb = np.zeros((K, 4))
    k = 0
    pts3 = np.empty(4)
    while k < n_ev:
        e = evs[k]
        j = k
        while j < n_ev and evs[j] == e:
            tt = ords[j]
            b = tt >> 1
            if vr[b] > vl[b]:
                if (tt & 1) == 0:
                    _inc(t, d, n, vl[b], vr[b], w[b])
                else:
                    _inc(t, d, n, vl[b], vr[b], -w[b])
            j += 1
        k = j
        if k >= n_ev:
            break
        enext = evs[k]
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
            for qq in range(nlegal):
                vlo = lo_a[qq] * cu + lo_b[qq]
                if vlo > l_:
                    l_ = vlo
                vhi = hi_a[qq] * cu + hi_b[qq]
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
        wi = 0
        for qq in range(K):
            if vals[qq] > vals[wi]:
                wi = qq
        if val < thr or val < vals[wi]:
            cu_m = 0.5 * (sa + sb)
            near = -1
            for qq in range(K):
                if vals[qq] < 1e299 and abs(cus[qq] - cu_m) < mindist:
                    near = qq
                    break
            if near >= 0:
                if val >= vals[near]:
                    continue
                slot = near
            else:
                if val >= vals[wi]:
                    continue
                slot = wi
            bl, bestleaf = _leaf_argmin(t, d, n, h, li, ri)
            cvl = vcoords[bestleaf]; cvr = vcoords[bestleaf + 1]
            m1 = cvl if cvl > lo else lo
            m2_ = cvr if cvr < hi else hi
            vals[slot] = val; cus[slot] = cu_m; cvs[slot] = 0.5 * (m1 + m2_)
            cb[slot, 0] = sa; cb[slot, 1] = sb; cb[slot, 2] = cvl; cb[slot, 3] = cvr
    return vals, cus, cvs, cb
