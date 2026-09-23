"""xv_verify.py -- auditor's OWN exact verifier of the c14-orbit20 certificate trees (audit
xaudit-c14-orbit20).  Imports only xv_geom.py (own) and the standard library.

Certificate semantics (C14X.md section 3 'Certificates', re-derived in the audit report):
  node 'z': [j, c]      spatial split z_j <= c ('lo' child) | z_j >= c ('hi' child);
  node 'b': name, 'c'   branch on a disjunction; the children keys must be EXACTLY the option
                        set enumerated HERE from the definitions;
  node 'f': [[row, y]]  Farkas leaf: rows must belong to options chosen on the path, or be an
                        unconditional W2 row 'ch:*'; multipliers y > 0; margin > 0 required;
  node 'e'              leaf claiming the variable box is empty (checked).
Row names (the producer's naming, re-implemented from the geometry):
  pk:i:S:np | pk:i:S:mK:{p,lo,hi,lc,hc}   poke windows at the end S in {L,R,B,T}
  tt:i:j:<o><u|v><+1|-1>                   T-T separating axis
  tc:i:<key>:{xr,xl,yu,yd,u+,u-,v+,v-}      T vs core (coupled)
  ch:{x|y}:<a>:<b>                         W2 between cores (unconditional)
  aa:<a>:<b>:{x,y}{+,-}{+,-}               Lemma S1 between A squares
Usage:
  python3 xv_verify.py point CERT.json ...
  python3 xv_verify.py tile JOBBASE ...        (JOBBASE.header.json + JOBBASE.jsonl.gz)
  python3 xv_verify.py struct                  (prints the orbit-20 structure data)"""
import gzip
import json
import sys
from fractions import Fraction as F

import xv_geom as G

HOLES20 = [(1, 1), (2, 2)]


class Node:
    """variable box and centred data at one node of a certificate tree."""

    def __init__(self, prob, lo, hi):
        self.p = prob
        self.lo, self.hi = lo, hi
        self.empty = any(a > b for a, b in zip(lo, hi))
        if not self.empty:
            self.zeta = [(a + b) / 2 for a, b in zip(lo, hi)]
            self.hw = [(b - a) / 2 for a, b in zip(lo, hi)]
        self.cache = {}

    def split(self, j, c, side):
        lo, hi = list(self.lo), list(self.hi)
        if side == "lo":
            hi[j] = min(hi[j], c)
        else:
            lo[j] = max(lo[j], c)
        return Node(self.p, lo, hi)

    # -- centred form of an absolute row  sum C_j z_j <= b :  sum C_j delta_j <= b - sum C_j zeta_j
    def centred(self, name):
        if name not in self.cache:
            C, _b, cr = self.p.row(name, self)
            self.cache[name] = (C, cr)
        return self.cache[name]

    def margin(self, pairs):
        Slo, Shi, rhs = {}, {}, F(0)
        for name, y in pairs:
            assert y > 0
            C, r = self.centred(name)
            rhs += y * r[1]
            for j, cj in C.items():
                Slo[j] = Slo.get(j, F(0)) + y * cj[0]
                Shi[j] = Shi.get(j, F(0)) + y * cj[1]
        worst = sum(max(abs(Slo[j]), abs(Shi[j])) * self.hw[j] for j in Slo)
        return -(rhs + worst)


class Problem:
    def __init__(self, holes, cells, signs, box, strong):
        self.strong = set(strong)
        for x in self.strong:
            assert x in ("aa", "wl"), ("unsupported strengthening", x)
        self.st = G.build(holes, "wl" in self.strong)
        self.cells, self.signs = cells, signs
        self.N = len(cells)
        self.T = [G.tilt_box(b[0], b[1], sg) for b, sg in zip(box, signs)]
        self.keys = self.st["keys"]
        self.cvar = {k: 2 * self.N + 2 * q for q, k in enumerate(self.keys)}
        self.nvar = 2 * self.N + 2 * len(self.keys)
        lo, hi = [None] * self.nvar, [None] * self.nvar
        self.comp = []
        for i, code in enumerate(cells):
            assert len(code) == 4
            T = self.T[i]
            pair = []
            for axis, (ci, lab) in enumerate(((int(code[0]), code[1]), (int(code[2]), code[3]))):
                eL, eR, bands = self.st["live%d" % axis][ci]
                pair.append((eL, eR))
                L = T["w"][0] / 2                       # (B1) w/2 <= z, weakest over the box
                H = G.V - T["w"][0] / 2
                if eL > 0:                              # (B2) z - f/2 >= eL
                    L = max(L, eL + T["f"][0] / 2)
                if eR < G.V:                            # (B2) z + f/2 <= eR
                    H = min(H, eR - T["f"][0] / 2)
                if lab == "*":
                    assert len(bands) == 1, "label required for a two-band component"
                else:                                   # (B3), bands k, k+1, g = (k+1)s
                    assert len(bands) == 2 and bands[1] == bands[0] + 1
                    g = (bands[0] + 1) * G.S
                    if lab == str(bands[0]):            # misses C_{k+1}: z + f/2 <= g + d
                        H = min(H, g + G.D - T["f"][0] / 2)
                    elif lab == str(bands[1]):          # misses C_k: z - f/2 >= g
                        L = max(L, g + T["f"][0] / 2)
                    else:                               # meets both: z - f/2 <= g, z + f/2 >= g + d
                        assert lab == "B"
                        H = min(H, g + T["f"][1] / 2)
                        L = max(L, g + G.D - T["f"][1] / 2)
                lo[2 * i + axis], hi[2 * i + axis] = L, H
            self.comp.append(pair)
        for k in self.keys:
            (xl, xh), (yl, yh) = self.st["cbox"][k]
            j = self.cvar[k]
            lo[j], hi[j], lo[j + 1], hi[j + 1] = xl, xh, yl, yh
        self.lo0, self.hi0 = lo, hi

    def root(self):
        return Node(self, list(self.lo0), list(self.hi0))

    # ---------------------------------------------------------------- ends and covering cores
    def end(self, i, side):
        (xL, xR), (yL, yR) = self.comp[i]
        E = {"L": xL, "R": xR, "B": yL, "T": yR}[side]
        assert 0 < E < G.V, ("poke disjunction at a wall end", i, side)
        return E

    def covering(self, E, side):
        """cores guaranteed (by the variable boxes of the structure) to cover every line just
        outside the end E; returns them sorted along the other axis if exactly four with ordered
        centre boxes, else None."""
        ax = 0 if side in "LR" else 1
        out = []
        for k in self.keys:
            (clo, chi) = self.st["cbox"][k][ax]
            Pp, Pm_s = chi - G.S / 2, clo + G.S / 2      # corner upper bound, corner lower bound + s
            if side in "LB":
                ok = Pp < E <= Pm_s                       # lines (E - eta, E)
            else:
                ok = Pp <= E < Pm_s                       # lines (E, E + eta)
            if ok:
                out.append(k)
        if len(out) != 4:
            return None
        o = 1 - ax
        out.sort(key=lambda k: self.st["cbox"][k][o][0])
        for a, b in zip(out, out[1:]):
            if not self.st["cbox"][a][o][1] <= self.st["cbox"][b][o][0]:
                return None
        return out

    # ---------------------------------------------------------------- options
    def options(self, dname):
        p = dname.split(":")
        if p[0] == "pk":
            i, side = int(p[1]), p[2]
            assert len(p) == 3 and 0 <= i < self.N and side in "LRBT"
            E = self.end(i, side)
            cov = self.covering(E, side)
            opts = {"np": [dname + ":np"]}
            for m in range(5):
                rows = [dname + ":m%d:p" % m, dname + ":m%d:lo" % m, dname + ":m%d:hi" % m]
                if cov is not None and m >= 1:
                    rows.append(dname + ":m%d:lc" % m)
                if cov is not None and m <= 3:
                    rows.append(dname + ":m%d:hc" % m)
                opts["m%d" % m] = rows
            return opts
        if p[0] == "tt":
            i, j = int(p[1]), int(p[2])
            assert len(p) == 3 and 0 <= i < j < self.N
            opts = {}
            for o in (i, j):
                for k in "uv":
                    for g in (1, -1):
                        opts["%d%s%s" % (o, k, "+" if g > 0 else "-")] = ["tt:%d:%d:%d%s%+d" % (i, j, o, k, g)]
            return opts
        if p[0] == "tc":
            i, key = int(p[1]), p[2]
            assert len(p) == 3 and 0 <= i < self.N and key in self.cvar
            return {o: [dname + ":" + o] for o in ("xr", "xl", "yu", "yd", "u+", "u-", "v+", "v-")}
        if p[0] == "aa":
            assert "aa" in self.strong and len(p) == 3
            a, b = p[1], p[2]
            assert a in self.cvar and b in self.cvar and a < b
            return {pr + s1 + s2: [dname + ":" + pr + s1 + s2] for pr in "xy" for s1 in "+-" for s2 in "+-"}
        raise ValueError("unknown disjunction " + dname)

    # ---------------------------------------------------------------- rows
    def row(self, name, nd):
        """returns (C, b, centred_rhs): C {var: interval}; the row is sum C_j z_j <= b.
        centred_rhs is an interval enclosing b - sum C_j zeta_j (computed row by row so that
        the dependency between the coefficient and the centre is kept where the geometry allows)."""
        z = nd.zeta
        p = name.split(":")
        kind = p[0]
        if kind == "pk":
            return self._pk(int(p[1]), p[2], p[3], p[4] if len(p) > 4 else None, z)
        if kind == "tt":
            return self._tt(int(p[1]), int(p[2]), p[3], z)
        if kind == "tc":
            return self._tc(int(p[1]), p[2], p[3], z)
        if kind == "ch":
            return self._ch(p[1], p[2], p[3], z)
        if kind == "aa":
            assert "aa" in self.strong
            return self._aa(p[1], p[2], p[3], z)
        raise ValueError(name)

    def _pk(self, i, side, opt, part, z):
        T = self.T[i]
        E = self.end(i, side)
        X, Y = 2 * i, 2 * i + 1
        var = X if side in "LR" else Y
        wh = (T["w"][0] / 2, T["w"][1] / 2)
        if opt == "np":
            assert part is None
            if side in "LB":                     # z - w/2 >= E  <=>  -z <= -E - w/2
                C, b = {var: G.I(-1)}, G.sub(G.I(-E), wh)
            else:                                # z + w/2 <= E  <=>   z <= E - w/2
                C, b = {var: G.I(1)}, G.sub(G.I(E), wh)
            return C, b, G.sub(b, G.sc(z[var], C[var]))
        assert opt[0] == "m" and len(opt) == 2
        m = int(opt[1])
        assert 0 <= m <= 4
        if part == "p":
            if side in "LB":                     # z - w/2 <= E  <=>  z <= E + w/2
                C, b = {var: G.I(1)}, G.add(G.I(E), wh)
            else:                                # z + w/2 >= E  <=>  -z <= -E + w/2
                C, b = {var: G.I(-1)}, G.add(G.I(-E), wh)
            return C, b, G.sub(b, G.sc(z[var], C[var]))
        n1, n2 = G.side_normals(T, side)
        if part in ("lo", "hi"):
            n = n1 if part == "lo" else n2
            t = F(m) if part == "lo" else F(m) + G.GAM
            P = (E, t) if side in "LR" else (t, E)
            # n.(P - z) >= 1/2  <=>  n.z <= n.P - 1/2 ;  centred: n.delta <= n.(P - zeta) - 1/2
            C = {X: n[0], Y: n[1]}
            b = G.add(G.add(G.sc(P[0], n[0]), G.sc(P[1], n[1])), G.I(-G.HALF))
            cr = G.add(G.add(G.sc(P[0] - z[X], n[0]), G.sc(P[1] - z[Y], n[1])), G.I(-G.HALF))
            return C, b, cr
        assert part in ("lc", "hc")
        cov = self.covering(E, side)
        assert cov is not None, "linked row without four ordered covering cores"
        if part == "lc":
            assert m >= 1
            key, n, off = cov[m - 1], n1, G.S / 2        # point on the far side of core m-1
        else:
            assert m <= 3
            key, n, off = cov[m], n2, -G.S / 2           # point on the near side of core m
        if side in "LR":
            vc = self.cvar[key] + 1                      # Y of the core
            # n.((E, Yc + off) - z) >= 1/2 <=> n_x x + n_y y - n_y Yc <= n_x E + n_y off - 1/2
            C = {X: n[0], Y: n[1], vc: G.neg(n[1])}
            b = G.add(G.add(G.sc(E, n[0]), G.sc(off, n[1])), G.I(-G.HALF))
            cr = G.add(G.add(G.sc(E - z[X], n[0]), G.sc(z[vc] + off - z[Y], n[1])), G.I(-G.HALF))
        else:
            vc = self.cvar[key]                          # X of the core
            C = {X: n[0], Y: n[1], vc: G.neg(n[0])}
            b = G.add(G.add(G.sc(off, n[0]), G.sc(E, n[1])), G.I(-G.HALF))
            cr = G.add(G.add(G.sc(z[vc] + off - z[X], n[0]), G.sc(E - z[Y], n[1])), G.I(-G.HALF))
        return C, b, cr

    def _tt(self, i, j, code, z):
        o, k, g = int(code[0]), code[1], int(code[2:])
        assert o in (i, j) and k in "uv" and g in (1, -1) and code[2] in "+-"
        own = self.T[o]
        oth = self.T[j if o == i else i]
        n = own[k]
        # support half-width of the other square along n: (|n.u'| + |n.v'|)/2
        hw = G.sc(G.HALF, G.add(G.absv(G.add(G.mul(n[0], oth["u"][0]), G.mul(n[1], oth["u"][1]))),
                               G.absv(G.add(G.mul(n[0], oth["v"][0]), G.mul(n[1], oth["v"][1])))))
        K = G.add(G.I(G.HALF), hw)
        Xi, Yi, Xj, Yj = 2 * i, 2 * i + 1, 2 * j, 2 * j + 1
        # g n.(z_j - z_i) >= K  <=>  -g n.z_j + g n.z_i <= -K
        C = {Xj: G.sc(-g, n[0]), Yj: G.sc(-g, n[1]), Xi: G.sc(g, n[0]), Yi: G.sc(g, n[1])}
        b = G.neg(K)
        cr = G.sub(G.sc(g, G.add(G.sc(z[Xj] - z[Xi], n[0]), G.sc(z[Yj] - z[Yi], n[1]))), K)
        return C, b, cr

    def _tc(self, i, key, opt, z):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        CX, CY = self.cvar[key], self.cvar[key] + 1
        Kax = ((T["w"][0] + G.S) / 2, (T["w"][1] + G.S) / 2)   # T half-width w/2 + core s/2
        ax = {"xr": ({X: G.I(-1), CX: G.I(1)}, X, CX),          # x - Xc >= Kax
              "xl": ({X: G.I(1), CX: G.I(-1)}, CX, X),          # Xc - x >= Kax
              "yu": ({Y: G.I(-1), CY: G.I(1)}, Y, CY),          # y - Yc >= Kax
              "yd": ({Y: G.I(1), CY: G.I(-1)}, CY, Y)}          # Yc - y >= Kax
        if opt in ax:
            C, pos, negv = ax[opt]
            b = G.neg(Kax)
            cr = G.sub(G.I(z[pos] - z[negv]), Kax)
            return C, b, cr
        assert opt in ("u+", "u-", "v+", "v-")
        n = T[opt[0]]
        g = 1 if opt[1] == "+" else -1
        # g n.(C - z) >= 1/2 + s w/2   (core half-width along n is s(|n_x|+|n_y|)/2 = s w/2)
        K = G.add(G.I(G.HALF), G.sc(G.S / 2, T["w"]))
        C = {X: G.sc(g, n[0]), Y: G.sc(g, n[1]), CX: G.sc(-g, n[0]), CY: G.sc(-g, n[1])}
        b = G.neg(K)
        cr = G.sub(G.sc(g, G.add(G.sc(z[CX] - z[X], n[0]), G.sc(z[CY] - z[Y], n[1]))), K)
        return C, b, cr

    def _ch(self, ax, a, b_, z):
        """W2 between two A squares: if the centre boxes force |other-axis difference| <= d and
        order the ax-boxes (a before b), then Z_b - Z_a >= sig0.  Unconditional."""
        i = 0 if ax == "x" else 1
        o = 1 - i
        A, B = self.st["cbox"][a], self.st["cbox"][b_]
        assert max(A[o][1], B[o][1]) - min(A[o][0], B[o][0]) <= G.D, ("ch: other axis not within d", a, b_)
        assert A[i][1] <= B[i][0], ("ch: not ordered", a, b_)
        va, vb = self.cvar[a] + i, self.cvar[b_] + i
        C = {va: G.I(1), vb: G.I(-1)}                     # Z_a - Z_b <= -sig0
        b = G.I(-G.SIG0)
        return C, b, G.I(-G.SIG0 - z[va] + z[vb])

    def _aa(self, a, b_, opt, z):
        assert len(opt) == 3 and opt[0] in "xy" and opt[1] in "+-" and opt[2] in "+-"
        s1 = 1 if opt[1] == "+" else -1
        s2 = 1 if opt[2] == "+" else -1
        if opt[0] == "x":             # s1 dX + s2 dY/64 >= 1
            kx, ky = F(s1), s2 * G.EPSA
        else:                         # s1 dY + s2 dX/64 >= 1
            kx, ky = s2 * G.EPSA, F(s1)
        Xa, Ya, Xb, Yb = self.cvar[a], self.cvar[a] + 1, self.cvar[b_], self.cvar[b_] + 1
        C = {Xb: G.I(-kx), Xa: G.I(kx), Yb: G.I(-ky), Ya: G.I(ky)}
        b = G.I(-1)
        return C, b, G.I(-1 + kx * (z[Xb] - z[Xa]) + ky * (z[Yb] - z[Ya]))


def check(nd, tree, allowed, st):
    if "e" in tree:
        assert nd.empty, "claimed-empty box is not empty"
        st["leaves"] += 1
        st["empty"] += 1
        return
    assert not nd.empty, "tree continues below an empty box"
    if "f" in tree:
        pairs = []
        for name, y in tree["f"]:
            if name.startswith("ch:"):
                st["ch"] += 1
            else:
                assert name in allowed, ("row not on the path", name)
            y = F(y)
            assert y > 0
            pairs.append((name, y))
        mg = nd.margin(pairs)
        assert mg > 0, ("Farkas margin not positive", float(mg))
        st["leaves"] += 1
        tot = sum(y for _, y in pairs)
        st["minmarg"] = min(st["minmarg"], mg / tot)
        for name, _ in pairs:
            st["kinds"].add(name.split(":")[0])
        return
    if "z" in tree:
        j, c = int(tree["z"][0]), F(tree["z"][1])
        assert 0 <= j < nd.p.nvar
        check(nd.split(j, c, "lo"), tree["lo"], allowed, st)
        check(nd.split(j, c, "hi"), tree["hi"], allowed, st)
        st["splits"] += 1
        return
    dn = tree["b"]
    opts = nd.p.options(dn)
    assert set(tree["c"]) == set(opts), ("option set differs", dn, sorted(tree["c"]), sorted(opts))
    st["branches"] += 1
    st["disj"].add(dn)
    for on, sub_ in tree["c"].items():
        check(nd, sub_, allowed | set(opts[on]), st)


def verify(holes, cells, signs, box, strong, tree):
    pr = Problem(holes, cells, signs, [(F(a), F(b)) for a, b in box], strong)
    st = {"leaves": 0, "empty": 0, "splits": 0, "branches": 0, "ch": 0, "minmarg": F(10 ** 9),
          "kinds": set(), "disj": set()}
    check(pr.root(), tree, frozenset(), st)
    return st


def print_struct(wplus):
    st = G.build(HOLES20, wplus)
    print("holes", st["holes"], "W+" if wplus else "W14")
    for ax in (0, 1):
        print(" axis", ax, "X4 intervals", [(float(a), float(b)) for a, b in st["opens%d" % ax]])
        print(" axis", ax, "live components", [(str(a), str(b), bands) for a, b, bands in st["live%d" % ax]])
    for k in st["keys"]:
        (xl, xh), (yl, yh) = st["cbox"][k]
        print("  core", k, "X [%.6f, %.6f]  Y [%.6f, %.6f]" % (xl, xh, yl, yh))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "struct":
        print_struct(False)
        print_struct(True)
        sys.exit(0)
    if mode == "point":
        for path in sys.argv[2:]:
            c = json.load(open(path))
            holes = c.get("holes", HOLES20)
            assert c.get("si", 20) == 20
            st = verify(holes, c["cells"], c["signs"], c["box"], c.get("strong", []), c["tree"])
            aad = sorted(x for x in st["disj"] if x.startswith("aa"))
            print("%s cells %s signs %s strong %s leaves %d (empty %d) splits %d branches %d ch-rows %d "
                  "aa-disjunctions %s row kinds %s min normalised margin %.3e  XV CERT OK" % (
                      path.split("/")[-1], c["cells"], c["signs"], c.get("strong"), st["leaves"], st["empty"],
                      st["splits"], st["branches"], st["ch"], aad, sorted(st["kinds"]), float(st["minmarg"])))
        print("XV POINT PASS")
        sys.exit(0)
    if mode == "tile":
        for base in sys.argv[2:]:
            hdr = json.load(open(base + ".header.json"))
            tot = {"leaves": 0, "boxes": 0, "minmarg": F(10 ** 9), "aa": set(), "kinds": set()}
            boxes = []
            with gzip.open(base + ".jsonl.gz", "rt") as fh:
                for line in fh:
                    r = json.loads(line)
                    st = verify(hdr["holes"], hdr["cells"], hdr["signs"], r["box"], hdr["strong"], r["tree"])
                    tot["leaves"] += st["leaves"]
                    tot["boxes"] += 1
                    tot["minmarg"] = min(tot["minmarg"], st["minmarg"])
                    tot["aa"] |= set(x for x in st["disj"] if x.startswith("aa"))
                    tot["kinds"] |= st["kinds"]
                    boxes.append(r["box"])
            json.dump(boxes, open(base.split("/")[-1] + ".boxes.json", "w"))
            print("%s cells %s signs %s strong %s boxes %d leaves %d min normalised margin %.3e aa-disjunctions %d "
                  "row kinds %s  XV TILE BOXES OK" % (base.split("/")[-1], hdr["cells"], hdr["signs"], hdr["strong"],
                                                       tot["boxes"], tot["leaves"], float(tot["minmarg"]),
                                                       len(tot["aa"]), sorted(tot["kinds"])))
        print("XV TILE PASS (box certificates only; coverage in xv_cover.py)")
        sys.exit(0)
    raise SystemExit("usage: xv_verify.py point|tile|struct ...")
