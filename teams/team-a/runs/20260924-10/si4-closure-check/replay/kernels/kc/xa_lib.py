"""xa_lib.py -- auditor's OWN exact library for replaying the c14-struct-decide
certificates (xaudit-c14-struct-decide).  Imports NOTHING from the producer.

Everything is re-derived from the geometry (auditor's derivation in REPORT.txt):
  * hole-pair orbit representatives (8 symmetries of the 4x4 cell grid);
  * W14 core bounds by a forward/backward longest-path pass per row (column);
  * the guaranteed 4-covered open set X4 (Y4) by an event sweep, its complement
    components, liveness by the exact test (len + gamma)^2 >= 2;
  * moving-hole patterns by the auditor's own enumeration (slider sets);
  * tilt-box enclosures (c, a monotone; w unimodal; f decreasing; sqrt2 upper
    bound 665857/470832, a Pell convergent, tighter than the producer's);
  * every relaxation row from its name, in centred variables, and the interval
    Farkas test  sum_i y_i rho_i^hi + sum_j max|S_j| hw_j < 0.
Exact Fractions only.  Floats never enter a decision.
"""
from fractions import Fraction as Fr
import itertools

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S                       # 3693/5000
GAM = V - 4                         # 1689/2500
IOTA = (1 - S) / 2                  # 63/8000
SIG0 = 1 - D / 64
MMIN = Fr(1, 128)
MMAX = Fr(41422, 100000)
R2HI = Fr(665857, 470832)           # > sqrt2  (665857^2 - 2*470832^2 = 1)
R2LO = Fr(470832 * 2, 665857)       # < sqrt2  (= 2/R2HI)
assert R2HI * R2HI > 2 > R2LO * R2LO
assert MMAX * MMAX + 2 * MMAX - 1 > 0          # MMAX > sqrt2 - 1
assert D == Fr(3693, 5000) and GAM == Fr(1689, 2500)


def is_live(length):
    """exact: length >= sqrt2 - gamma  <=>  (length + gamma)^2 >= 2 (length >= 0)."""
    return length >= 0 and (length + GAM) ** 2 >= 2


# ---------------------------------------------------------------- symmetries
SYMS = [(t, fx, fy) for t in (0, 1) for fx in (0, 1) for fy in (0, 1)]


def sym(g, cell):
    t, fx, fy = g
    k, l = cell
    if t:
        k, l = l, k
    if fx:
        k = 3 - k
    if fy:
        l = 3 - l
    return (k, l)


def hole_orbits():
    """list of (representative, orbit size); representative = lexicographically
    least sorted image; list sorted by representative."""
    allpairs = list(itertools.combinations([(k, l) for k in range(4) for l in range(4)], 2))
    rep_of = {}
    for p in allpairs:
        imgs = [tuple(sorted(sym(g, c) for c in p)) for g in SYMS]
        rep_of[p] = min(imgs)
    reps = sorted(set(rep_of.values()))
    size = {r: sum(1 for p in allpairs if rep_of[p] == r) for r in reps}
    return [(r, size[r]) for r in reps]


# ---------------------------------------------------------------- tokens -> bounds
class Token:
    """a near-axis core: x-range [xa,xb] and y-range [ya,yb] of its lower-left
    corner (p, q); rowfix / colfix: the constant row / column index when the
    corresponding coordinate is pinned to a gap, else None."""
    __slots__ = ("xa", "xb", "ya", "yb", "rowfix", "colfix")

    def __init__(self, xa, xb, ya, yb, rowfix, colfix):
        self.xa, self.xb, self.ya, self.yb = xa, xb, ya, yb
        self.rowfix, self.colfix = rowfix, colfix


def chain_bounds(toks):
    """W1 walls + W2 chains, longest paths.  Returns lists Plo, Phi, Qlo, Qhi."""
    n = len(toks)
    Plo = [max(t.xa, IOTA) for t in toks]
    Phi = [min(t.xb, V - S - IOTA) for t in toks]
    Qlo = [max(t.ya, IOTA) for t in toks]
    Qhi = [min(t.yb, V - S - IOTA) for t in toks]
    # x-chains: tokens sharing a fixed row index, ordered by their x-ranges
    for lo, hi, key, a_, b_ in ((Plo, Phi, "rowfix", "xa", "xb"), (Qlo, Qhi, "colfix", "ya", "yb")):
        groups = {}
        for i, t in enumerate(toks):
            r = getattr(t, key)
            if r is not None:
                groups.setdefault(r, []).append(i)
        for r, idx in groups.items():
            idx.sort(key=lambda i: getattr(toks[i], a_))
            for u, v in zip(idx, idx[1:]):
                # ranges must be strictly ordered, else no chain may be used
                assert getattr(toks[u], b_) < getattr(toks[v], a_), "unordered ranges in a chain"
            for u, v in zip(idx, idx[1:]):          # forward pass (lower bounds)
                if lo[u] + SIG0 > lo[v]:
                    lo[v] = lo[u] + SIG0
            for u, v in reversed(list(zip(idx, idx[1:]))):   # backward pass (upper bounds)
                if hi[v] - SIG0 < hi[u]:
                    hi[u] = hi[v] - SIG0
    for i in range(n):
        assert Plo[i] <= Phi[i] and Qlo[i] <= Qhi[i], "infeasible W14 bounds"
    return Plo, Phi, Qlo, Qhi


def cover4(ivals):
    """open set {x in (0,V): #{(a,b): a<x<b} >= 4} as sorted disjoint open intervals."""
    pts = sorted(set([Fr(0), V] + [a for a, b in ivals] + [b for a, b in ivals]))

    def cnt(x):
        return sum(1 for a, b in ivals if a < x < b)
    out = []
    for a, b in zip(pts, pts[1:]):
        if cnt((a + b) / 2) >= 4:
            if out and out[-1][1] == a and cnt(a) >= 4:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
    return out


def complement_components(opens):
    comps = []
    cur = Fr(0)
    for a, b in opens:
        comps.append((cur, a))
        cur = b
    comps.append((cur, V))
    return comps


def bands_meeting(a, b):
    return [k for k in range(4) if max(a, k * S + D) < min(b, (k + 1) * S)]


class Struct:
    """relaxation data of one hole structure / pattern."""

    def __init__(self, toks, keys, holebands_x=None, holebands_y=None, tag=None):
        self.tag = tag
        Plo, Phi, Qlo, Qhi = chain_bounds(toks)
        self.cores = {}
        for i, k in enumerate(keys):
            self.cores[k] = (Plo[i] + S / 2, Phi[i] + S / 2, Qlo[i] + S / 2, Qhi[i] + S / 2)
        self.X4 = cover4([(Phi[i], Plo[i] + S) for i in range(len(toks))])
        self.Y4 = cover4([(Qhi[i], Qlo[i] + S) for i in range(len(toks))])
        self.bounds = (Plo, Phi, Qlo, Qhi)
        self.cx = self._live(self.X4, holebands_x)
        self.cy = self._live(self.Y4, holebands_y)

    @staticmethod
    def _live(opens, holebands):
        live = []
        for a, b in complement_components(opens):
            if is_live(b - a):
                bm = bands_meeting(a, b)
                assert bm, "live component meets no band"
                if holebands is not None:
                    hb = [k for k in bm if k in holebands]
                    # a live component must meet a hole band; non-hole bands lie in X4
                    assert hb and hb == bm, ("live component / hole bands", a, b, bm, holebands)
                    bm = hb
                live.append((a, b, bm))
        return live


def const_struct(holes):
    toks, keys = [], []
    for k in range(4):
        for l in range(4):
            if (k, l) not in holes:
                toks.append(Token(k * S, k * S + D, l * S, l * S + D, l, k))
                keys.append(f"{k}{l}")
    K = sorted(set(k for k, l in holes))
    L = sorted(set(l for k, l in holes))
    return Struct(toks, keys, K, L, tag=tuple(holes))


# ---------------------------------------------------------------- moving patterns (own enumeration)
def moving_patterns():
    """Auditor's enumeration.  Column slider (l, k): row l, band k, cells (k,l),(k+1,l).
    Row slider (k, l): column k, band l, cells (k,l),(k,l+1).  Constraints: a column
    slider and a row slider share no cell; two sliders of one line sharing a cell are
    in consecutive bands (then chained); #chains in {1,2}; the 14 - #sliders fixed
    tokens fill all untouched cells but 2 - #chains.  Canonical key: min over the 8
    symmetries of (sorted chain cell tuples, sorted fixed holes)."""
    col_opts = [(l, k) for l in range(4) for k in range(3)]
    row_opts = [(k, l) for k in range(4) for l in range(3)]
    keys = set()
    nsl_max = 6
    allsl = [("C",) + o for o in col_opts] + [("R",) + o for o in row_opts]
    for r in range(1, nsl_max + 1):
        for comb in itertools.combinations(allsl, r):
            cells_of = []
            for t, a, b in comb:
                if t == "C":
                    l, k = a, b
                    cells_of.append(((k, l), (k + 1, l)))
                else:
                    k, l = a, b
                    cells_of.append(((k, l), (k, l + 1)))
            # union-find on shared cells
            par = list(range(r))

            def f(x):
                while par[x] != x:
                    par[x] = par[par[x]]
                    x = par[x]
                return x
            ok = True
            for i in range(r):
                for j in range(i + 1, r):
                    if set(cells_of[i]) & set(cells_of[j]):
                        if comb[i][0] != comb[j][0] or comb[i][1] != comb[j][1]:
                            ok = False          # different lines (or column vs row slider)
                        par[f(i)] = f(j)
                if not ok:
                    break
            if not ok:
                continue
            groups = {}
            for i in range(r):
                groups.setdefault(f(i), set()).update(cells_of[i])
            nch = len(groups)
            if nch > 2:
                continue
            chain_cells = [tuple(sorted(g)) for g in groups.values()]
            # chain with n sliders must cover n+1 cells (consecutive bands on one line)
            for root, g in groups.items():
                nmem = sum(1 for i in range(r) if f(i) == root)
                assert len(g) == nmem + 1
            used = set(c for g in chain_cells for c in g)
            free = [(k, l) for k in range(4) for l in range(4) if (k, l) not in used]
            nfix = 14 - r
            nholes = len(free) - nfix
            if nholes != 2 - nch:
                raise AssertionError("count identity fails")
            for holes in itertools.combinations(free, nholes):
                best = None
                for g in SYMS:
                    key = (tuple(sorted(tuple(sorted(sym(g, c) for c in ch)) for ch in chain_cells)),
                           tuple(sorted(sym(g, c) for c in holes)))
                    if best is None or key < best:
                        best = key
                keys.add(best)
    return sorted(keys)


def pattern_struct(key):
    groups, holes = key
    toks, keys = [], []
    used = set()
    for g in groups:
        used |= set(g)
        ks = sorted(set(c[0] for c in g))
        ls = sorted(set(c[1] for c in g))
        if len(ls) == 1:        # horizontal chain: column sliders in bands ks[0] .. ks[-1]-1
            l = ls[0]
            for j in range(ks[0], ks[-1]):
                toks.append(Token(j * S + D, (j + 1) * S, l * S, l * S + D, l, None))
        else:                   # vertical chain: row sliders
            assert len(ks) == 1
            k = ks[0]
            for j in range(ls[0], ls[-1]):
                toks.append(Token(k * S, k * S + D, j * S + D, (j + 1) * S, None, k))
    for k in range(4):
        for l in range(4):
            if (k, l) not in used and (k, l) not in holes:
                toks.append(Token(k * S, k * S + D, l * S, l * S + D, l, k))
    assert len(toks) == 14
    keys = [str(i) for i in range(14)]
    return Struct(toks, keys, None, None, tag=key)


# ---------------------------------------------------------------- intervals (tuples)
def ia(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ineg(x):
    return (-x[1], -x[0])


def imul(x, y):
    a, b, c, d = x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]
    return (min(a, b, c, d), max(a, b, c, d))


def iscal(x, q):
    return (x[0] * q, x[1] * q) if q >= 0 else (x[1] * q, x[0] * q)


def iabs(x):
    if x[0] >= 0:
        return x
    if x[1] <= 0:
        return (-x[1], -x[0])
    return (Fr(0), max(-x[0], x[1]))


def pt(q):
    return (q, q)


def cfun(m):
    return (1 - m * m) / (1 + m * m)


def afun(m):
    return 2 * m / (1 + m * m)


def ffun(w):
    return w - GAM * (w * w - 1)


class TiltBox:
    def __init__(self, m0, m1, sg):
        assert 0 < m0 <= m1 < 1 and sg in (1, -1)
        self.c = (cfun(m1), cfun(m0))
        self.a = (afun(m0), afun(m1))
        w0, w1 = cfun(m0) + afun(m0), cfun(m1) + afun(m1)
        wlo = min(w0, w1)
        # dw/dm = -2(m^2+2m-1)/(1+m^2)^2 : increasing below sqrt2-1, decreasing above
        if m1 * m1 + 2 * m1 - 1 <= 0:
            whi = w1
        elif m0 * m0 + 2 * m0 - 1 >= 0:
            whi = w0
        else:
            whi = R2HI
        self.w = (wlo, whi)
        self.f = (ffun(whi), ffun(wlo))
        self.sg = sg
        sa = self.a if sg > 0 else ineg(self.a)
        self.u = (self.c, sa)
        self.v = (ineg(sa), self.c)
        # outward normals of the two edges at the extreme vertex of each side,
        # (low, high) = (smaller, larger) coordinate along the end line.
        # derived: u=(c, sg a), v=(-sg a, c); vertices z +- u/2 +- v/2.
        c, a = self.c, self.a
        mc, ma = ineg(c), ineg(a)
        if sg > 0:
            self.sides = {"L": ((mc, ma), (ma, c)),      # -u=(-c,-a) low, v=(-a,c) high
                          "R": ((a, mc), (c, a)),        # -v=(a,-c) low, u=(c,a) high
                          "B": ((mc, ma), (a, mc)),      # -u low(x<0), -v=(a,-c) high
                          "T": ((ma, c), (c, a))}        # v=(-a,c) low, u high
        else:
            self.sides = {"L": ((ma, mc), (mc, a)),      # -v=(-a,-c) low, -u=(-c,a) high
                          "R": ((c, ma), (a, c)),        # u=(c,-a) low, v=(a,c) high
                          "B": ((ma, mc), (c, ma)),      # -v low, u=(c,-a) high
                          "T": ((mc, a), (a, c))}        # -u=(-c,a) low, v=(a,c) high


# ---------------------------------------------------------------- one relaxation instance
class Inst:
    def __init__(self, st, regions, boxes, signs, splits=()):
        self.st = st
        self.N = len(regions)
        self.T = [TiltBox(Fr(b[0]), Fr(b[1]), g) for b, g in zip(boxes, signs)]
        self.base = (st, regions, boxes, signs)
        self.splits = tuple(splits)
        self.ends = []
        lo, hi = [], []
        for i, reg in enumerate(regions):
            if len(reg) == 2:
                ix, lx, iy, ly = reg[0], "*", reg[1], "*"
            else:
                ix, lx, iy, ly = reg
            T = self.T[i]
            cx, cy = st.cx[ix], st.cy[iy]
            self.ends.append((cx[0], cx[1], cy[0], cy[1]))
            for (ea, eb, bands), lab in ((cx, lx), (cy, ly)):
                fl, fh = T.f
                L = T.w[0] / 2                 # container: z >= w/2 >= wlo/2
                H = V - T.w[0] / 2
                if ea > 0:                     # A inside J: z - f/2 >= ea
                    L = max(L, ea + fl / 2)
                if eb < V:
                    H = min(H, eb - fl / 2)
                if lab == "*":
                    pass
                elif lab[0] == "e":           # A meets exactly bands j..j2
                    j, j2 = int(lab[1]), int(lab[2])
                    assert j in bands and j2 in bands and j2 in (j, j + 1)
                    if j >= 1:
                        L = max(L, j * S + fl / 2)          # misses C_{j-1}
                    if j2 <= 2:
                        H = min(H, (j2 + 1) * S + D - fl / 2)   # misses C_{j2+1}
                    H = min(H, (j + 1) * S + fh / 2)         # meets C_j
                    L = max(L, j2 * S + D - fh / 2)          # meets C_j2
                else:
                    assert len(bands) == 2 and bands[1] == bands[0] + 1
                    g = (bands[0] + 1) * S
                    if lab == str(bands[0]):       # misses C_{k+1}
                        H = min(H, g + D - fl / 2)
                    elif lab == str(bands[1]):     # misses C_k
                        L = max(L, g + fl / 2)
                    elif lab == "B":
                        H = min(H, g + fh / 2)
                        L = max(L, g + D - fh / 2)
                    else:
                        raise AssertionError("bad label")
                lo.append(L)
                hi.append(H)
        for (j, c, side) in splits:
            assert 0 <= j < 2 * self.N
            if side == "lo":
                hi[j] = min(hi[j], c)
            else:
                lo[j] = max(lo[j], c)
        self.lo, self.hi = lo, hi
        self.empty = any(a > b for a, b in zip(lo, hi))
        if not self.empty:
            self.zeta = [(a + b) / 2 for a, b in zip(lo, hi)]
            self.hw = [(b - a) / 2 for a, b in zip(lo, hi)]
        self.cache = {}

    def child(self, j, c, side):
        return Inst(*self.base, splits=self.splits + ((j, c, side),))

    # -------- end of a component usable for poke windows
    def end(self, i, side):
        xa, xb, ya, yb = self.ends[i]
        E = {"L": xa, "R": xb, "B": ya, "T": yb}[side]
        if not (0 < E < V):
            return None
        opens = self.st.X4 if side in "LR" else self.st.Y4
        if side in "LB":
            ok = any(b == E for a, b in opens)
        else:
            ok = any(a == E for a, b in opens)
        return E if ok else None

    # -------- rows: returns (coef dict j -> interval, rhs upper end); row: sum coef*delta <= rhs
    def row(self, name):
        r = self.cache.get(name)
        if r is None:
            r = self._row(name)
            self.cache[name] = r
        return r

    def _normal_row(self, i, n, P, K):
        """n.(P - z_i) >= K   <=>   n.delta_i <= n.(P - zeta_i) - K ; rhs upper end."""
        X, Y = 2 * i, 2 * i + 1
        t = ia(iscal(n[0], P[0] - self.zeta[X]), iscal(n[1], P[1] - self.zeta[Y]))
        return ({X: n[0], Y: n[1]}, t[1] - K)

    def _row(self, name):
        p = name.split(":")
        if p[0] == "pk":
            i, side, opt = int(p[1]), p[2], p[3]
            part = p[4] if len(p) > 4 else None
            T = self.T[i]
            E = self.end(i, side)
            assert E is not None, "poke at an invalid end"
            var = 2 * i if side in "LR" else 2 * i + 1
            z = self.zeta[var]
            wl, wh = T.w
            if opt == "np":
                assert part is None
                if side in "LB":      # z - w/2 >= E  =>  -delta <= z - E - w/2 <= zeta - E - wl/2
                    return ({var: pt(Fr(-1))}, z - E - wl / 2)
                return ({var: pt(Fr(1))}, E - wl / 2 - z)      # z + w/2 <= E
            assert opt[0] == "m"
            m = int(opt[1:])
            assert 0 <= m <= 4
            if part == "p":
                if side in "LB":      # z - w/2 <= E  => delta <= E + wh/2 - zeta
                    return ({var: pt(Fr(1))}, E + wh / 2 - z)
                return ({var: pt(Fr(-1))}, z - E + wh / 2)     # z + w/2 >= E
            nlo, nhi = T.sides[side]
            if part == "lo":
                n, c = nlo, Fr(m)
            elif part == "hi":
                n, c = nhi, Fr(m) + GAM
            else:
                raise AssertionError("coupled/unknown poke part " + str(part))
            P = (E, c) if side in "LR" else (c, E)
            return self._normal_row(i, n, P, Fr(1, 2))
        if p[0] == "tt":
            i, j, code = int(p[1]), int(p[2]), p[3]
            assert 0 <= i < j < self.N
            o, k, g = int(code[0]), code[1], int(code[2:])
            assert o in (i, j) and k in "uv" and g in (1, -1)
            To = self.T[o]
            Tx = self.T[j if o == i else i]
            n = To.u if k == "u" else To.v
            hx = ia(iabs(ia(imul(n[0], Tx.u[0]), imul(n[1], Tx.u[1]))),
                    iabs(ia(imul(n[0], Tx.v[0]), imul(n[1], Tx.v[1]))))
            Klo = Fr(1, 2) + hx[0] / 2
            # g n.(z_j - z_i) >= K  <=>  -g n.delta_j + g n.delta_i <= g n.(zeta_j - zeta_i) - K
            dzx = self.zeta[2 * j] - self.zeta[2 * i]
            dzy = self.zeta[2 * j + 1] - self.zeta[2 * i + 1]
            t = ia(iscal(n[0], g * dzx), iscal(n[1], g * dzy))
            coef = {2 * j: iscal(n[0], -g), 2 * j + 1: iscal(n[1], -g),
                    2 * i: iscal(n[0], g), 2 * i + 1: iscal(n[1], g)}
            return (coef, t[1] - Klo)
        if p[0] == "tc":
            i, key, opt = int(p[1]), p[2], p[3]
            T = self.T[i]
            cxl, cxh, cyl, cyh = self.st.cores[key]
            X, Y = 2 * i, 2 * i + 1
            wl = T.w[0]
            h = S / 2
            if opt == "xr":     # x - w/2 >= cx + s/2
                return ({X: pt(Fr(-1))}, self.zeta[X] - cxl - h - wl / 2)
            if opt == "xl":     # x + w/2 <= cx - s/2
                return ({X: pt(Fr(1))}, cxh - h - wl / 2 - self.zeta[X])
            if opt == "yu":
                return ({Y: pt(Fr(-1))}, self.zeta[Y] - cyl - h - wl / 2)
            if opt == "yd":
                return ({Y: pt(Fr(1))}, cyh - h - wl / 2 - self.zeta[Y])
            n = T.u if opt[0] == "u" else T.v
            Klo = Fr(1, 2) + S * wl / 2
            dx = (cxl - self.zeta[X], cxh - self.zeta[X])
            dy = (cyl - self.zeta[Y], cyh - self.zeta[Y])
            t = ia(imul(n[0], dx), imul(n[1], dy))        # range of n.(c - zeta)
            if opt[1] == "+":       # n.(c - z) >= K  => n.delta <= n.(c-zeta) - K
                return ({X: n[0], Y: n[1]}, t[1] - Klo)
            assert opt[1] == "-"    # n.(z - c) >= K  => -n.delta <= -n.(c-zeta) - K
            return ({X: ineg(n[0]), Y: ineg(n[1])}, -t[0] - Klo)
        raise AssertionError("unknown / coupled row " + name)

    def options(self, dname):
        p = dname.split(":")
        if p[0] == "pk":
            i, side = int(p[1]), p[2]
            assert 0 <= i < self.N and side in ("L", "R", "B", "T") and len(p) == 3
            assert self.end(i, side) is not None, "poke disjunction at invalid end"
            out = {"np": [dname + ":np"]}
            for m in range(5):
                out[f"m{m}"] = [f"{dname}:m{m}:p", f"{dname}:m{m}:lo", f"{dname}:m{m}:hi"]
            return out
        if p[0] == "tt":
            i, j = int(p[1]), int(p[2])
            assert 0 <= i < j < self.N and len(p) == 3
            out = {}
            for o in (i, j):
                for k in "uv":
                    for g in (1, -1):
                        out[f"{o}{k}{'+' if g > 0 else '-'}"] = [f"tt:{i}:{j}:{o}{k}{g:+d}"]
            return out
        if p[0] == "tc":
            i, key = int(p[1]), p[2]
            assert 0 <= i < self.N and key in self.st.cores and len(p) == 3
            return {o: [f"{dname}:{o}"] for o in ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")}
        raise AssertionError("unknown disjunction " + dname)

    def farkas_margin(self, pairs):
        """returns -(sum y rho_hi + sum_j max|S_j| hw_j); valid leaf iff > 0."""
        Slo, Shi = {}, {}
        R = Fr(0)
        for name, y in pairs:
            assert y > 0
            coef, rhi = self.row(name)
            R += y * rhi
            for j, c in coef.items():
                Slo[j] = Slo.get(j, 0) + y * c[0]
                Shi[j] = Shi.get(j, 0) + y * c[1]
        slack = sum(max(abs(Slo[j]), abs(Shi[j])) * self.hw[j] for j in Slo)
        return -(R + slack)


def check_tree(inst, tree, allowed, st):
    """recursive exact check of one certificate tree; raises AssertionError."""
    if "e" in tree:
        assert inst.empty, "empty-leaf claimed on nonempty Z"
        st["leaves"] += 1
        return
    if "f" in tree:
        assert not inst.empty
        pairs = []
        for name, y in tree["f"]:
            assert name in allowed, ("row not on path", name)
            pairs.append((name, Fr(y)))
        mg = inst.farkas_margin(pairs)
        assert mg > 0, ("Farkas margin not positive", str(mg))
        st["leaves"] += 1
        tot = sum(y for _, y in pairs)
        r = mg / tot
        if st["minmarg"] is None or r < st["minmarg"]:
            st["minmarg"] = r
        return
    if "z" in tree:
        j, c = int(tree["z"][0]), Fr(tree["z"][1])
        assert 0 <= j < 2 * inst.N
        for side in ("lo", "hi"):
            check_tree(inst.child(j, c, side), tree[side], allowed, st)
        st["splits"] += 1
        return
    dname = tree["b"]
    opts = inst.options(dname)
    assert set(tree["c"].keys()) == set(opts.keys()), ("options incomplete", dname)
    for on, sub in tree["c"].items():
        check_tree(inst, sub, allowed | frozenset(opts[on]), st)
