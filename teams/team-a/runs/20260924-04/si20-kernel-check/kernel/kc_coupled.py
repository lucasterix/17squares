"""kc_coupled.py -- non-author COUPLED-mode extension of kernel A (c14r2-kernelA-coupled).

Kernel A = xa_lib.py, a BYTE-IDENTICAL copy of
teams/team-a/runs/20260923-01/xaudit-c14-struct-decide/xa_lib.py
(sha256 310460499e07bb528a489c9d316baf0ed386f41ee768a04204149e64f8e57f9b, committed at 08b11ad).
xa_lib.py is imported unchanged; everything coupled is in THIS file and is built from
DERIVATION.md (my own derivation), not from the producer's row code.

Coupled instance: variables = T centres (2N, as in kernel A) + (X_c, Y_c) of EVERY core,
keys sorted as strings (format convention).  Rows:
  ch:ax:a:b           DERIVATION s2  (W2 between cores; hypotheses on the W14 boxes)
  tc:i:key:opt        DERIVATION s3  (separating axis T vs closed core, core centre variable)
  pk:i:S:mK:lc / hc   DERIVATION s4  (Lemma LW, linked windows; covering cores from W14 boxes)
  pk (np/p/lo/hi), tt  unchanged, delegated to kernel A.
Exact Fractions only.
"""
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X   # noqa: E402

V, S, D, GAM, SIG0 = X.V, X.S, X.D, X.GAM, X.SIG0
HALF = Fr(1, 2)
ia, ineg, iscal, pt = X.ia, X.ineg, X.iscal, X.pt


class Unsupported(Exception):
    """a row / disjunction / job feature outside my derivation."""


def _rng(n, q):
    """interval n (tuple) times exact q -> interval."""
    return iscal(n, q)


class CInst(X.Inst):
    """coupled relaxation instance.  splits may refer to ANY variable (T or core)."""

    def __init__(self, st, regions, boxes, signs, splits=()):
        X.Inst.__init__(self, st, regions, boxes, signs, splits=())
        self.cbase = (st, regions, boxes, signs)
        self.csplits = tuple(splits)
        self.keys = sorted(st.cores)
        self.cv = {k: 2 * self.N + 2 * q for q, k in enumerate(self.keys)}
        lo, hi = list(self.lo), list(self.hi)
        for k in self.keys:
            cxl, cxh, cyl, cyh = st.cores[k]
            lo += [cxl, cyl]
            hi += [cxh, cyh]
        nv = len(lo)
        for (j, c, side) in splits:
            if not (0 <= j < nv):
                raise AssertionError("split variable out of range")
            if side == "lo":
                hi[j] = min(hi[j], c)
            elif side == "hi":
                lo[j] = max(lo[j], c)
            else:
                raise AssertionError("bad split side")
        self.lo, self.hi = lo, hi
        self.nvar = nv
        self.empty = any(a > b for a, b in zip(lo, hi))
        if not self.empty:
            self.zeta = [(a + b) / 2 for a, b in zip(lo, hi)]
            self.hw = [(b - a) / 2 for a, b in zip(lo, hi)]
        else:
            self.zeta, self.hw = None, None
        self.cache = {}
        self._cov = {}

    def child(self, j, c, side):
        return CInst(*self.cbase, splits=self.csplits + ((j, c, side),))

    # ------------------------------------------------------------ covering cores (s4)
    def covering(self, i, side):
        """ordered list of the 4 covering cores at the end of T_i on `side`, or None."""
        key = (i, side)
        if key in self._cov:
            return self._cov[key]
        E = self.end(i, side)
        out = None
        if E is not None:
            ax = 0 if side in "LR" else 1          # axis of the end line's normal
            cov = []
            for k in self.keys:
                box = self.st.cores[k]
                clo, chi = box[2 * ax], box[2 * ax + 1]
                Pm, Pp = clo - S / 2, chi - S / 2    # P^- , P^+  (core corner range)
                if side in "LB":
                    ok = Pp < E <= Pm + S
                else:
                    ok = Pp <= E < Pm + S
                if ok:
                    cov.append(k)
            if len(cov) == 4:
                o = 1 - ax
                cov.sort(key=lambda k: (self.st.cores[k][2 * o], self.st.cores[k][2 * o + 1]))
                if all(self.st.cores[a][2 * o + 1] <= self.st.cores[b][2 * o] for a, b in zip(cov, cov[1:])):
                    out = cov
        self._cov[key] = out
        return out

    # ------------------------------------------------------------ rows
    def _row(self, name):
        p = name.split(":")
        if p[0] == "ch":
            return self._chain_row(p)
        if p[0] == "tc":
            return self._tc_coupled(p)
        if p[0] == "pk" and len(p) > 4 and p[4] in ("lc", "hc"):
            return self._linked_row(p)
        if p[0] in ("pk", "tt"):
            return X.Inst._row(self, name)
        raise Unsupported("unknown row kind " + name)

    def _chain_row(self, p):
        if len(p) != 4 or p[1] not in ("x", "y"):
            raise AssertionError("bad chain row name")
        ax, a, b = p[1], p[2], p[3]
        if a == b or a not in self.st.cores or b not in self.st.cores:
            raise AssertionError("chain row: bad cores")
        i = 0 if ax == "x" else 1
        o = 1 - i
        A, B = self.st.cores[a], self.st.cores[b]
        # (H1) other axis: union of the two W14 centre intervals has length <= d
        if not (max(A[2 * o + 1], B[2 * o + 1]) - min(A[2 * o], B[2 * o]) <= D):
            raise AssertionError("chain row: other-axis spread exceeds d")
        # (H2) ordered on axis ax: hi_a <= lo_b
        if not (A[2 * i + 1] <= B[2 * i]):
            raise AssertionError("chain row: boxes not ordered")
        va, vb = self.cv[a] + i, self.cv[b] + i
        # v_b - v_a >= sigma0   <=>  delta_a - delta_b <= zeta_b - zeta_a - sigma0
        return ({va: pt(Fr(1)), vb: pt(Fr(-1))}, self.zeta[vb] - self.zeta[va] - SIG0)

    def _tc_coupled(self, p):
        if len(p) != 4:
            raise AssertionError("bad tc row name")
        i, key, opt = int(p[1]), p[2], p[3]
        if not (0 <= i < self.N) or key not in self.st.cores:
            raise AssertionError("tc row: bad index/core")
        T = self.T[i]
        x, y = 2 * i, 2 * i + 1
        cx, cy = self.cv[key], self.cv[key] + 1
        z = self.zeta
        Kax = (T.w[0] + S) / 2                   # (w + s)/2 at its lower end
        one, mone = pt(Fr(1)), pt(Fr(-1))
        if opt == "xr":      # x_i - X_c >= K  ->  -dx + dX <= zx - zX - K
            return ({x: mone, cx: one}, z[x] - z[cx] - Kax)
        if opt == "xl":      # X_c - x_i >= K  ->  dx - dX <= zX - zx - K
            return ({x: one, cx: mone}, z[cx] - z[x] - Kax)
        if opt == "yu":
            return ({y: mone, cy: one}, z[y] - z[cy] - Kax)
        if opt == "yd":
            return ({y: one, cy: mone}, z[cy] - z[y] - Kax)
        if opt not in ("u+", "u-", "v+", "v-"):
            raise AssertionError("tc row: bad option")
        n = T.u if opt[0] == "u" else T.v
        Kn = HALF + S * T.w[0] / 2               # 1/2 + s w/2 at its lower end
        # r = n.(zeta_C - zeta_z) as an interval over the enclosure of n
        r = ia(_rng(n[0], z[cx] - z[x]), _rng(n[1], z[cy] - z[y]))
        if opt[1] == "+":    # n.(C - z) >= K  ->  n.dz - n.dC <= n.(zC - zz) - K
            return ({x: n[0], y: n[1], cx: ineg(n[0]), cy: ineg(n[1])}, r[1] - Kn)
        # n.(z - C) >= K  ->  -n.dz + n.dC <= -n.(zC - zz) - K
        return ({x: ineg(n[0]), y: ineg(n[1]), cx: n[0], cy: n[1]}, -r[0] - Kn)

    def _linked_row(self, p):
        if len(p) != 5 or p[3][0] != "m":
            raise AssertionError("bad linked row name")
        i, side, m, part = int(p[1]), p[2], int(p[3][1:]), p[4]
        if not (0 <= i < self.N) or side not in ("L", "R", "B", "T") or not (0 <= m <= 4):
            raise AssertionError("linked row: bad fields")
        E = self.end(i, side)
        if E is None:
            raise AssertionError("linked row at an invalid end")
        cov = self.covering(i, side)
        if cov is None:
            raise AssertionError("linked row without 4 ordered covering cores")
        T = self.T[i]
        nlo, nhi = T.sides[side]
        if part == "lc":
            if m < 1:
                raise AssertionError("lc needs m >= 1")
            key, n, sg = cov[m - 1], nlo, 1
        else:
            if m > 3:
                raise AssertionError("hc needs m <= 3")
            key, n, sg = cov[m], nhi, -1
        x, y = 2 * i, 2 * i + 1
        z = self.zeta
        if side in "LR":
            vc = self.cv[key] + 1                # Y_c
            # n.((E, Y_c + sg s/2) - z) >= 1/2
            # -> n_x dx + n_y dy - n_y dY <= n_x (E - zx) + n_y (zY + sg s/2 - zy) - 1/2
            r = ia(_rng(n[0], E - z[x]), _rng(n[1], z[vc] + sg * S / 2 - z[y]))
            coef = {x: n[0], y: n[1], vc: ineg(n[1])}
        else:
            vc = self.cv[key]                    # X_c
            r = ia(_rng(n[0], z[vc] + sg * S / 2 - z[x]), _rng(n[1], E - z[y]))
            coef = {x: n[0], y: n[1], vc: ineg(n[0])}
        return (coef, r[1] - HALF)

    def options(self, dname):
        out = X.Inst.options(self, dname)
        p = dname.split(":")
        if p[0] == "pk":
            i, side = int(p[1]), p[2]
            if self.covering(i, side) is not None:
                out = {k: list(v) for k, v in out.items()}
                for m in range(5):
                    if m >= 1:
                        out[f"m{m}"].append(f"{dname}:m{m}:lc")
                    if m <= 3:
                        out[f"m{m}"].append(f"{dname}:m{m}:hc")
        return out


class LeafFail(AssertionError):
    pass


def check_tree_c(inst, tree, allowed, st, path=()):
    """exact recursive check of one COUPLED certificate tree.  On failure raises
    LeafFail(msg, path) where path lists the branch choices down to the failing node."""
    try:
        if "e" in tree:
            if not inst.empty:
                raise AssertionError("empty-leaf claimed on nonempty Z")
            st["leaves"] += 1
            st["empty"] += 1
            return
        if "f" in tree:
            if inst.empty:
                raise AssertionError("Farkas leaf on an empty box (format)")
            pairs = []
            for name, y in tree["f"]:
                if not (name in allowed or name.startswith("ch:")):
                    raise AssertionError(("row not on path", name))
                yy = Fr(y)
                if not yy > 0:
                    raise AssertionError("nonpositive multiplier")
                pairs.append((name, yy))
                k = name.split(":")
                tag = k[0] if k[0] != "pk" else "pk:" + (k[4] if len(k) > 4 else k[3])
                st["rowuse"][tag] = st["rowuse"].get(tag, 0) + 1
            mg = inst.farkas_margin(pairs)
            if not mg > 0:
                raise AssertionError(("Farkas margin not positive", str(mg)))
            st["leaves"] += 1
            r = mg / sum(y for _, y in pairs)
            if st["minmarg"] is None or r < st["minmarg"]:
                st["minmarg"] = r
            if any(n.startswith("ch:") or n.endswith(":lc") or n.endswith(":hc") for n, _ in pairs):
                st["coupled_only_rows_leaves"] += 1
            return
    except LeafFail:
        raise
    except Unsupported:
        raise
    except (AssertionError, KeyError, ValueError, IndexError, ZeroDivisionError) as e:
        raise LeafFail(str(e)[:200], list(path))
    if "z" in tree:
        j, c = int(tree["z"][0]), Fr(tree["z"][1])
        if not (0 <= j < inst.nvar):
            raise LeafFail("split variable out of range", list(path))
        for side in ("lo", "hi"):
            check_tree_c(inst.child(j, c, side), tree[side], allowed, st, path + (f"z{j}{side}{c}",))
        st["splits"] += 1
        if j >= 2 * inst.N:
            st["core_splits"] += 1
        return
    if "b" not in tree:
        raise LeafFail("malformed node", list(path))
    dname = tree["b"]
    try:
        opts = inst.options(dname)
    except Unsupported:
        raise
    except (AssertionError, KeyError, ValueError, IndexError) as e:
        raise LeafFail(("bad disjunction", dname, str(e)[:120]), list(path))
    if set(tree["c"].keys()) != set(opts.keys()):
        raise LeafFail(("options incomplete", dname), list(path))
    for on, sub in tree["c"].items():
        check_tree_c(inst, sub, allowed | frozenset(opts[on]), st, path + (f"{dname}={on}",))


def new_stats():
    return {"leaves": 0, "empty": 0, "splits": 0, "core_splits": 0, "minmarg": None,
            "coupled_only_rows_leaves": 0, "rowuse": {}}
