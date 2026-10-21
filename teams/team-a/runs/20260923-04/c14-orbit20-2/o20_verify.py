"""o20_verify.py -- INDEPENDENT exact verifier (worker c14-orbit20) for certificates of the
strengthened coupled relaxation R14X+ of a CONSTANT hole structure (written for orbit 20,
holes {(1,1),(2,2)}, but structure-generic).

Imports NOTHING from the producer (c14x/*) and nothing from other workers; only the standard
library and fractions.Fraction.  It re-derives from the definitions (C14X.md sections 1-3 for the
inherited families, ORBIT20.md for the new ones):
  * the W14 core bounds (Fix, W1, W2) by Bellman-Ford, X4/Y4 and the live components (these
    define the typing box and the poke ends);
  * the core-centre boxes used for the core variables: W14 bounds, optionally tightened by
    Lemma W+ ('wl');
  * tilt enclosures on a tilt box, the variable box Z (B1-B3 and core boxes, spatial splits);
  * every row from its name: pk (np, p, lo, hi, lc, hc), tt, tc (coupled), ch (W2 base rows),
    aa (Lemma S1), ta (Lemma S2);
and checks a certificate tree: a branch lists ALL options of the disjunction (options are
enumerated here), a leaf uses only rows of options chosen on its path (and ch base rows), and
every leaf is an exact Farkas contradiction over the box Z (or Z is empty).

Usage:  python3 o20_verify.py CERT.json [CERT.json ...]
A CERT file: {"si" or "holes", "cells", "signs", "box" [[m0,m1],...], "strong": [...], "tree"} or a
jsonl.gz job file with records {"box", "tree"} plus a header file (see tile mode in ORBIT20.md).
Prints one line per certificate and 'O20 VERIFY PASS' at the end, or raises."""
import gzip
import json
import sys
from fractions import Fraction as Q

V = Q(11689, 2500)
s = Q(3937, 4000)
d = V - 4 * s
gam = V - 4
iota = (1 - s) / 2
sig0 = 1 - d / 64
EPS = Q(1, 64)
HALF = Q(1, 2)
SQ2LO, SQ2HI = Q(141421356, 10 ** 8), Q(141421357, 10 ** 8)
assert SQ2LO ** 2 < 2 < SQ2HI ** 2
MMIN, MMAX = Q(1, 128), Q(41422, 100000)
assert MMAX ** 2 + 2 * MMAX - 1 > 0


# ------------------------------------------------------------------ intervals (lo, hi)
def iv(a, b=None):
    return (Q(a), Q(a) if b is None else Q(b))


def iadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def ineg(x):
    return (-x[1], -x[0])


def isub(x, y):
    return iadd(x, ineg(y))


def imul(x, y):
    p = (x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1])
    return (min(p), max(p))


def iabs(x):
    if x[0] >= 0:
        return x
    if x[1] <= 0:
        return ineg(x)
    return (Q(0), max(-x[0], x[1]))


def imag(x):
    return max(abs(x[0]), abs(x[1]))


def idot(n, p):
    return iadd(imul(n[0], p[0]), imul(n[1], p[1]))


# ------------------------------------------------------------------ structure
def w14_bounds(occ, axis, wl=False):
    """bounds (lo, hi) of the core corner coordinate (p for axis 0, q for axis 1)."""
    lo, hi = {}, {}
    for c in occ:
        i = c[axis]
        lo[c] = max(i * s, iota)                       # Fix + W1
        hi[c] = min(i * s + d, V - s - iota)
    edges = []
    for a in occ:
        for b in occ:
            if a[1 - axis] == b[1 - axis] and a[axis] < b[axis]:
                g = sig0                                # W2 (same row / column, |other| <= d)
                if wl:
                    between = sum(1 for e in occ if e[1 - axis] == a[1 - axis] and a[axis] < e[axis] < b[axis])
                    g = max(g, s + between)             # Lemma W+ (between)
                edges.append((a, b, g))
    if wl:
        for c in occ:
            nb = sum(1 for e in occ if e[1 - axis] == c[1 - axis] and e[axis] < c[axis])
            na = sum(1 for e in occ if e[1 - axis] == c[1 - axis] and e[axis] > c[axis])
            lo[c] = max(lo[c], Q(nb))                   # Lemma W+ (walls)
            hi[c] = min(hi[c], V - s - na)
    for _ in range(100):
        ch = False
        for a, b, g in edges:
            if lo[a] + g > lo[b]:
                lo[b] = lo[a] + g
                ch = True
            if hi[b] - g < hi[a]:
                hi[a] = hi[b] - g
                ch = True
        if not ch:
            break
    else:
        raise AssertionError("Bellman-Ford did not converge")
    for c in occ:
        assert lo[c] <= hi[c]
    return lo, hi


def cover4(ivals):
    """open set {x in (0,V): #{(a,b): a<x<b} >= 4} as a sorted list of maximal open intervals."""
    pts = sorted(set([Q(0), V] + [p for I in ivals for p in I]))
    good = []
    for a, b in zip(pts, pts[1:]):
        m = (a + b) / 2
        if sum(1 for (u, v) in ivals if u < m < v) >= 4:
            if good and good[-1][1] == a and sum(1 for (u, v) in ivals if u < a < v) >= 4:
                good[-1] = (good[-1][0], b)
            else:
                good.append((a, b))
    return good


def build_structure(holes, wl):
    holes = [tuple(h) for h in holes]
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    out = {"holes": holes, "occ": occ}
    comps = {}
    for axis in (0, 1):
        lo, hi = w14_bounds(occ, axis, wl=False)          # components from the W14 bounds
        opens = cover4([(hi[c], lo[c] + s) for c in occ])
        pieces = []
        cur = Q(0)
        for a, b in opens:
            pieces.append((cur, a))
            cur = b
        pieces.append((cur, V))
        holeidx = sorted(set(h[axis] for h in holes))
        live = []
        for a, b in pieces:
            if b - a >= SQ2LO - gam:
                bands = [k for k in holeidx if max(a, k * s + d) < min(b, (k + 1) * s)]
                assert bands
                live.append((a, b, bands))
            else:
                assert b - a < SQ2LO - gam
        comps[axis] = live
        out["open4_%d" % axis] = opens
    out["cx"], out["cy"] = comps[0], comps[1]
    bx = w14_bounds(occ, 0, wl=wl)
    by = w14_bounds(occ, 1, wl=wl)
    out["cores"] = {f"{k}{l}": (bx[0][(k, l)] + s / 2, bx[1][(k, l)] + s / 2, by[0][(k, l)] + s / 2, by[1][(k, l)] + s / 2)
                    for (k, l) in occ}
    return out


# ------------------------------------------------------------------ tilts
def tilt(m0, m1, sg):
    m0, m1 = Q(m0), Q(m1)
    assert 0 <= m0 <= m1 <= MMAX and sg in (1, -1)
    C = lambda m: (1 - m * m) / (1 + m * m)
    A = lambda m: 2 * m / (1 + m * m)
    W = lambda m: C(m) + A(m)
    c = (C(m1), C(m0))
    a = (A(m0), A(m1))
    wl_ = min(W(m0), W(m1))
    if m1 * m1 + 2 * m1 - 1 <= 0:
        wh = W(m1)
    elif m0 * m0 + 2 * m0 - 1 >= 0:
        wh = W(m0)
    else:
        wh = SQ2HI
    fw = lambda w: w - gam * (w * w - 1)
    sa = a if sg > 0 else ineg(a)
    T = {"c": c, "a": a, "w": (wl_, wh), "f": (fw(wh), fw(wl_)), "u": (c, sa), "v": (ineg(sa), c), "sg": sg}
    # Lemma S2 lower bound of min_{|tau|<=EPS} w(t - tau)
    T["W"] = wl_ * (1 - EPS * EPS / 2) - imag(isub(c, a)) * EPS
    return T


def signof(x):
    return 1 if x[0] > 0 else (-1 if x[1] < 0 else 0)


def extreme_normals(T, side):
    """(n_low, n_high): outward edge normals at the extreme vertex of `side`, by their signs."""
    cand = [T["u"], T["v"], (ineg(T["u"][0]), ineg(T["u"][1])), (ineg(T["v"][0]), ineg(T["v"][1]))]
    if side in "LR":
        want = -1 if side == "L" else 1
        sel = [n for n in cand if signof(n[0]) == want]
        lo = [n for n in sel if signof(n[1]) == -1]
        hi = [n for n in sel if signof(n[1]) == 1]
    else:
        want = -1 if side == "B" else 1
        sel = [n for n in cand if signof(n[1]) == want]
        lo = [n for n in sel if signof(n[0]) == -1]
        hi = [n for n in sel if signof(n[0]) == 1]
    assert len(sel) == 2 and len(lo) == 1 and len(hi) == 1
    return lo[0], hi[0]


# ------------------------------------------------------------------ instance
class Inst:
    def __init__(self, st, cells, box, signs, strong, zs=()):
        self.st, self.cells, self.box, self.signs, self.strong = st, cells, box, signs, set(strong)
        self.zs = list(zs)
        self.N = len(cells)
        self.T = [tilt(b[0], b[1], g) for b, g in zip(box, signs)]
        self.keys = sorted(st["cores"])
        self.cv = {k: 2 * self.N + 2 * q for q, k in enumerate(self.keys)}
        lo, hi, ends = [], [], []
        for i, code in enumerate(cells):
            ix, lx, iy, ly = int(code[0]), code[1], int(code[2]), code[3]
            T = self.T[i]
            ex, ey = st["cx"][ix], st["cy"][iy]
            ends.append(((ex[0], ex[1]), (ey[0], ey[1])))
            for (e0, e1, bands), lab in ((ex, lx), (ey, ly)):
                L = T["w"][0] / 2                          # B1
                H = V - T["w"][0] / 2
                if e0 > 0:
                    L = max(L, e0 + T["f"][0] / 2)         # B2
                if e1 < V:
                    H = min(H, e1 - T["f"][0] / 2)
                if lab != "*":                             # B3, two hole bands k, k+1
                    assert len(bands) == 2 and bands[1] == bands[0] + 1
                    g = (bands[0] + 1) * s
                    if lab == str(bands[0]):
                        H = min(H, g + d - T["f"][0] / 2)
                    elif lab == str(bands[1]):
                        L = max(L, g + T["f"][0] / 2)
                    else:
                        assert lab == "B"
                        H = min(H, g + T["f"][1] / 2)
                        L = max(L, g + d - T["f"][1] / 2)
                lo.append(L)
                hi.append(H)
        self.ends = ends
        for k in self.keys:
            b = st["cores"][k]
            lo += [b[0], b[2]]
            hi += [b[1], b[3]]
        for j, c, side in self.zs:
            c = Q(c)
            if side == "lo":
                hi[j] = min(hi[j], c)
            else:
                assert side == "hi"
                lo[j] = max(lo[j], c)
        self.lo, self.hi = lo, hi
        self.empty = any(a > b for a, b in zip(lo, hi))
        if not self.empty:
            self.zeta = [(a + b) / 2 for a, b in zip(lo, hi)]
            self.hw = [(b - a) / 2 for a, b in zip(lo, hi)]

    # rows: (coef {var: interval}, rhs interval) meaning  sum coef*delta <= rhs  (delta = z - zeta)
    def end(self, i, side):
        (ex, ey) = self.ends[i]
        E = {"L": ex[0], "R": ex[1], "B": ey[0], "T": ey[1]}[side]
        if not (0 < E < V):
            return None
        opens = self.st["open4_0"] if side in "LR" else self.st["open4_1"]
        if side in "LB":
            assert any(b == E for (a, b) in opens)
        else:
            assert any(a == E for (a, b) in opens)
        return E

    def covering(self, E, side):
        ax = 0 if side in "LR" else 1
        o = 1 - ax
        out = []
        for k in self.keys:
            b = self.st["cores"][k]
            ga, gb = b[2 * ax + 1] - s / 2, b[2 * ax] + s / 2
            if (ga < E <= gb) if side in "LB" else (ga <= E < gb):
                out.append(k)
        if len(out) != 4:
            return None
        out.sort(key=lambda k: self.st["cores"][k][2 * o])
        for p, q in zip(out, out[1:]):
            if not self.st["cores"][p][2 * o + 1] <= self.st["cores"][q][2 * o]:
                return None
        return out

    def ax_row(self, var, sgn, bound):
        return ({var: iv(sgn)}, iadd(bound, iv(-sgn * self.zeta[var])))

    def pt_row(self, i, n, P, K):
        X, Y = 2 * i, 2 * i + 1
        return ({X: n[0], Y: n[1]}, iadd(idot(n, (iv(P[0] - self.zeta[X]), iv(P[1] - self.zeta[Y]))), iv(-K)))

    def row(self, name):
        p = name.split(":")
        if p[0] == "pk":
            return self.pk(int(p[1]), p[2], p[3], p[4] if len(p) > 4 else None)
        if p[0] == "tt":
            return self.tt(int(p[1]), int(p[2]), p[3])
        if p[0] == "tc":
            return self.tc(int(p[1]), p[2], p[3])
        if p[0] == "ch":
            return self.ch(p[1], p[2], p[3])
        if p[0] == "aa":
            assert "aa" in self.strong
            return self.aa(p[1], p[2], p[3])
        if p[0] == "ta":
            assert "ta" in self.strong
            return self.ta(int(p[1]), p[2], p[3])
        raise ValueError(name)

    def pk(self, i, side, opt, part):
        T = self.T[i]
        E = self.end(i, side)
        assert E is not None
        X, Y = 2 * i, 2 * i + 1
        var = X if side in "LR" else Y
        hw = (T["w"][0] / 2, T["w"][1] / 2)
        if side in "LB":
            if opt == "np":
                assert part is None
                return self.ax_row(var, -1, iadd(iv(-E), ineg(hw)))     # z - w/2 >= E
            poke = self.ax_row(var, 1, iadd(iv(E), hw))                  # z - w/2 <= E
        else:
            if opt == "np":
                assert part is None
                return self.ax_row(var, 1, iadd(iv(E), ineg(hw)))       # z + w/2 <= E
            poke = self.ax_row(var, -1, iadd(iv(-E), hw))                # z + w/2 >= E
        assert opt[0] == "m"
        m = int(opt[1:])
        assert 0 <= m <= 4
        if part == "p":
            return poke
        nlo, nhi = extreme_normals(T, side)
        if part in ("lo", "hi"):
            n = nlo if part == "lo" else nhi
            t = Q(m) if part == "lo" else Q(m) + gam
            P = (E, t) if side in "LR" else (t, E)
            return self.pt_row(i, n, P, HALF)
        assert part in ("lc", "hc")
        cov = self.covering(E, side)
        assert cov is not None
        if part == "lc":
            assert m >= 1
            key, n, sg = cov[m - 1], nlo, 1
        else:
            assert m <= 3
            key, n, sg = cov[m], nhi, -1
        if side in "LR":
            vc = self.cv[key] + 1
            P = (E, self.zeta[vc] + sg * s / 2)
            coef = {X: n[0], Y: n[1], vc: ineg(n[1])}
        else:
            vc = self.cv[key]
            P = (self.zeta[vc] + sg * s / 2, E)
            coef = {X: n[0], Y: n[1], vc: ineg(n[0])}
        return (coef, iadd(idot(n, (iv(P[0] - self.zeta[X]), iv(P[1] - self.zeta[Y]))), iv(-HALF)))

    def tt(self, i, j, code):
        o, k, g = int(code[0]), code[1], int(code[2:])
        assert 0 <= i < j < self.N and o in (i, j) and k in "uv" and g in (1, -1)
        To = self.T[o]
        Tq = self.T[j if o == i else i]
        n = To[k]
        K = iadd(iv(HALF), imul(iadd(iabs(idot(n, Tq["u"])), iabs(idot(n, Tq["v"]))), iv(HALF)))
        Xi, Yi, Xj, Yj = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        # g n.(z_j - z_i) >= K
        coef = {Xj: imul(n[0], iv(-g)), Yj: imul(n[1], iv(-g)), Xi: imul(n[0], iv(g)), Yi: imul(n[1], iv(g))}
        rhs = iadd(imul(idot(n, (iv(self.zeta[Xj] - self.zeta[Xi]), iv(self.zeta[Yj] - self.zeta[Yi]))), iv(g)), ineg(K))
        return (coef, rhs)

    def tc(self, i, key, opt):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        CX, CY = self.cv[key], self.cv[key] + 1
        z = self.zeta
        K1 = ((T["w"][0] + s) / 2, (T["w"][1] + s) / 2)
        if opt == "xr":
            return ({X: iv(-1), CX: iv(1)}, iadd(ineg(K1), iv(z[X] - z[CX])))
        if opt == "xl":
            return ({X: iv(1), CX: iv(-1)}, iadd(ineg(K1), iv(z[CX] - z[X])))
        if opt == "yu":
            return ({Y: iv(-1), CY: iv(1)}, iadd(ineg(K1), iv(z[Y] - z[CY])))
        if opt == "yd":
            return ({Y: iv(1), CY: iv(-1)}, iadd(ineg(K1), iv(z[CY] - z[Y])))
        n = T[opt[0]]
        K = iadd(iv(HALF), imul(T["w"], iv(s / 2)))
        dz = (iv(z[CX] - z[X]), iv(z[CY] - z[Y]))
        if opt[1] == "+":        # n.(C - z) >= K
            return ({X: n[0], Y: n[1], CX: ineg(n[0]), CY: ineg(n[1])}, iadd(idot(n, dz), ineg(K)))
        assert opt[1] == "-"     # n.(z - C) >= K
        return ({X: ineg(n[0]), Y: ineg(n[1]), CX: n[0], CY: n[1]}, iadd(ineg(idot(n, dz)), ineg(K)))

    def ch(self, ax, a, b):
        A, B = self.st["cores"][a], self.st["cores"][b]
        i = 0 if ax == "x" else 1
        o = 1 - i
        assert max(A[2 * o + 1], B[2 * o + 1]) - min(A[2 * o], B[2 * o]) <= d
        assert A[2 * i + 1] <= B[2 * i]
        va, vb = self.cv[a] + i, self.cv[b] + i
        return ({va: iv(1), vb: iv(-1)}, iv(-sig0 - self.zeta[va] + self.zeta[vb]))

    @staticmethod
    def _lin(prim, s1, s2):
        if prim == "x":
            return Q(s1), Q(s2) * EPS
        return Q(s2) * EPS, Q(s1)

    def aa(self, a, b, opt):
        assert a < b and a in self.cv and b in self.cv
        prim, s1, s2 = opt[0], (1 if opt[1] == "+" else -1), (1 if opt[2] == "+" else -1)
        assert prim in "xy" and opt[1] in "+-" and opt[2] in "+-" and len(opt) == 3
        cx, cy = self._lin(prim, s1, s2)
        Xa, Ya, Xb, Yb = self.cv[a], self.cv[a] + 1, self.cv[b], self.cv[b] + 1
        z = self.zeta
        # cx*(Xb - Xa) + cy*(Yb - Ya) >= 1
        return ({Xb: iv(-cx), Xa: iv(cx), Yb: iv(-cy), Ya: iv(cy)},
                iv(cx * (z[Xb] - z[Xa]) + cy * (z[Yb] - z[Ya]) - 1))

    def ta(self, i, key, opt):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        CX, CY = self.cv[key], self.cv[key] + 1
        z = self.zeta
        K = (1 + T["W"]) / 2
        if opt[0] in "uv":
            n = T[opt[0]]
            g = 1 if opt[1] == "+" else -1
            assert opt[1] in "+-" and len(opt) == 2
            coef = {CX: imul(n[0], iv(-g)), CY: imul(n[1], iv(-g)), X: imul(n[0], iv(g)), Y: imul(n[1], iv(g))}
            return (coef, iadd(imul(idot(n, (iv(z[CX] - z[X]), iv(z[CY] - z[Y]))), iv(g)), iv(-K)))
        prim, s1, s2 = opt[0], (1 if opt[1] == "+" else -1), (1 if opt[2] == "+" else -1)
        assert prim in "xy" and len(opt) == 3
        cx, cy = self._lin(prim, s1, s2)
        # cx*(Xc - x) + cy*(Yc - y) >= K
        return ({CX: iv(-cx), X: iv(cx), CY: iv(-cy), Y: iv(cy)}, iv(cx * (z[CX] - z[X]) + cy * (z[CY] - z[Y]) - K))

    def options(self, dname):
        p = dname.split(":")
        if p[0] == "pk":
            i, side = int(p[1]), p[2]
            E = self.end(i, side)
            assert E is not None
            out = {"np": [dname + ":np"]}
            cov = self.covering(E, side)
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
            return {f"{o}{k}{'+' if g > 0 else '-'}": [f"tt:{i}:{j}:{o}{k}{g:+d}"] for o in (i, j) for k in "uv" for g in (1, -1)}
        if p[0] == "tc":
            i, key = int(p[1]), p[2]
            assert 0 <= i < self.N and key in self.cv
            return {o: [f"{dname}:{o}"] for o in ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")}
        if p[0] == "aa":
            assert "aa" in self.strong and p[1] < p[2] and p[1] in self.cv and p[2] in self.cv
            return {f"{pr}{a}{b}": [f"{dname}:{pr}{a}{b}"] for pr in "xy" for a in "+-" for b in "+-"}
        if p[0] == "ta":
            assert "ta" in self.strong
            i, key = int(p[1]), p[2]
            assert 0 <= i < self.N and key in self.cv
            ops = [f"{k}{g}" for k in "uv" for g in "+-"] + [f"{pr}{a}{b}" for pr in "xy" for a in "+-" for b in "+-"]
            return {o: [f"{dname}:{o}"] for o in ops}
        raise ValueError(dname)

    def farkas_margin(self, pairs):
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


def check_tree(inst, tree, allowed, stats, depth=0):
    if "e" in tree:
        assert inst.empty, "claimed empty box is nonempty"
        stats["leaves"] += 1
        return
    assert not inst.empty, "nonempty-box node expected"
    if "f" in tree:
        pairs = []
        for name, y in tree["f"]:
            assert name in allowed or name.startswith("ch:"), ("row not on path", name)
            pairs.append((name, Q(y)))
        marg = inst.farkas_margin(pairs)
        assert marg > 0, ("Farkas margin not positive", float(marg))
        stats["leaves"] += 1
        stats["minmarg"] = min(stats["minmarg"], marg / sum(y for _, y in pairs))
        return
    if "z" in tree:
        j, c = int(tree["z"][0]), Q(tree["z"][1])
        assert 0 <= j < len(inst.lo)
        for side in ("lo", "hi"):
            child = Inst(inst.st, inst.cells, inst.box, inst.signs, inst.strong, inst.zs + [(j, c, side)])
            check_tree(child, tree[side], allowed, stats, depth + 1)
        stats["z"] += 1
        return
    dname = tree["b"]
    opts = inst.options(dname)
    assert set(tree["c"].keys()) == set(opts.keys()), ("options incomplete", dname)
    stats["b"] += 1
    for on, sub in tree["c"].items():
        check_tree(inst, sub, allowed | set(opts[on]), stats, depth + 1)


_ST = {}


def structure_for(holes, wl):
    key = (tuple(tuple(h) for h in holes), wl)
    if key not in _ST:
        _ST[key] = build_structure(holes, wl)
    return _ST[key]


def verify_record(holes, cells, signs, box, strong, tree):
    st = structure_for(holes, "wl" in strong)
    inst = Inst(st, cells, [(Q(a), Q(b)) for a, b in box], signs, strong)
    stats = {"leaves": 0, "minmarg": Q(10 ** 9), "z": 0, "b": 0}
    check_tree(inst, tree, set(), stats)
    return stats


def covered(leaves, N, sym):
    """exact coverage test of [MMIN,MMAX]^N by the dyadic leaf boxes (and, if sym, their images under
    swapping the two coordinates): recursive bisection of the widest side; a box is covered if one leaf
    contains it.  Returns True/False."""
    Ls = [tuple((Q(a), Q(b)) for a, b in lf) for lf in leaves]
    if sym:
        Ls += [(lf[1], lf[0]) for lf in Ls]
    minw = min(min(b - a for a, b in lf) for lf in Ls) if Ls else Q(1)

    def rec(box):
        for lf in Ls:
            if all(lf[i][0] <= box[i][0] and box[i][1] <= lf[i][1] for i in range(N)):
                return True
        wi = max(range(N), key=lambda i: box[i][1] - box[i][0])
        a, b = box[wi]
        if b - a <= minw:
            return False
        m = (a + b) / 2
        return all(rec(box[:wi] + [p] + box[wi + 1:]) for p in ((a, m), (m, b)))
    return rec([(MMIN, MMAX)] * N)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "tile":
    HOLES20 = [(1, 1), (2, 2)]
    for base in sys.argv[2:]:
        hdr = json.load(open(base + ".header.json"))
        leaves = []
        tot = {"leaves": 0, "z": 0, "b": 0, "minmarg": Q(10 ** 9)}
        with gzip.open(base + ".jsonl.gz", "rt") as fh:
            for line in fh:
                r = json.loads(line)
                stt = verify_record(hdr["holes"], hdr["cells"], hdr["signs"], r["box"], hdr["strong"], r["tree"])
                leaves.append(r["box"])
                for k in ("leaves", "z", "b"):
                    tot[k] += stt[k]
                tot["minmarg"] = min(tot["minmarg"], stt["minmarg"])
        if hdr.get("sym01", False):
            # swapping the labels of two T squares with the same cell and the same sign maps a packing to
            # itself with the tilt pair exchanged, so the swapped image of a certified box is excluded too
            assert len(hdr["cells"]) == 2 and hdr["cells"][0] == hdr["cells"][1] and hdr["signs"][0] == hdr["signs"][1]
        cov = covered(leaves, len(hdr["cells"]), hdr.get("sym01", False))
        print(base.split("/")[-1], "cells", hdr["cells"], "signs", hdr["signs"], "strong", hdr["strong"],
              "boxes", len(leaves), "exact leaves", tot["leaves"], "min normalised margin %.3e" % float(tot["minmarg"]),
              "ALL BOXES CERT OK", "COMPLETE (domain covered)" if cov else "INCOMPLETE (domain not covered)")
    print("O20 VERIFY PASS (tile mode: certificates valid; completeness as printed)")
    sys.exit(0)

if __name__ == "__main__":
    HOLES20 = [(1, 1), (2, 2)]
    for path in sys.argv[1:]:
        if path.endswith(".json"):
            c = json.load(open(path))
            holes = c.get("holes", HOLES20)
            assert c.get("si", 20) == 20 or "holes" in c
            stt = verify_record(holes, c["cells"], c["signs"], c["box"], c.get("strong", []), c["tree"])
            print(path.split("/")[-1], "cells", c["cells"], "signs", c["signs"], "strong", c.get("strong"),
                  "leaves", stt["leaves"], "z-splits", stt["z"], "branches", stt["b"],
                  "min normalised margin %.3e" % float(stt["minmarg"]), "CERT OK")
        else:
            raise SystemExit("unsupported file " + path)
    print("O20 VERIFY PASS")
