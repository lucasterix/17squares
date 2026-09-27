# engine_a.py -- PATH A exact minimum-charge engine (S8, our own implementation).
# Data: Kleddamag v1.1.0 certificate (MIT, Copyright (c) 2026 Kleddamag and contributors).
#
# Method (from the mathematics): the charge of a closed core K (side B, orientation theta_t,
# centre c) is F(c) = sum_images w * f_img(sites in K).  Each f_img is expanded by subset
# Moebius inversion  f(X) = sum_{S subset X} g(S)  (g computed by direct submask summation and
# verified on all X), so F(c) = sum_{img,S} w g(S) [all of S in K].  In rotated coordinates
# (u,v) = Rot(-theta)(c - centre) the event [all of S in K] is the open-cell-equivalent rectangle
#   (max_{p in S} u_p - B/2, min_{p in S} u_p + B/2) x (same in v).
# All coordinates are exact integers after scaling by 2*D*R*m; exact values are sorted once per
# axis, after which every rectangle end-point is a rank (order-preserving), so the rectangle
# generation, merging and sweep run on small integers (numba).
# Minimum: min over open grid cells meeting the interior of the rotated envelope polygon
# (= exact minimum over the closed envelope, by monotonicity of all rules), computed with a
# sqrt-decomposition range-add / range-min structure (not a segment tree).
import numpy as np
from numba import njit
from fractions import Fraction as Fr
from bisect import bisect_left, bisect_right
from math import lcm
import time

from cert_a import need, CertError

BIG = np.int64(1) << np.int64(62)


# ---------------------------------------------------------------- Moebius expansion
_mob_cache = {}


def rule_function(kind, coeff, k, winsets):
    n = len(coeff)
    if kind == 'win':
        wm = [sum(1 << j for j in W) for W in winsets]
        return lambda X: 1 if any((m & X) == m for m in wm) else 0
    return lambda X: 1 if sum(coeff[j] for j in range(n) if X >> j & 1) >= k else 0


def mobius_terms(kind, coeff, k, winsets):
    key = (kind, coeff, k, winsets)
    if key in _mob_cache:
        return _mob_cache[key]
    n = len(coeff)
    f = rule_function(kind, coeff, k, winsets)
    fv = [f(X) for X in range(1 << n)]
    terms = []
    for Smask in range(1 << n):
        tot = 0
        T = Smask
        pc = bin(Smask).count('1')
        while True:
            tot += (-1) ** ((pc - bin(T).count('1')) & 1) * fv[T]
            if T == 0:
                break
            T = (T - 1) & Smask
        if tot:
            terms.append((Smask, tot))
    # verification of the inversion on every capture pattern
    for X in range(1 << n):
        need(sum(c for (Sm, c) in terms if (Sm & ~X) == 0) == fv[X], 'Moebius inversion failed')
    need(fv[0] == 0, 'rule fires on empty capture')
    # monotonicity of the rule (needed for the boundary argument)
    for X in range(1 << n):
        for j in range(n):
            if not X >> j & 1:
                need(fv[X | (1 << j)] >= fv[X], 'rule not monotone')
    _mob_cache[key] = terms
    return terms


def build_terms(images):
    """Flatten all weighted images into arrays for the numba rectangle generator."""
    img_sites, img_n, t_img, t_mask, t_w = [], [], [], [], []
    absw = 0
    used_sites = set()
    for rec in images:
        oi, sites, kind, coeff, k, winsets, w = rec
        if w == 0:
            continue
        ii = len(img_sites)
        img_sites.append(list(sites) + [-1] * (8 - len(sites)))
        img_n.append(len(sites))
        used_sites.update(sites)
        for (Sm, c) in mobius_terms(kind, coeff, k, winsets):
            t_img.append(ii)
            t_mask.append(Sm)
            t_w.append(c * w)
            absw += abs(c * w)
    need(absw < 2 ** 62 // 4, 'weights too large for int64 sweep')
    return dict(img_sites=np.array(img_sites, np.int64), img_n=np.array(img_n, np.int64),
                t_img=np.array(t_img, np.int64), t_mask=np.array(t_mask, np.int64),
                t_w=np.array(t_w, np.int64), used_sites=sorted(used_sites), abs_weight=absw)


# ---------------------------------------------------------------- numba kernels
@njit(cache=True)
def gen_rects(img_sites, t_img, t_mask, t_w, xl, xr, yl, yr):
    nt = t_img.shape[0]
    rx0 = np.empty(nt, np.int64); rx1 = np.empty(nt, np.int64)
    ry0 = np.empty(nt, np.int64); ry1 = np.empty(nt, np.int64); rw = np.empty(nt, np.int64)
    cnt = 0
    for q in range(nt):
        im = t_img[q]; m = t_mask[q]
        a0 = -1; a1 = 1 << 40; b0 = -1; b1 = 1 << 40
        j = 0
        while m > 0:
            if m & 1:
                s = img_sites[im, j]
                if xl[s] > a0: a0 = xl[s]
                if xr[s] < a1: a1 = xr[s]
                if yl[s] > b0: b0 = yl[s]
                if yr[s] < b1: b1 = yr[s]
            m >>= 1
            j += 1
        if a0 < a1 and b0 < b1:
            rx0[cnt] = a0; rx1[cnt] = a1; ry0[cnt] = b0; ry1[cnt] = b1; rw[cnt] = t_w[q]
            cnt += 1
    return rx0[:cnt], rx1[:cnt], ry0[:cnt], ry1[:cnt], rw[:cnt]


@njit(cache=True)
def merge_rects(rx0, rx1, ry0, ry1, rw, NX, NY):
    n = rx0.shape[0]
    key = np.empty(n, np.int64)
    for i in range(n):
        key[i] = ((rx0[i] * NX + rx1[i]) * NY + ry0[i]) * NY + ry1[i]
    order = np.argsort(key, kind='mergesort')
    ox0 = np.empty(n, np.int64); ox1 = np.empty(n, np.int64)
    oy0 = np.empty(n, np.int64); oy1 = np.empty(n, np.int64); ow = np.empty(n, np.int64)
    cnt = 0
    i = 0
    while i < n:
        j = i
        s = 0
        while j < n and key[order[j]] == key[order[i]]:
            s += rw[order[j]]
            j += 1
        if s != 0:
            o = order[i]
            ox0[cnt] = rx0[o]; ox1[cnt] = rx1[o]; oy0[cnt] = ry0[o]; oy1[cnt] = ry1[o]; ow[cnt] = s
            cnt += 1
        i = j
    return ox0[:cnt], ox1[:cnt], oy0[:cnt], oy1[:cnt], ow[:cnt]


@njit(cache=True)
def compress(extra, a0, a1, N):
    used = np.zeros(N, np.bool_)
    for v in extra:
        used[v] = True
    for i in range(a0.shape[0]):
        used[a0[i]] = True
        used[a1[i]] = True
    newidx = np.full(N, -1, np.int64)
    c = 0
    for i in range(N):
        if used[i]:
            newidx[i] = c
            c += 1
    return newidx, c


@njit(cache=True)
def _radd(val, bmin, blazy, BS, lo, hi, w):
    if lo >= hi:
        return
    b0 = lo // BS
    b1 = (hi - 1) // BS
    ncell = val.shape[0]
    if b0 == b1:
        for j in range(lo, hi):
            val[j] += w
        e = min((b0 + 1) * BS, ncell)
        mn = val[b0 * BS]
        for j in range(b0 * BS, e):
            if val[j] < mn: mn = val[j]
        bmin[b0] = mn + blazy[b0]
        return
    for j in range(lo, (b0 + 1) * BS):
        val[j] += w
    mn = val[b0 * BS]
    for j in range(b0 * BS, (b0 + 1) * BS):
        if val[j] < mn: mn = val[j]
    bmin[b0] = mn + blazy[b0]
    for b in range(b0 + 1, b1):
        blazy[b] += w
        bmin[b] += w
    for j in range(b1 * BS, hi):
        val[j] += w
    e = min((b1 + 1) * BS, ncell)
    mn = val[b1 * BS]
    for j in range(b1 * BS, e):
        if val[j] < mn: mn = val[j]
    bmin[b1] = mn + blazy[b1]


@njit(cache=True)
def _rmin(val, bmin, blazy, BS, lo, hi):
    best = np.int64(1) << np.int64(62)
    pos = -1
    if lo >= hi:
        return best, pos
    b0 = lo // BS
    b1 = (hi - 1) // BS
    if b0 == b1:
        for j in range(lo, hi):
            v = val[j] + blazy[b0]
            if v < best: best = v; pos = j
        return best, pos
    for j in range(lo, (b0 + 1) * BS):
        v = val[j] + blazy[b0]
        if v < best: best = v; pos = j
    for b in range(b0 + 1, b1):
        if bmin[b] < best:
            best = bmin[b]; pos = -2 - b
    for j in range(b1 * BS, hi):
        v = val[j] + blazy[b1]
        if v < best: best = v; pos = j
    if pos <= -2:  # resolve block position
        b = -2 - pos
        for j in range(b * BS, (b + 1) * BS):
            if val[j] + blazy[b] == best:
                pos = j
                break
    return best, pos


@njit(cache=True)
def sweep(nxc, nyc, x0, x1, y0, y1, w, q_slab, q_first, q_last, q_id, nres):
    # nres = number of result slots (polygons); the number of queries is q_slab.shape[0]
    # (bug fixed 16:05: an earlier version used nres as the query count)
    nq = q_slab.shape[0]
    ncell = nyc - 1
    BS = 64
    nb = (ncell + BS - 1) // BS
    val = np.zeros(nb * BS, np.int64)
    # padding cells beyond ncell never queried; keep them huge so block minima ignore them
    for j in range(ncell, nb * BS):
        val[j] = np.int64(1) << np.int64(60)
    bmin = np.zeros(nb, np.int64)
    blazy = np.zeros(nb, np.int64)
    oin = np.argsort(x0, kind='mergesort')
    oout = np.argsort(x1, kind='mergesort')
    nr = x0.shape[0]
    res = np.full(nres, np.int64(1) << np.int64(62), np.int64)
    arg_slab = np.full(nres, -1, np.int64)
    arg_cell = np.full(nres, -1, np.int64)
    pi = 0; po = 0; qi = 0
    for line in range(nxc - 1):
        while pi < nr and x0[oin[pi]] == line:
            r = oin[pi]
            _radd(val, bmin, blazy, BS, y0[r], y1[r], w[r])
            pi += 1
        while po < nr and x1[oout[po]] == line:
            r = oout[po]
            _radd(val, bmin, blazy, BS, y0[r], y1[r], -w[r])
            po += 1
        while qi < nq and q_slab[qi] == line:
            v, p = _rmin(val, bmin, blazy, BS, q_first[qi], q_last[qi])
            k = q_id[qi]
            if v < res[k]:
                res[k] = v; arg_slab[k] = line; arg_cell[k] = p
            qi += 1
    return res, arg_slab, arg_cell


# ---------------------------------------------------------------- exact per-interval geometry
def floordiv(a, b):
    return a // b


def ceildiv(a, b):
    return -((-a) // b)


class Engine:
    """Exact minimum charge for cores (side B, orientation t) over convex centre regions."""

    def __init__(self, S, images):
        self.S = S
        self.terms = build_terms(images)
        self.used = self.terms['used_sites']
        # local index of used sites
        self.loc = {s: i for i, s in enumerate(self.used)}
        remap = np.array([self.loc[s] if s >= 0 else -1 for s in self.terms['img_sites'].ravel()], np.int64)
        self.img_sites_local = remap.reshape(self.terms['img_sites'].shape)
        LD = S['LD']
        self.dx = [2 * S['pts'][s][0] - LD for s in self.used]  # = 2D*(x - L/2)
        self.dy = [2 * S['pts'][s][1] - LD for s in self.used]

    def geometry(self, t, B, polys):
        """t: Fraction half-angle; B: core side; polys: list of convex polygons given in ORIGINAL
        centre coordinates relative to the container centre as lists of Fraction vertices
        (counter-clockwise or any order; must be convex with nonempty interior).
        Returns exact rank data."""
        D = self.S['D']
        p, q = t.numerator, t.denominator
        C, Sn, R = q * q - p * p, 2 * p * q, q * q + p * p
        # scale: u_scaled = u * 2*D*R*m
        dens = [(B * D * R).denominator]
        for poly in polys:
            for (X, Y) in poly:
                dens.append((2 * D * X).denominator)
                dens.append((2 * D * Y).denominator)
        m = 1
        for d_ in dens:
            m = lcm(m, d_)
        half = B * D * R * m
        need(half.denominator == 1, 'half not integral')
        half = half.numerator
        U = [m * (C * a + Sn * b) for a, b in zip(self.dx, self.dy)]
        V = [m * (-Sn * a + C * b) for a, b in zip(self.dx, self.dy)]
        polys_s = []
        for poly in polys:
            pv = []
            for (X, Y) in poly:
                Xi = 2 * D * m * X; Yi = 2 * D * m * Y
                need(Xi.denominator == 1 and Yi.denominator == 1, 'poly not integral')
                Xi, Yi = Xi.numerator, Yi.numerator
                pv.append((C * Xi + Sn * Yi, -Sn * Xi + C * Yi))
            polys_s.append(pv)
        xs = set()
        ys = set()
        for u in U:
            xs.add(u - half); xs.add(u + half)
        for v in V:
            ys.add(v - half); ys.add(v + half)
        for pv in polys_s:
            for (a, b) in pv:
                xs.add(a); ys.add(b)
        xv = sorted(xs); yv = sorted(ys)
        xr = {v: i for i, v in enumerate(xv)}
        yr = {v: i for i, v in enumerate(yv)}
        XL = np.array([xr[u - half] for u in U], np.int64)
        XR = np.array([xr[u + half] for u in U], np.int64)
        YL = np.array([yr[v - half] for v in V], np.int64)
        YR = np.array([yr[v + half] for v in V], np.int64)
        return dict(C=C, S=Sn, R=R, m=m, half=half, U=U, V=V, xv=xv, yv=yv, xr=xr, yr=yr,
                    XL=XL, XR=XR, YL=YL, YR=YR, polys=polys_s)

    def rects(self, G):
        T = self.terms
        rx0, rx1, ry0, ry1, rw = gen_rects(self.img_sites_local, T['t_img'], T['t_mask'], T['t_w'],
                                           G['XL'], G['XR'], G['YL'], G['YR'])
        NX = len(G['xv']); NY = len(G['yv'])
        return merge_rects(rx0, rx1, ry0, ry1, rw, NX, NY)

    @staticmethod
    def chains(pv):
        """lower and upper chains of a convex polygon (vertex list), as lists of edges
        (x1,y1,x2,y2) with x1<x2, covering [xmin,xmax]."""
        n = len(pv)
        # hull order: sort by angle around centroid is not needed for rotated rectangles;
        # we build lower/upper chains by the standard monotone chain on the vertex set.
        P = sorted(set(pv))
        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        lower = []
        for p in P:
            while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        upper = []
        for p in reversed(P):
            while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        upper = upper[::-1]
        le = [(lower[i][0], lower[i][1], lower[i + 1][0], lower[i + 1][1]) for i in range(len(lower) - 1)]
        ue = [(upper[i][0], upper[i][1], upper[i + 1][0], upper[i + 1][1]) for i in range(len(upper) - 1)]
        need(all(e[0] < e[2] for e in le) and all(e[0] < e[2] for e in ue), 'vertical polygon edge')
        return le, ue, P[0][0], P[-1][0]

    def queries(self, G, xgrid_vals, ygrid_vals, poly_index_list):
        """For each polygon: for each slab of the (compressed) x-grid inside the polygon's x-range,
        the range [first,last) of (compressed) y-cells meeting the polygon interior."""
        out = []
        nx = len(xgrid_vals)
        for pid in poly_index_list:
            pv = G['polys'][pid]
            le, ue, xmin, xmax = self.chains(pv)
            i0 = bisect_left(xgrid_vals, xmin)
            i1 = bisect_left(xgrid_vals, xmax)
            need(xgrid_vals[i0] == xmin and xgrid_vals[i1] == xmax, 'polygon vertex not on grid')
            lowf = {}
            upc = {}
            ei = 0; ej = 0
            for i in range(i0, i1 + 1):
                X = xgrid_vals[i]
                while not (le[ei][0] <= X <= le[ei][2]):
                    ei += 1
                x1, y1, x2, y2 = le[ei]
                lowf[i] = floordiv(y1 * (x2 - x1) + (y2 - y1) * (X - x1), x2 - x1)
                while not (ue[ej][0] <= X <= ue[ej][2]):
                    ej += 1
                x1, y1, x2, y2 = ue[ej]
                upc[i] = ceildiv(y1 * (x2 - x1) + (y2 - y1) * (X - x1), x2 - x1)
            for i in range(i0, i1):
                lo = min(lowf[i], lowf[i + 1])
                hi = max(upc[i], upc[i + 1])
                first = bisect_right(ygrid_vals, lo) - 1
                last = bisect_left(ygrid_vals, hi)
                need(0 <= first < last <= len(ygrid_vals) - 1, 'query range')
                out.append((i, first, last, pid))
        return out

    def min_over_polys(self, t, B, polys, want_cells=False):
        """Exact min of the charge over the closure of each polygon (list of convex polygons in
        original centre coordinates relative to the container centre)."""
        G = self.geometry(t, B, polys)
        x0, x1, y0, y1, w = self.rects(G)
        NX = len(G['xv']); NY = len(G['yv'])
        extra_x = np.array([G['xr'][a] for pv in G['polys'] for (a, b) in pv], np.int64)
        extra_y = np.array([G['yr'][b] for pv in G['polys'] for (a, b) in pv], np.int64)
        nxi, nxc = compress(extra_x, x0, x1, NX)
        nyi, nyc = compress(extra_y, y0, y1, NY)
        xg = [None] * nxc
        for i in range(NX):
            if nxi[i] >= 0:
                xg[nxi[i]] = G['xv'][i]
        yg = [None] * nyc
        for i in range(NY):
            if nyi[i] >= 0:
                yg[nyi[i]] = G['yv'][i]
        Q = self.queries(G, xg, yg, list(range(len(polys))))
        Q.sort()
        q_slab = np.array([a for a, b, c, d in Q], np.int64)
        q_first = np.array([b for a, b, c, d in Q], np.int64)
        q_last = np.array([c for a, b, c, d in Q], np.int64)
        q_id = np.array([d for a, b, c, d in Q], np.int64)
        res, aslab, acell = sweep(nxc, nyc, nxi[x0], nxi[x1], nyi[y0], nyi[y1], w,
                                  q_slab, q_first, q_last, q_id, len(polys))
        cells = [0] * len(polys)
        for a, b, c, d in Q:
            cells[d] += c - b
        info = dict(n_rects=int(len(w)), nxc=int(nxc), nyc=int(nyc), cells=cells,
                    argmin=[(int(aslab[k]), int(acell[k])) for k in range(len(polys))],
                    xg=xg, yg=yg, G=G)
        return [int(v) for v in res], info


def envelope_poly(r, L, box=None):
    """Envelope [r, L-r]^2 (optionally intersected with an axis box [x0,x1]x[y0,y1] in container
    coordinates) as a polygon relative to the container centre; None if empty interior."""
    lo, hi = r, L - r
    x0, x1, y0, y1 = lo, hi, lo, hi
    if box is not None:
        x0 = max(x0, box[0]); x1 = min(x1, box[1]); y0 = max(y0, box[2]); y1 = min(y1, box[3])
    if not (x0 < x1 and y0 < y1):
        return None
    c = L / 2
    return [(x0 - c, y0 - c), (x1 - c, y0 - c), (x1 - c, y1 - c), (x0 - c, y1 - c)]
