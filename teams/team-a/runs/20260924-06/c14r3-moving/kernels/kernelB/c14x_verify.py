"""c14x_verify.py -- INDEPENDENT exact verifier for the certificates of
c14x_run.py (typed relaxation R14 ^ X14, constant hole structures).

Imports nothing from the producer modules (c14x_common, c14x_geom, c14x_tile,
c14x_run, w14_struct, flt_*).  It re-derives, from the definitions in C14X.md:
  * the 21 hole-structure orbit representatives;
  * the core bounds (Fix, W1, W2 chains) by Bellman-Ford relaxation;
  * the guaranteed coverage count, X4/Y4 and the live components;
  * tilt-box enclosures, the variable box Z, and every row from its name;
and checks, for every certificate record: the tree branches over ALL options of a
valid disjunction, every leaf uses only rows of options chosen on its path, and
every leaf is an exact Farkas contradiction; and, for every job, that the leaf
boxes tile [MMIN, MMAX]^N exactly (init grid + bisection of the widest side).
Finally it recomputes the closure: which region multisets of three T squares are
excluded by verified single / pair / triple jobs.

Usage: python3 c14x_verify.py [certs_dir]   -> prints VERIFY PASS / FAIL and
writes certs/verify.json
"""
import gzip
import itertools
import json
import os
import sys
from fractions import Fraction as Q

V = Q(11689, 2500)
s = Q(3937, 4000)
d = V - 4 * s
gam = V - 4
iota = (1 - s) / 2
sig0 = 1 - d / 64
SQ2LO, SQ2HI = Q(141421356, 10 ** 8), Q(141421357, 10 ** 8)
assert SQ2LO * SQ2LO < 2 < SQ2HI * SQ2HI
MMIN, MMAX = Q(1, 128), Q(41422, 100000)
assert MMAX * MMAX + 2 * MMAX - 1 > 0          # MMAX > sqrt2 - 1
HALF = Q(1, 2)


# ------------------------------------------------------------------ structures
def orbit_reps():
    cells = [(k, l) for k in range(4) for l in range(4)]

    def images(c):
        k, l = c
        out = []
        for (a, b) in ((k, l), (l, k)):
            for fa in (a, 3 - a):
                for fb in (b, 3 - b):
                    out.append((fa, fb))
        return out
    # the 8 maps: transpose? then flips -- apply the same map to both cells
    maps = []
    for tr in (0, 1):
        for fx in (0, 1):
            for fy in (0, 1):
                maps.append((tr, fx, fy))

    def ap(mp, c):
        tr, fx, fy = mp
        k, l = c
        if tr:
            k, l = l, k
        if fx:
            k = 3 - k
        if fy:
            l = 3 - l
        return (k, l)
    reps = set()
    for p in itertools.combinations(cells, 2):
        reps.add(min(tuple(sorted(ap(mp, c) for c in p)) for mp in maps))
    return sorted(reps)


def bounds_bf(occ, axis):
    """Bellman-Ford on the difference system of one axis.  For axis 'x' the
    chains are rows (same l), variable p_{kl}, index k; for 'y' columns."""
    lo, hi = {}, {}
    for (k, l) in occ:
        idx = k if axis == "x" else l
        lo[(k, l)] = max(idx * s, iota)
        hi[(k, l)] = min(idx * s + d, V - s - iota)
    pairs = []
    for c1 in occ:
        for c2 in occ:
            same = (c1[1] == c2[1]) if axis == "x" else (c1[0] == c2[0])
            i1 = c1[0] if axis == "x" else c1[1]
            i2 = c2[0] if axis == "x" else c2[1]
            if same and i1 < i2:
                pairs.append((c1, c2))          # var(c2) - var(c1) >= sig0
    changed = True
    while changed:
        changed = False
        for c1, c2 in pairs:
            if lo[c1] + sig0 > lo[c2]:
                lo[c2] = lo[c1] + sig0
                changed = True
            if hi[c2] - sig0 < hi[c1]:
                hi[c1] = hi[c2] - sig0
                changed = True
    for c in occ:
        assert lo[c] <= hi[c]
    return lo, hi


def open_cover(ivals, level):
    """maximal open intervals of {x in (0,V): #{I in ivals : x in I} >= level}."""
    pts = sorted(set([Q(0), V] + [p for iv in ivals for p in iv]))
    def cnt(x):
        return sum(1 for (a, b) in ivals if a < x < b)
    good = []
    for a, b in zip(pts, pts[1:]):
        if cnt((a + b) / 2) >= level:
            if good and good[-1][1] == a and cnt(a) >= level:
                good[-1] = (good[-1][0], b)
            else:
                good.append((a, b))
    return good


def structure(holes):
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    plo, phi = bounds_bf(occ, "x")
    qlo, qhi = bounds_bf(occ, "y")
    X4 = open_cover([(phi[c], plo[c] + s) for c in occ], 4)
    Y4 = open_cover([(qhi[c], qlo[c] + s) for c in occ], 4)

    K = sorted(set(k for (k, l) in holes))
    L = sorted(set(l for (k, l) in holes))

    def comps(opens, idx):
        out, cur = [], Q(0)
        for a, b in opens:
            out.append((cur, a))
            cur = b
        out.append((cur, V))
        live = []
        for a, b in out:
            if b - a >= SQ2LO - gam:       # live: length >= lower bound of sqrt2 - gamma
                bands = [k for k in idx if max(a, k * s + d) < min(b, (k + 1) * s)]
                assert bands, "live component without hole band"
                live.append((a, b, bands))
        return live
    cores = {f"{k}{l}": (plo[(k, l)] + s / 2, phi[(k, l)] + s / 2, qlo[(k, l)] + s / 2, qhi[(k, l)] + s / 2)
             for (k, l) in occ}
    return {"holes": holes, "cx": comps(X4, K), "cy": comps(Y4, L), "X4": X4, "Y4": Y4, "cores": cores}


# ------------------------------------------------------------------ moving-hole patterns (independent route)
def _maps():
    return [(tr, fx, fy) for tr in (0, 1) for fx in (0, 1) for fy in (0, 1)]


def _ap(mp, c):
    tr, fx, fy = mp
    k, l = c
    if tr:
        k, l = l, k
    if fx:
        k = 3 - k
    if fy:
        l = 3 - l
    return (k, l)


def moving_patterns():
    """Enumerate slider sets directly: column sliders (row l, band k) occupy cells
    (k,l),(k+1,l); row sliders (column k, band l) occupy (k,l),(k,l+1).  Rules:
    two sliders may share a cell only if both slide along the same line in
    consecutive bands; column and row sliders never share cells; the connected
    groups ('chains') number c <= 2; the fixed tokens fill the untouched cells but
    2 - c of them (fixed holes).  Returns sorted canonical patterns with c >= 1."""
    per_line = []                      # options per line: list of band subsets
    subsets = [tuple(b for b in range(3) if (mask >> b) & 1) for mask in range(8)]
    reps = {}

    def chains_of(bands):
        # number of maximal runs of consecutive bands
        runs = 0
        prev = None
        for b in bands:
            if prev is None or b != prev + 1:
                runs += 1
            prev = b
        return runs

    lines = [("H", l) for l in range(4)] + [("V", k) for k in range(4)]

    def rec(idx, chosen, nch):
        if nch > 2:
            return
        if idx == len(lines):
            if nch == 0:
                return
            cells = []
            groups = []
            for (t, a), bands in chosen:
                run = []
                prev = None
                for b in list(bands) + [None]:
                    if b is not None and (prev is None or b == prev + 1):
                        run.append(b)
                    else:
                        if run:
                            cs = [((j, a) if t == "H" else (a, j)) for j in range(run[0], run[-1] + 2)]
                            groups.append(cs)
                        run = [b] if b is not None else []
                    prev = b
            allc = [c for g in groups for c in g]
            if len(allc) != len(set(allc)):
                return                  # a column slider and a row slider (or two groups) share a cell
            free = [(k, l) for k in range(4) for l in range(4) if (k, l) not in set(allc)]
            nsl = sum(len(b) for _, b in chosen)
            nholes = 16 - len(allc) - (14 - nsl)
            assert nholes == 2 - len(groups)
            for holes in itertools.combinations(free, nholes):
                best = None
                for mp in _maps():
                    key = (tuple(sorted(tuple(sorted(_ap(mp, c) for c in g)) for g in groups)),
                           tuple(sorted(_ap(mp, c) for c in holes)))
                    if best is None or key < best:
                        best = key
                reps[best] = True
            return
        for bands in subsets:
            rec(idx + 1, chosen + ([(lines[idx], bands)] if bands else []), nch + chains_of(bands))
    rec(0, [], 0)
    return sorted(reps)


def pattern_structure(key):
    groups, holes = key
    toks = []                          # (x-range, y-range, fixed row or None, fixed col or None)
    used = set()
    for g in groups:
        used |= set(g)
        ks = sorted(set(c[0] for c in g))
        ls = sorted(set(c[1] for c in g))
        if len(ls) == 1:               # horizontal group: column sliders in bands ks[0]..ks[-1]-1
            l = ls[0]
            for j in range(ks[0], ks[-1]):
                toks.append(((j * s + d, (j + 1) * s), (l * s, l * s + d), l, None))
        else:
            k = ks[0]
            for j in range(ls[0], ls[-1]):
                toks.append(((k * s, k * s + d), (j * s + d, (j + 1) * s), None, k))
    for k in range(4):
        for l in range(4):
            if (k, l) not in used and (k, l) not in holes:
                toks.append(((k * s, k * s + d), (l * s, l * s + d), l, k))
    assert len(toks) == 14
    lo = [[max(t[0][0], iota), max(t[1][0], iota)] for t in toks]
    hi = [[min(t[0][1], V - s - iota), min(t[1][1], V - s - iota)] for t in toks]
    for ax, fixidx in ((0, 2), (1, 3)):
        pairs = [(i, j) for i in range(14) for j in range(14)
                 if i != j and toks[i][fixidx] is not None and toks[i][fixidx] == toks[j][fixidx]
                 and toks[i][ax][1] <= toks[j][ax][0] and toks[i][ax] != toks[j][ax]]
        ch = True
        while ch:
            ch = False
            for i, j in pairs:
                if lo[i][ax] + sig0 > lo[j][ax]:
                    lo[j][ax] = lo[i][ax] + sig0
                    ch = True
                if hi[j][ax] - sig0 < hi[i][ax]:
                    hi[i][ax] = hi[j][ax] - sig0
                    ch = True
    for i in range(14):
        assert lo[i][0] <= hi[i][0] and lo[i][1] <= hi[i][1]
    X4 = open_cover([(hi[i][0], lo[i][0] + s) for i in range(14)], 4)
    Y4 = open_cover([(hi[i][1], lo[i][1] + s) for i in range(14)], 4)

    def comps(opens):
        out, cur = [], Q(0)
        for a, b in opens:
            out.append((cur, a))
            cur = b
        out.append((cur, V))
        live = []
        for a, b in out:
            if b - a >= SQ2LO - gam:
                bands = [k for k in range(4) if max(a, k * s + d) < min(b, (k + 1) * s)]
                assert bands
                live.append((a, b, bands))
        return live
    cores = {str(i): (lo[i][0] + s / 2, hi[i][0] + s / 2, lo[i][1] + s / 2, hi[i][1] + s / 2) for i in range(14)}
    return {"holes": key, "cx": comps(X4), "cy": comps(Y4), "X4": X4, "Y4": Y4, "cores": cores}


# ------------------------------------------------------------------ intervals as tuples
def I(a, b=None):
    return (a, a if b is None else b)


def iadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ineg(x):
    return (-x[1], -x[0])


def imul(x, y):
    p = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(p), max(p))


def iabs(x):
    if x[0] >= 0:
        return x
    if x[1] <= 0:
        return ineg(x)
    return (Q(0), max(-x[0], x[1]))


def tilt(m0, m1, sg):
    cc = lambda m: (1 - m * m) / (1 + m * m)
    aa = lambda m: 2 * m / (1 + m * m)
    c = (cc(m1), cc(m0))
    a = (aa(m0), aa(m1))
    ww = lambda m: cc(m) + aa(m)
    wl = min(ww(m0), ww(m1))
    crit = lambda m: m * m + 2 * m - 1      # < 0 iff m < sqrt2 - 1
    if crit(m1) <= 0:
        wh = ww(m1)
    elif crit(m0) >= 0:
        wh = ww(m0)
    else:
        wh = SQ2HI
    ff = lambda w: w - gam * (w * w - 1)
    sa = a if sg > 0 else ineg(a)
    u = (c, sa)
    v = (ineg(sa), c)
    return {"c": c, "a": a, "w": (wl, wh), "f": (ff(wh), ff(wl)), "u": u, "v": v, "sg": sg}


def idot(n, p):
    return iadd(imul(n[0], p[0]), imul(n[1], p[1]))


def sgn_of(iv):
    if iv[0] > 0:
        return 1
    if iv[1] < 0:
        return -1
    return 0


def side_normals(T, side):
    """edge outward normals among +-u, +-v by their SIGNS (c, a > 0 strictly)."""
    cand = [T["u"], T["v"], (ineg(T["u"][0]), ineg(T["u"][1])), (ineg(T["v"][0]), ineg(T["v"][1]))]
    sx = {"L": -1, "R": 1}
    sy = {"B": -1, "T": 1}
    if side in sx:
        sel = [n for n in cand if sgn_of(n[0]) == sx[side]]
        assert len(sel) == 2
        lo = [n for n in sel if sgn_of(n[1]) == -1]
        hi = [n for n in sel if sgn_of(n[1]) == 1]
    else:
        sel = [n for n in cand if sgn_of(n[1]) == sy[side]]
        assert len(sel) == 2
        lo = [n for n in sel if sgn_of(n[0]) == -1]
        hi = [n for n in sel if sgn_of(n[0]) == 1]
    assert len(lo) == 1 and len(hi) == 1
    return lo[0], hi[0]


# ------------------------------------------------------------------ one instance
class Inst:
    def __init__(self, st, regions, boxes, signs, zsplits=(), coupled=False):
        self.args = (st, regions, boxes, signs)
        self.coupled = coupled
        self.zsplits = list(zsplits)
        self.st = st
        self.N = len(regions)
        # coupled mode: every core centre is a variable, keys in sorted order after the T variables
        self.keys = sorted(st["cores"]) if coupled else []
        self.cv = {k: 2 * self.N + 2 * q for q, k in enumerate(self.keys)}
        self.T = [tilt(Q(b[0]), Q(b[1]), g) for b, g in zip(boxes, signs)]
        for b in boxes:
            assert MMIN - 1 <= Q(b[0]) and Q(b[0]) >= 0 and Q(b[1]) <= MMAX and Q(b[0]) <= Q(b[1])
        self.ends = []
        lo, hi = [], []
        for i, reg in enumerate(regions):
            if len(reg) == 2:
                ix, iy, lx, ly = reg[0], reg[1], "*", "*"
            else:
                ix, lx, iy, ly = reg
            T = self.T[i]
            ex, ey = st["cx"][ix], st["cy"][iy]
            self.ends.append((ex[:2], ey[:2]))
            for (el, eh, bands), lab in ((ex, lx), (ey, ly)):
                L = T["w"][0] / 2
                H = V - T["w"][0] / 2
                if el > 0:
                    L = max(L, el + T["f"][0] / 2)
                if eh < V:
                    H = min(H, eh - T["f"][0] / 2)
                if lab[0] == "e":
                    j, j2 = int(lab[1]), int(lab[2])
                    assert j in bands and j2 in bands and j2 in (j, j + 1)
                    if j >= 1:
                        L = max(L, j * s + T["f"][0] / 2)            # A misses C_{j-1}
                    if j2 <= 2:
                        H = min(H, (j2 + 1) * s + d - T["f"][0] / 2)  # A misses C_{j2+1}
                    H = min(H, (j + 1) * s + T["f"][1] / 2)           # A meets C_j
                    L = max(L, j2 * s + d - T["f"][1] / 2)            # A meets C_j2
                elif lab != "*":
                    # component meets two adjacent hole bands C_k, C_{k+1}; gap G_{k+1} = [g, g+d]
                    assert len(bands) == 2 and bands[1] == bands[0] + 1
                    g = (bands[0] + 1) * s
                    if lab == str(bands[0]):          # misses C_{k+1}: A inside [.., g + d]
                        H = min(H, g + d - T["f"][0] / 2)
                    elif lab == str(bands[1]):        # misses C_k: A inside [g, ..]
                        L = max(L, g + T["f"][0] / 2)
                    else:
                        assert lab == "B"             # meets both: A contains [g, g+d]
                        H = min(H, g + T["f"][1] / 2)
                        L = max(L, g + d - T["f"][1] / 2)
                else:
                    assert len(bands) == 1 or True
                lo.append(L)
                hi.append(H)
        for k in self.keys:
            cxl, cxh, cyl, cyh = st["cores"][k]
            lo += [cxl, cyl]
            hi += [cxh, cyh]
        for (j, c, side) in zsplits:          # spatial case split z_j <= c | z_j >= c
            if side == "lo":
                hi[j] = min(hi[j], c)
            else:
                lo[j] = max(lo[j], c)
        self.lo, self.hi = lo, hi
        self.empty = any(a > b for a, b in zip(lo, hi))
        if not self.empty:
            self.zeta = [(a + b) / 2 for a, b in zip(lo, hi)]
            self.hw = [(b - a) / 2 for a, b in zip(lo, hi)]

    # ---- rows: (coef dict var -> interval, rhs interval); true row sum c z <= rhs in centred vars
    def row(self, name):
        p = name.split(":")
        kind = p[0]
        if kind == "pk":
            return self.pk_row(int(p[1]), p[2], p[3], p[4] if len(p) > 4 else None)
        if kind == "tt":
            return self.tt_row(int(p[1]), int(p[2]), p[3])
        if kind == "tc":
            if self.coupled:
                return self.tc_row_coupled(int(p[1]), p[2], p[3])
            return self.tc_row(int(p[1]), p[2], p[3])
        if kind == "ch":
            return self.chain_row(p[1], p[2], p[3])
        raise ValueError(name)

    # ---- coupled mode rows (core centres are variables)
    def chain_row(self, ax, a, b):
        """W2: if the centre boxes guarantee |d(other axis)| <= d and the boxes on axis ax are
        ordered (a before b), then c_b - c_a >= sigma0 on axis ax."""
        assert self.coupled
        A, B = self.st["cores"][a], self.st["cores"][b]
        i = 0 if ax == "x" else 1
        o = 1 - i
        assert max(A[2 * o + 1], B[2 * o + 1]) - min(A[2 * o], B[2 * o]) <= d, "chain: other axis not within d"
        assert A[2 * i + 1] <= B[2 * i], "chain: boxes not ordered"
        va, vb = self.cv[a] + i, self.cv[b] + i
        # v_a - v_b <= -sigma0 ; centred
        return ({va: I(Q(1)), vb: I(Q(-1))}, I(-sig0 - self.zeta[va] + self.zeta[vb]))

    def tc_row_coupled(self, i, key, opt):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        CX, CY = self.cv[key], self.cv[key] + 1
        z = self.zeta
        hws = (T["w"][0] / 2 + s / 2, T["w"][1] / 2 + s / 2)      # (w + s)/2 as an interval
        one, m1 = I(Q(1)), I(Q(-1))
        if opt == "xr":      # x_i - X_c >= (w+s)/2
            return ({X: m1, CX: one}, iadd(ineg(hws), I(z[X] - z[CX])))
        if opt == "xl":      # X_c - x_i >= (w+s)/2
            return ({X: one, CX: m1}, iadd(ineg(hws), I(z[CX] - z[X])))
        if opt == "yu":
            return ({Y: m1, CY: one}, iadd(ineg(hws), I(z[Y] - z[CY])))
        if opt == "yd":
            return ({Y: one, CY: m1}, iadd(ineg(hws), I(z[CY] - z[Y])))
        n = T[opt[0]]
        K = iadd(I(HALF), imul(T["w"], I(s / 2)))
        dz = (I(z[X] - z[CX]), I(z[Y] - z[CY]))
        if opt[1] == "+":    # n.(C - z_i) >= K
            return ({X: n[0], Y: n[1], CX: ineg(n[0]), CY: ineg(n[1])}, iadd(ineg(K), ineg(idot(n, dz))))
        # n.(z_i - C) >= K
        return ({X: ineg(n[0]), Y: ineg(n[1]), CX: n[0], CY: n[1]}, iadd(ineg(K), idot(n, dz)))

    def covering(self, E, side):
        """cores guaranteed to cover the lines just outside the end E; exactly four with
        disjoint ordered boxes on the other axis, else None."""
        ax = 0 if side in "LR" else 1
        out = []
        for k in self.keys:
            box = self.st["cores"][k]
            lo_, hi_ = box[2 * ax], box[2 * ax + 1]
            a_, b_ = hi_ - s / 2, lo_ + s / 2
            ok = (a_ < E <= b_) if side in "LB" else (a_ <= E < b_)
            if ok:
                out.append(k)
        if len(out) != 4:
            return None
        o = 1 - ax
        out.sort(key=lambda k: self.st["cores"][k][2 * o])
        for p_, q_ in zip(out, out[1:]):
            if not self.st["cores"][p_][2 * o + 1] <= self.st["cores"][q_][2 * o]:
                return None
        return out

    def linked_row(self, i, side, E, m, part):
        """'lc': the row m-1 core's near face lies below/left of the T chord at E;
        'hc': the row m core's near face lies above/right.  n.(P - z_i) >= 1/2 with P on
        the line of E at the core face."""
        cov = self.covering(E, side)
        assert cov is not None, "no covering cores for a linked row"
        T = self.T[i]
        nlo, nhi = side_normals(T, side)
        X, Y = 2 * i, 2 * i + 1
        if part == "lc":
            assert m >= 1
            key, n, sgn = cov[m - 1], nlo, 1
        else:
            assert m <= 3
            key, n, sgn = cov[m], nhi, -1
        if side in "LR":
            vc = self.cv[key] + 1
            P = (E, self.zeta[vc] + sgn * s / 2)
            coef = {X: n[0], Y: n[1], vc: ineg(n[1])}
        else:
            vc = self.cv[key]
            P = (self.zeta[vc] + sgn * s / 2, E)
            coef = {X: n[0], Y: n[1], vc: ineg(n[0])}
        dvec = (I(P[0] - self.zeta[X]), I(P[1] - self.zeta[Y]))
        return (coef, iadd(idot(n, dvec), I(-HALF)))

    def axis(self, var, sign, bound):
        # sign * z <= bound  (bound interval)  ->  sign*delta <= bound - sign*zeta
        return ({var: I(Q(sign))}, iadd(bound, I(-sign * self.zeta[var])))

    def normal(self, i, n, P, K):
        X, Y = 2 * i, 2 * i + 1
        dvec = (I(P[0] - self.zeta[X]), I(P[1] - self.zeta[Y]))
        return ({X: n[0], Y: n[1]}, iadd(idot(n, dvec), I(-K)))

    def valid_end(self, i, side):
        (ex, ey) = self.ends[i]
        E = {"L": ex[0], "R": ex[1], "B": ey[0], "T": ey[1]}[side]
        if not (0 < E < V):
            return None
        opens = self.st["X4"] if side in "LR" else self.st["Y4"]
        # the outer side of E must be the end of an X4 (Y4) open interval
        if side in "LB":
            assert any(b == E for (a, b) in opens), "end not adjacent to X4"
        else:
            assert any(a == E for (a, b) in opens), "end not adjacent to X4"
        return E

    def pk_row(self, i, side, opt, part):
        T = self.T[i]
        E = self.valid_end(i, side)
        assert E is not None
        X, Y = 2 * i, 2 * i + 1
        hw = (T["w"][0] / 2, T["w"][1] / 2)
        var = X if side in "LR" else Y
        if side in "LB":
            np_row = self.axis(var, -1, iadd(I(-E), ineg(hw)))     # z - w/2 >= E
            pk_row = self.axis(var, 1, iadd(I(E), hw))             # z - w/2 <= E
        else:
            np_row = self.axis(var, 1, iadd(I(E), ineg(hw)))       # z + w/2 <= E
            pk_row = self.axis(var, -1, iadd(I(-E), hw))           # z + w/2 >= E
        if opt == "np":
            assert part is None
            return np_row
        m = int(opt[1:])
        assert opt[0] == "m" and 0 <= m <= 4
        if part == "p":
            return pk_row
        if part in ("lc", "hc"):
            assert self.coupled
            return self.linked_row(i, side, E, m, part)
        nlo, nhi = side_normals(T, side)
        if side in "LR":
            P = (E, Q(m)) if part == "lo" else (E, Q(m) + gam)
        else:
            P = (Q(m), E) if part == "lo" else (Q(m) + gam, E)
        n = nlo if part == "lo" else nhi
        return self.normal(i, n, P, HALF)

    def tt_row(self, i, j, code):
        # code like '0u+1' : owner o, normal k, sign g
        o = int(code[0])
        k = code[1]
        g = int(code[2:])
        assert i < j and o in (i, j) and k in "uv" and g in (1, -1)
        To = self.T[o]
        Tt = self.T[j if o == i else i]
        n = To[k]
        K = iadd(I(HALF), imul(iadd(iabs(idot(n, Tt["u"])), iabs(idot(n, Tt["v"]))), I(HALF)))
        Xi, Yi, Xj, Yj = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        gi = I(Q(g))
        coef = {Xj: imul(n[0], I(Q(-g))), Yj: imul(n[1], I(Q(-g))), Xi: imul(n[0], gi), Yi: imul(n[1], gi)}
        dz = (I(self.zeta[Xj] - self.zeta[Xi]), I(self.zeta[Yj] - self.zeta[Yi]))
        rhs = iadd(imul(idot(n, dz), gi), ineg(K))
        return (coef, rhs)

    def tc_row(self, i, key, opt):
        T = self.T[i]
        cxl, cxh, cyl, cyh = self.st["cores"][key]
        X, Y = 2 * i, 2 * i + 1
        hs = s / 2
        hw = (T["w"][0] / 2, T["w"][1] / 2)
        if opt == "xr":
            return self.axis(X, -1, iadd(I(-(cxl + hs)), ineg(hw)))
        if opt == "xl":
            return self.axis(X, 1, iadd(I(cxh - hs), ineg(hw)))
        if opt == "yu":
            return self.axis(Y, -1, iadd(I(-(cyl + hs)), ineg(hw)))
        if opt == "yd":
            return self.axis(Y, 1, iadd(I(cyh - hs), ineg(hw)))
        n = T[opt[0]]
        K = iadd(I(HALF), imul(T["w"], I(hs)))          # 1/2 + s w/2
        # max / min of n.(c - zeta) over the centre box, by enumerating the 4 corners x interval n
        vals = []
        for cx in (cxl, cxh):
            for cy in (cyl, cyh):
                vals.append(idot(n, (I(cx - self.zeta[X]), I(cy - self.zeta[Y]))))
        mx = max(v[1] for v in vals)
        mn = min(v[0] for v in vals)
        if opt[1] == "+":
            return ({X: n[0], Y: n[1]}, iadd(I(mx), ineg(K)))
        return ({X: ineg(n[0]), Y: ineg(n[1])}, iadd(I(-mn), ineg(K)))

    def options(self, dname):
        p = dname.split(":")
        if p[0] == "pk":
            i, side = int(p[1]), p[2]
            if self.valid_end(i, side) is None:
                return None
            out = {"np": [dname + ":np"]}
            cov = self.covering(self.valid_end(i, side), side) if self.coupled else None
            for m in range(5):
                rows = [dname + f":m{m}:p", dname + f":m{m}:lo", dname + f":m{m}:hi"]
                if cov is not None:
                    if m >= 1:
                        rows.append(dname + f":m{m}:lc")
                    if m <= 3:
                        rows.append(dname + f":m{m}:hc")
                out[f"m{m}"] = rows
            return out
        if p[0] == "tt":
            i, j = int(p[1]), int(p[2])
            assert 0 <= i < j < self.N
            out = {}
            for o in (i, j):
                for k in "uv":
                    for g in (1, -1):
                        out[f"{o}{k}{'+' if g > 0 else '-'}"] = [f"tt:{i}:{j}:{o}{k}{g:+d}"]
            return out
        if p[0] == "tc":
            i, key = int(p[1]), p[2]
            assert key in self.st["cores"] and 0 <= i < self.N
            return {o: [dname + ":" + o] for o in ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")}
        raise ValueError(dname)

    def farkas(self, pairs):
        Slo, Shi = {}, {}
        rhs = Q(0)
        for name, y in pairs:
            assert y > 0
            coef, r = self.row(name)
            rhs += y * r[1]
            for j, c in coef.items():
                Slo[j] = Slo.get(j, Q(0)) + y * c[0]
                Shi[j] = Shi.get(j, Q(0)) + y * c[1]
        slack = sum(max(abs(Slo[j]), abs(Shi[j])) * self.hw[j] for j in Slo)
        return -(rhs + slack)


def check_tree(inst, tree, allowed, stats):
    if "e" in tree:
        assert inst.empty, "claimed empty Z but Z nonempty"
        stats["leaves"] += 1
        return
    assert not inst.empty or True
    if "f" in tree:
        assert not inst.empty
        pairs = []
        for name, y in tree["f"]:
            assert name in allowed or (inst.coupled and name.startswith("ch:")), ("row not on path", name)
            pairs.append((name, Q(y)))
        marg = inst.farkas(pairs)
        assert marg > 0, ("Farkas margin not positive", marg)
        stats["leaves"] += 1
        stats["minmarg"] = min(stats["minmarg"], marg / sum(y for n, y in pairs))
        return
    if "z" in tree:
        j, c = int(tree["z"][0]), Q(tree["z"][1])
        assert 0 <= j < len(inst.lo)
        for side in ("lo", "hi"):
            child = Inst(*inst.args, zsplits=inst.zsplits + [(j, c, side)], coupled=inst.coupled)
            check_tree(child, tree[side], allowed, stats)
        stats["zsplits"] = stats.get("zsplits", 0) + 1
        return
    dname = tree["b"]
    opts = inst.options(dname)
    assert opts is not None, ("invalid disjunction", dname)
    assert set(tree["c"].keys()) == set(opts.keys()), ("options incomplete", dname)
    for on, sub in tree["c"].items():
        check_tree(inst, sub, allowed | set(opts[on]), stats)


def covers(leaves, N, init, depth, init_boxes=None):
    """leaves: set of boxes (tuples of (m0,m1) per dim).  Check that they tile
    [MMIN,MMAX]^N as an init^N grid refined by repeated bisection (any dimension,
    at most depth*N... levels): recursively, a box is either a leaf, or there is a
    dimension along which every leaf inside the box has at most half its width;
    it is then split at the midpoint of that dimension.  Leaves must be used once."""
    step = (MMAX - MMIN) / init
    grid = [(MMIN + k * step, MMIN + (k + 1) * step) for k in range(init)]
    used = set()
    L = list(leaves)

    def inside(lf, box):
        return all(box[i][0] <= lf[i][0] and lf[i][1] <= box[i][1] for i in range(N))

    def rec(box, cand):
        key = tuple(box)
        if key in leaves:
            used.add(key)
            return True
        inner = [lf for lf in cand if inside(lf, box)]
        if not inner:
            return False
        for dim in range(N):
            a, b = box[dim]
            half = (b - a) / 2
            if all(lf[dim][1] - lf[dim][0] <= half for lf in inner):
                mid = a + half
                ok = True
                for part in ((a, mid), (mid, b)):
                    nb = list(box)
                    nb[dim] = part
                    ok = rec(nb, inner) and ok
                return ok
        return False
    if init_boxes is not None:
        ok = all(rec(list(b), L) for b in init_boxes)
    else:
        ok = all(rec([grid[c[i]] for i in range(N)], L) for c in itertools.product(range(init), repeat=N))
    return ok and used == leaves


_W = {}


def _winit(prefix):
    if prefix == "m":
        _W["structs"] = [pattern_structure(k) for k in moving_patterns()]
    else:
        _W["structs"] = [structure([tuple(c) for c in r]) for r in orbit_reps()]


def verify_job(args):
    """verify one job; returns (name, record or None, error or None, open leaves of a single)."""
    cdir, base, js, opens_single = args
    name = js["job"]
    si, regions, signs = js["si"], [tuple(r) for r in js["regions"]], js["signs"]
    st = _W["structs"][si]
    stats = {"leaves": 0, "minmarg": Q(10 ** 9), "boxes": 0}
    leaves = set()
    try:
        openl = set(tuple((Q(x[0]), Q(x[1])) for x in b[:len(regions)]) for b in js["open"])
        if base != "singles" and openl:
            # incomplete pair/triple job: it cannot contribute to the closure; not checked
            return name, {"si": si, "regions": [list(r) for r in regions], "signs": signs, "boxes": js["boxes"],
                          "leaves": 0, "zsplits": 0, "complete": False, "fdomain": "init_boxes" in js,
                          "checked": False, "min_norm_margin": None}, None, None
        with gzip.open(os.path.join(cdir, name + ".jsonl.gz"), "rt") as fh:
            for line in fh:
                rec = json.loads(line)
                box = [(Q(b[0]), Q(b[1])) for b in rec["box"]]
                inst = Inst(st, regions, rec["box"], signs, coupled=base.startswith("c"))
                check_tree(inst, rec["tree"], set(), stats)
                leaves.add(tuple(box))
                stats["boxes"] += 1
        single_open = None
        ib = None
        if base == "singles":
            part = covers(leaves | openl, 1, js["init"], js["depth"]) and not (leaves & openl)
            assert part, "single leaves do not partition the domain"
            single_open = sorted(b[0] for b in openl)
            complete = len(openl) == 0
        else:
            if "init_boxes" in js:
                fls = []
                for q in range(len(regions)):
                    key = (si, tuple(regions[q]), signs[q])
                    assert key in opens_single, ("single job missing for F-domain", key)
                    fls.append(opens_single[key])
                expect = set(tuple(p) for p in itertools.product(*fls))
                got = set(tuple((Q(x[0]), Q(x[1])) for x in b) for b in js["init_boxes"])
                assert expect == got, "F-domain initial boxes differ from the single open leaves"
                ib = sorted(got)
            complete = (len(openl) == 0) and covers(leaves, len(regions), js["init"], js["depth"], ib)
        rec = {"si": si, "regions": [list(r) for r in regions], "signs": signs,
               "boxes": stats["boxes"], "leaves": stats["leaves"],
               "zsplits": stats.get("zsplits", 0), "complete": complete,
               "fdomain": ib is not None, "checked": True,
               "min_norm_margin": float(stats["minmarg"]) if stats["leaves"] else None}
        return name, rec, None, single_open
    except AssertionError as e:
        return name, None, str(e), None


def verify_family(cdir, prefix, structs, report, check_holes=None, procs=1):
    import multiprocessing as mp
    opens_single = {}
    _W["structs"] = structs
    for base in ("singles", "pairs", "triples", "cpairs", "ctriples"):
        level = prefix + base
        sp = os.path.join(cdir, f"{level}_summary.json")
        if not os.path.exists(sp):
            continue
        with open(sp) as fh:
            summ = json.load(fh)
        sel = os.environ.get("C14X_VERIFY_JOBS")
        if sel and base != "singles":
            # optional restriction to a list of job names (the others are simply not used;
            # singles are always verified because they define the F-domains)
            with open(sel) as fh:
                keep = set(json.load(fh))
            summ = [js for js in summ if js["job"] in keep]
        for js in summ:
            if check_holes is not None:
                check_holes(js["si"], structs[js["si"]])
        # pass only the F-domain entries each job needs
        args = []
        for js in summ:
            need = {}
            if base != "singles":
                for q, r in enumerate(js["regions"]):
                    key = (js["si"], tuple(r), js["signs"][q])
                    if key in opens_single:
                        need[key] = opens_single[key]
            args.append((cdir, base, js, need))
        if procs > 1 and len(args) > 1:
            ctx = mp.get_context("fork")
            with ctx.Pool(procs, initializer=_winit, initargs=(prefix,)) as pool:
                results = pool.map(verify_job, args, chunksize=4)
        else:
            results = [verify_job(a) for a in args]
        for (name, rec, err, sopen), js in zip(results, summ):
            if err is not None:
                report["fail"].append([name, err])
                print("FAIL", name, err, flush=True)
                continue
            report["jobs"][name] = rec
            if base == "singles":
                opens_single[(js["si"], tuple(js["regions"][0]), js["signs"][0])] = sopen


def closure_of(report, prefix, structs, labs):
    """A multiset of three cells is excluded if some sub-multiset (one, two or all three
    cells) is closed: for every sign combination either the job of that sub-multiset is
    complete, or (for two or three cells) the single job of one of its cells with its sign
    is complete (then that sign combination is excluded by the single)."""
    def norm(r):
        return (r[0], "*", r[1], "*") if len(r) == 2 else tuple(r)

    jobidx = {}
    for name, j in report["jobs"].items():
        level = name.split("_")[0]
        if (level[0] == "m") != (prefix == "m"):
            continue
        jobidx[(level, j["si"], tuple(norm(r) for r in j["regions"]), tuple(j["signs"]))] = j["complete"]

    memo = {}

    def fam_closed(si, regs):
        key = (si, regs)
        if key in memo:
            return memo[key]
        N = len(regs)
        level = prefix + {1: "singles", 2: "pairs", 3: "triples"}[N]
        ok = True
        clevel = prefix + {1: "singles", 2: "cpairs", 3: "ctriples"}[N]
        for sg in itertools.product((1, -1), repeat=N):
            if jobidx.get((level, si, regs, sg), False) or (N >= 2 and jobidx.get((clevel, si, regs, sg), False)):
                continue
            if N >= 2 and any(jobidx.get((prefix + "singles", si, (regs[q],), (sg[q],)), False) for q in range(N)):
                continue
            ok = False
            break
        memo[key] = ok
        return ok

    closure = []
    for si, st in enumerate(structs):
        cells = [(ix, lx, iy, ly) for ix, cxx in enumerate(st["cx"]) for lx in labs(cxx)
                 for iy, cyy in enumerate(st["cy"]) for ly in labs(cyy)]
        open_multisets = []
        for ms in itertools.combinations_with_replacement(cells, 3):
            hit = any(fam_closed(si, (r,)) for r in ms)
            if not hit:
                hit = any(fam_closed(si, (ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2)))
            if not hit:
                hit = fam_closed(si, ms)
            if not hit:
                open_multisets.append(ms)
        closure.append({"si": si, "holes": str(st["holes"]),
                        "cells": [list(c) for c in cells],
                        "open_multisets": [[list(r) for r in ms] for ms in open_multisets]})
    return closure


def main():
    cdir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "certs")
    reps = orbit_reps()
    assert len(reps) == 21
    structs = [structure([tuple(c) for c in r]) for r in reps]
    report = {"jobs": {}, "fail": []}

    def chk_const(si, st):
        assert [list(c) for c in reps[si]] == [list(c) for c in st["holes"]]
    procs = int(os.environ.get("C14X_VERIFY_PROCS", "1"))
    verify_family(cdir, "", structs, report, chk_const, procs)

    def labs_c(comp):
        return [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]
    report["closure"] = closure_of(report, "", structs, labs_c)
    # moving-hole family
    mkeys = moving_patterns()
    report["n_moving_patterns"] = len(mkeys)
    has_m = any(os.path.exists(os.path.join(cdir, f"m{b}_summary.json")) for b in ("singles", "pairs", "triples"))
    if has_m:
        # cross-check the producer's pattern list (data only) against the independent enumeration
        pj = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w14_patterns.json")
        with open(pj) as fh:
            plist = json.load(fh)
        assert len(plist) == len(mkeys), ("pattern count differs", len(plist), len(mkeys))
        for p, key in zip(plist, mkeys):
            cells = []
            for ch in p["chains"]:
                t, a, b0, b1 = ch
                cells.append(tuple(sorted(((j, a) if t == "H" else (a, j)) for j in range(b0, b1 + 1))))
            pk = (tuple(sorted(cells)), tuple(sorted(tuple(h) for h in p["fixed_holes"])))
            assert pk == key, ("pattern order/content differs", pk, key)
        mstructs = [pattern_structure(k) for k in mkeys]
        verify_family(cdir, "m", mstructs, report, None, procs)

        def labs_m(comp):
            b = comp[2]
            return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
        report["closure_moving"] = closure_of(report, "m", mstructs, labs_m)
    out = os.path.join(cdir, "verify.json")
    with open(out, "w") as fh:
        json.dump(report, fh, indent=1)
    nj = len(report["jobs"])
    nc = sum(1 for j in report["jobs"].values() if j["complete"])
    print(f"jobs verified: {nj}, complete tilings: {nc}, failures: {len(report['fail'])}")
    tot = 0
    for c in report["closure"]:
        tot += len(c["open_multisets"])
        print("structure", c["si"], c["holes"], "open multisets:", len(c["open_multisets"]))
    print("constant-hole structures with open multisets:", sum(1 for c in report["closure"] if c["open_multisets"]), "of 21")
    if "closure_moving" in report:
        nm = sum(1 for c in report["closure_moving"] if c["open_multisets"])
        print("moving-hole patterns with open multisets:", nm, "of", len(report["closure_moving"]))
    print("moving-hole patterns enumerated independently:", len(mkeys))
    print("VERIFY PASS" if not report["fail"] else "VERIFY FAIL")


if __name__ == "__main__":
    main()
