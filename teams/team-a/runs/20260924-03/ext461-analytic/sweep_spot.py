#!/usr/bin/env python3
"""ext461-analytic: bounded own-code exact sweep for SELECTED catalogue rows.

SCOPE: a spot check of the computational premise (min charge >= Gamma) on a
sample of rows, written by ext461-analytic without importing producer code.
It is the SAME METHOD CLASS (rectangle arrangement + slab sweep + range-min),
not an independent algorithm, and a sample of rows does not cover the theorem.

Per row (a,b,t,B):  theta = 2 atan t, C=q^2-p^2, S=2pq, R=p^2+q^2 (t=p/q).
Centre domain: the container-frame square |X|,|Y| <= H, H = L/2 - r,
r = (A/2) min(f(a), f(b)), written in core-frame coordinates
(U,W) = R_{-theta}(X,Y). Site capture: |U_p - U_c| <= B/2 and |W_p - W_c| <= B/2.
Rectangles: point (+w), pair intersections (+w each), triple intersection (-2w);
only non-degenerate rectangles enter (degenerate ones are measure-zero; see REPORT).
Cells: open products of consecutive distinct event coordinates; a slab's queried
cells are exactly those meeting the open interval (ymin, ymax) of the polygon
over the closed slab. After the sweep the argmin cell is recomputed by direct
accumulation, a rational point in (open cell) cap (open domain) is chosen, and
the LOGICAL charge there (closed-square membership in container coordinates,
triple iff >= 2 of 3 sites) must equal the cell value; the 4 cell corners must
have logical charge >= the cell value (upper semicontinuity).
Replay: /opt/homebrew/bin/python3 sweep_spot.py <certificate> <row> [<row> ...]
"""
from fractions import Fraction as Fr
from bisect import bisect_left, bisect_right
from math import lcm
import hashlib, json, sys, time

def d4(x, y, Z):
    s = set()
    for u, v in ((x, y), (y, x)):
        for X in (u, Z - u):
            for Y in (v, Z - v):
                s.add((X, Y))
    return sorted(s)

class MinTree:
    """Range add / range min over leaves 0..m-1 (power-of-two size, +inf padding)."""
    INF = 1 << 62
    def __init__(self, m):
        n = 1
        while n < m: n *= 2
        self.n = n; self.h = n.bit_length()
        self.t = [0] * (2 * n); self.d = [0] * n
        for i in range(m, n): self.t[n + i] = self.INF
        for i in range(n - 1, 0, -1): self.t[i] = min(self.t[2 * i], self.t[2 * i + 1])
    def _apply(self, p, v):
        self.t[p] += v
        if p < self.n: self.d[p] += v
    def _build(self, p):
        t, d = self.t, self.d
        while p > 1:
            p >>= 1
            t[p] = min(t[2 * p], t[2 * p + 1]) + d[p]
    def _push(self, p):
        for s in range(self.h, 0, -1):
            i = p >> s
            if i >= 1 and i < self.n and self.d[i]:
                self._apply(2 * i, self.d[i]); self._apply(2 * i + 1, self.d[i]); self.d[i] = 0
    def add(self, l, r, v):
        if l >= r: return
        l += self.n; r += self.n; l0, r0 = l, r
        self._push(l0); self._push(r0 - 1)
        while l < r:
            if l & 1: self._apply(l, v); l += 1
            if r & 1: r -= 1; self._apply(r, v)
            l >>= 1; r >>= 1
        self._build(l0); self._build(r0 - 1)
    def query(self, l, r):
        l += self.n; r += self.n
        self._push(l); self._push(r - 1)
        res = self.INF
        while l < r:
            if l & 1: res = min(res, self.t[l]); l += 1
            if r & 1: r -= 1; res = min(res, self.t[r])
            l >>= 1; r >>= 1
        return res

def load(path):
    raw = open(path, 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == '0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec'
    c = json.loads(raw); L = Fr(c['L']); D = c['coordinate_denominator']; Z = int(L * D)
    sites = []; ws = []
    for x, y, w in c['point_orbits']:
        for p in d4(x, y, Z):
            sites.append((Fr(p[0], D) - L / 2, Fr(p[1], D) - L / 2)); ws.append(w)
    tri = [(tuple(t), g['weight']) for g in c['threshold_orbits'] for t in g['triples']]
    return c, sites, ws, tri

def logical_charge(sites, ws, tri, cx, cy, co, si, half):
    """Exact charge of the closed core with centre (cx,cy) (container-centre coords)."""
    inside = set()
    for k, (px, py) in enumerate(sites):
        dx, dy = px - cx, py - cy
        if abs(co * dx + si * dy) <= half and abs(-si * dx + co * dy) <= half:
            inside.add(k)
    return sum(ws[k] for k in inside) + sum(w for t, w in tri if (t[0] in inside) + (t[1] in inside) + (t[2] in inside) >= 2)

def row_check(c, sites, ws, tri, k, negate=False):
    A = Fr(c['A']); L = Fr(c['L']); G = c['minimum_units']
    a, b, t, B = map(Fr, c['entries'][k])
    p, q = t.numerator, t.denominator
    C, S, R = q * q - p * p, 2 * p * q, q * q + p * p
    co, si = Fr(C, R), Fr(S, R)
    if negate: si = -si
    f = lambda u: (1 + 2 * u - u * u) / (1 + u * u)
    H = L / 2 - A * min(f(a), f(b)) / 2
    half = B / 2
    UW = [(co * x + si * y, -si * x + co * y) for x, y in sites]
    poly = [(co * X + si * Y, -si * X + co * Y) for X, Y in ((-H, -H), (H, -H), (H, H), (-H, H))]
    den = lcm(half.denominator, *(z.denominator for P in UW for z in P), *(z.denominator for P in poly for z in P))
    I = lambda z: (z * den).numerator if (z * den).denominator == 1 else None
    hh = I(half)
    uw = [(I(u), I(w)) for u, w in UW]
    pv = [(I(u), I(w)) for u, w in poly]
    rects = []  # (x0, x1, y0, y1, weight)
    degenerate = [0]
    def put(idx, w):
        if not w: return
        x0 = max(uw[i][0] for i in idx) - hh; x1 = min(uw[i][0] for i in idx) + hh
        y0 = max(uw[i][1] for i in idx) - hh; y1 = min(uw[i][1] for i in idx) + hh
        if x0 < x1 and y0 < y1: rects.append((x0, x1, y0, y1, w))
        elif x0 <= x1 and y0 <= y1: degenerate[0] += 1
    for i, w in enumerate(ws): put((i,), w)
    for (i, j, l), w in tri:
        put((i, j), w); put((i, l), w); put((j, l), w); put((i, j, l), -2 * w)
    xs = sorted({r[0] for r in rects} | {r[1] for r in rects} | {v[0] for v in pv})
    ys = sorted({r[2] for r in rects} | {r[3] for r in rects} | {v[1] for v in pv})
    yi = {v: i for i, v in enumerate(ys)}
    xmin_p = min(v[0] for v in pv); xmax_p = max(v[0] for v in pv)
    edges = []
    for e in range(4):
        (u0, w0), (u1, w1) = pv[e], pv[(e + 1) % 4]
        if u0 != u1: edges.append((min(u0, u1), max(u0, u1), (u0, w0), (u1, w1)))
    def yrange(xa, xb):
        vals = []
        for lo, hi, (u0, w0), (u1, w1) in edges:
            if lo <= xa and xb <= hi:
                for x in (xa, xb):
                    vals.append(Fr(w0) + Fr(w1 - w0, u1 - u0) * (x - u0))
        assert len(vals) == 4
        return min(vals), max(vals)
    starts = {}; ends = {}
    for n_, r in enumerate(rects):
        starts.setdefault(r[0], []).append(n_); ends.setdefault(r[1], []).append(n_)
    tree = MinTree(len(ys) - 1)
    best = None; argk = None; argrange = None; slabs = 0; cells = 0
    for s in range(len(xs) - 1):
        x = xs[s]
        for n_ in ends.get(x, ()):
            r = rects[n_]; tree.add(yi[r[2]], yi[r[3]], -r[4])
        for n_ in starts.get(x, ()):
            r = rects[n_]; tree.add(yi[r[2]], yi[r[3]], r[4])
        xa, xb = xs[s], xs[s + 1]
        if xa < xmin_p or xb > xmax_p: continue
        ylo, yhi = yrange(xa, xb)
        i0 = bisect_right(ys, ylo) - 1   # first cell with ys[i+1] > ylo
        i1 = bisect_left(ys, yhi)        # cells i < i1 have ys[i] < yhi
        assert 0 <= i0 < i1 <= len(ys) - 1
        v = tree.query(i0, i1); slabs += 1; cells += i1 - i0
        if best is None or v < best: best, argk, argrange = v, s, (i0, i1)
    # direct recomputation of the argmin slab
    xa, xb = xs[argk], xs[argk + 1]
    acc = [0] * (len(ys) - 1)
    for r in rects:
        if r[0] <= xa and xb <= r[1]:
            for i in range(yi[r[2]], yi[r[3]]): acc[i] += r[4]
    i0, i1 = argrange
    dmin = min(acc[i0:i1]); icell = i0 + acc[i0:i1].index(dmin)
    assert dmin == best, (dmin, best)
    # rational point in open cell cap open domain
    def inside_domain_open(uu, ww):
        X = co * uu - si * ww; Y = si * uu + co * ww   # R_theta (uu,ww) / den handled below
        return abs(X) < H * den and abs(Y) < H * den
    # exact point: lower(x) = max of the lower chain, upper(x) = min of the upper
    # chain are linear on the closed slab (slab ends include all polygon vertex x's).
    lin = []
    for lo, hi, (u0, w0), (u1, w1) in edges:
        if lo <= xa and xb <= hi:
            m_ = Fr(w1 - w0, u1 - u0); lin.append((m_, Fr(w0) - m_ * u0))
    assert len(lin) == 2
    mid = (Fr(xa) + Fr(xb)) / 2
    (m1, c1), (m2, c2) = lin
    if m1 * mid + c1 <= m2 * mid + c2: (ml, cl), (mu, cu) = (m1, c1), (m2, c2)
    else: (ml, cl), (mu, cu) = (m2, c2), (m1, c1)
    Y0, Y1 = Fr(ys[icell]), Fr(ys[icell + 1])
    # feasible x: xa < x < xb, ml x + cl < Y1, mu x + cu > Y0 (open interval)
    lo_x, hi_x = Fr(xa), Fr(xb)
    for m_, c_, bound, sense in ((ml, cl, Y1, '<'), (mu, cu, Y0, '>')):
        if m_ == 0:
            assert (c_ < bound) if sense == '<' else (c_ > bound)
            continue
        xc = (bound - c_) / m_
        if (sense == '<') == (m_ > 0): hi_x = min(hi_x, xc)
        else: lo_x = max(lo_x, xc)
    assert lo_x < hi_x
    xm = (lo_x + hi_x) / 2
    ylo_, yhi_ = max(ml * xm + cl, Y0), min(mu * xm + cu, Y1)
    assert ylo_ < yhi_
    pt = (xm, (ylo_ + yhi_) / 2)
    assert inside_domain_open(*pt)
    assert pt is not None
    def to_container(uu, ww):
        uu, ww = Fr(uu) / den, Fr(ww) / den
        return co * uu - si * ww, si * uu + co * ww
    cx, cy = to_container(*pt)
    assert abs(cx) < H and abs(cy) < H
    lc = logical_charge(sites, ws, tri, cx, cy, co, si, half)
    corners = [to_container(X, Y) for X in (xa, xb) for Y in (ys[icell], ys[icell + 1])]
    cc = [logical_charge(sites, ws, tri, X, Y, co, si, half) for X, Y in corners]
    return {'row': k, 'minimum_units': best, 'ge_Gamma': best >= G, 'slabs': slabs, 'cells': cells,
            'rectangles': len(rects), 'degenerate_rectangles_dropped': degenerate[0], 'negate_theta': negate, 'argmin_logical_charge_equal': lc == best,
            'corner_charges_ge_cell': all(x >= best for x in cc), 'corner_charges': cc}

def main():
    c, sites, ws, tri = load(sys.argv[1])
    args = sys.argv[2:]; negate = '--negate-theta' in args
    out = []
    for k in map(int, [x for x in args if x != '--negate-theta']):
        t0 = time.monotonic(); res = row_check(c, sites, ws, tri, k, negate); res['seconds'] = round(time.monotonic() - t0, 1)
        print(json.dumps(res), flush=True); out.append(res)
    ok = all(r['ge_Gamma'] and r['argmin_logical_charge_equal'] and r['corner_charges_ge_cell'] for r in out)
    print(json.dumps({'status': 'PASS_SPOT_ROWS' if ok else 'FAIL', 'rows': len(out)}))
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    main()
