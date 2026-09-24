"""kc_strong.py -- non-author extension of my coupled kernel (kc_coupled.py on kernel A xa_lib.py) to the
STRENGTHENED coupled relaxation of c14-orbit20: Lemma S1 ('aa'), Lemma W+ ('wl'), Lemma S2 ('ta').
Every row is built from DERIVATION_STRONG.md (my own derivation).  The producer's o20_verify.py was read
for the certificate FORMAT only (file layout, disjunction / option names); none of its code is used.

Usage (from this directory, /opt/homebrew/bin/python3):
  python3 kc_strong.py point CERT.json [...]          one-record point/box certificates
  python3 kc_strong.py tile BASE [...]                BASE.header.json + BASE.jsonl.gz tile files
  python3 kc_strong.py wlboxes HOLES                  print my W+ boxes, e.g. HOLES = 11,22
Prints one line per file and KC_STRONG PASS at the end (all trees valid), or KC_STRONG FAIL.
Coverage is reported separately (exact union area); a tile file is COMPLETE only if it covers the domain.
Exact Fractions only.
"""
import gzip
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402

V, S, D, SIG0, IOTA = X.V, X.S, X.D, X.SIG0, X.IOTA
EPS = Fr(1, 64)
HALF = Fr(1, 2)
ia, ineg, iscal, pt = X.ia, X.ineg, X.iscal, X.pt
WPLUS_MUTANT_SHIFT = Fr(0)   # validation only (kc_strong_tests.py): a deliberately WRONG, too strong W+; 0 in use


# ------------------------------------------------------------------ Lemma W+ boxes (DERIVATION_STRONG s2)
def wplus_struct(holes):
    """kernel A's constant structure for `holes`, with the core boxes tightened by Lemma W+.
    X4/Y4, live components (typing) and everything else stay kernel A's (W14 bounds)."""
    holes = [tuple(h) for h in holes]
    st = X.const_struct(holes)
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in holes]
    keys = [f"{k}{l}" for k, l in occ]
    Plo, Phi, Qlo, Qhi = [list(b) for b in st.bounds]
    idx = {c: q for q, c in enumerate(occ)}
    for axis in (0, 1):
        lo, hi = (Plo, Phi) if axis == 0 else (Qlo, Qhi)
        cons = []          # (u, v, c): x_v - x_u >= c
        walls = []         # (v, below, above)
        for line in range(4):
            cells = sorted([c for c in occ if c[1 - axis] == line], key=lambda c: c[axis])
            ids = [idx[c] for c in cells]
            for a_, b_ in zip(ids, ids[1:]):
                cons.append((a_, b_, SIG0))                      # W2 chain (kernel A's constraint)
            for i1 in range(len(ids)):
                for i2 in range(i1 + 1, len(ids)):
                    cons.append((ids[i1], ids[i2], S + (i2 - i1 - 1) + WPLUS_MUTANT_SHIFT))   # W+ pairwise
                walls.append((ids[i1], i1, len(ids) - 1 - i1))
        for v, below, above in walls:                            # W+ walls
            lo[v] = max(lo[v], Fr(below) + WPLUS_MUTANT_SHIFT)
            hi[v] = min(hi[v], V - S - above - WPLUS_MUTANT_SHIFT)
        changed = True
        it = 0
        while changed:
            changed = False
            it += 1
            assert it < 100
            for u, v, c in cons:
                if lo[u] + c > lo[v]:
                    lo[v] = lo[u] + c
                    changed = True
                if hi[v] - c < hi[u]:
                    hi[u] = hi[v] - c
                    changed = True
    for q in range(len(occ)):
        assert Plo[q] <= Phi[q] and Qlo[q] <= Qhi[q], "W+ bounds infeasible"
    new = X.Struct.__new__(X.Struct)
    new.__dict__.update(st.__dict__)
    new.cores = {keys[q]: (Plo[q] + S / 2, Phi[q] + S / 2, Qlo[q] + S / 2, Qhi[q] + S / 2) for q in range(len(occ))}
    new.bounds = (Plo, Phi, Qlo, Qhi)
    new.tag = ("wl",) + tuple(holes)
    # sanity: every W+ box lies inside the W14 box
    for k in st.cores:
        a, b = st.cores[k], new.cores[k]
        assert a[0] <= b[0] <= b[1] <= a[1] and a[2] <= b[2] <= b[3] <= a[3]
    return new


_STRUCTS = {}


def struct_for(holes, wl):
    key = (tuple(tuple(h) for h in holes), bool(wl))
    if key not in _STRUCTS:
        _STRUCTS[key] = wplus_struct(holes) if wl else X.const_struct([tuple(h) for h in holes])
    return _STRUCTS[key]


# ------------------------------------------------------------------ strengthened instance
class SInst(KC.CInst):
    def __init__(self, st, regions, boxes, signs, strong, splits=()):
        KC.CInst.__init__(self, st, regions, boxes, signs, splits=splits)
        self.strong = frozenset(strong)
        self.sbase = (st, regions, boxes, signs, strong)

    def child(self, j, c, side):
        return SInst(*self.sbase, splits=self.csplits + ((j, c, side),))

    def _row(self, name):
        p = name.split(":")
        if p[0] == "aa":
            return self._aa(p)
        if p[0] == "ta":
            return self._ta(p)
        return KC.CInst._row(self, name)

    def _aa(self, p):
        if "aa" not in self.strong:
            raise AssertionError("aa row without 'aa' strengthening")
        if len(p) != 4:
            raise AssertionError("bad aa row name")
        a, b, opt = p[1], p[2], p[3]
        if a == b or a not in self.st.cores or b not in self.st.cores:
            raise AssertionError("aa row: bad cores")
        if len(opt) != 3 or opt[0] not in "xy" or opt[1] not in "+-" or opt[2] not in "+-":
            raise AssertionError("aa row: bad option")
        A = 1 if opt[1] == "+" else -1
        B = Fr(1 if opt[2] == "+" else -1, 64)
        ax = 0 if opt[0] == "x" else 1          # primary axis
        pa, sa_ = self.cv[a] + ax, self.cv[a] + 1 - ax
        pb, sb = self.cv[b] + ax, self.cv[b] + 1 - ax
        z = self.zeta
        # A*(P_b - P_a) + B*(S_b - S_a) >= 1   (Delta = C_b - C_a)
        coef = {pa: pt(Fr(A)), pb: pt(Fr(-A)), sa_: pt(B), sb: pt(-B)}
        rhs = A * (z[pb] - z[pa]) + B * (z[sb] - z[sa_]) - 1
        return (coef, rhs)

    def _ta(self, p):
        if "ta" not in self.strong:
            raise AssertionError("ta row without 'ta' strengthening")
        if len(p) != 4:
            raise AssertionError("bad ta row name")
        i, key, opt = int(p[1]), p[2], p[3]
        if not (0 <= i < self.N) or key not in self.st.cores:
            raise AssertionError("ta row: bad index/core")
        T = self.T[i]
        cma = ia(T.c, ineg(T.a))
        absmax = max(abs(cma[0]), abs(cma[1]))
        W = T.w[0] * (1 - EPS * EPS / 2) - absmax * EPS
        K = (1 + W) / 2
        x, y = 2 * i, 2 * i + 1
        cx, cy = self.cv[key], self.cv[key] + 1
        z = self.zeta
        if opt in ("u+", "u-", "v+", "v-"):
            n = T.u if opt[0] == "u" else T.v
            r = ia(iscal(n[0], z[cx] - z[x]), iscal(n[1], z[cy] - z[y]))   # n.(zetaC - zetaz)
            if opt[1] == "+":      # n.(C - z) >= K
                return ({x: n[0], y: n[1], cx: ineg(n[0]), cy: ineg(n[1])}, r[1] - K)
            return ({x: ineg(n[0]), y: ineg(n[1]), cx: n[0], cy: n[1]}, -r[0] - K)
        if len(opt) != 3 or opt[0] not in "xy" or opt[1] not in "+-" or opt[2] not in "+-":
            raise AssertionError("ta row: bad option")
        A = 1 if opt[1] == "+" else -1
        B = Fr(1 if opt[2] == "+" else -1, 64)
        if opt[0] == "x":
            pv, sv, pc, sc = x, y, cx, cy
        else:
            pv, sv, pc, sc = y, x, cy, cx
        # A*(C_p - z_p) + B*(C_s - z_s) >= K
        coef = {pv: pt(Fr(A)), pc: pt(Fr(-A)), sv: pt(B), sc: pt(-B)}
        rhs = A * (z[pc] - z[pv]) + B * (z[sc] - z[sv]) - K
        return (coef, rhs)

    def options(self, dname):
        p = dname.split(":")
        if p[0] == "aa":
            if "aa" not in self.strong or len(p) != 3:
                raise AssertionError("aa disjunction not allowed / malformed")
            a, b = p[1], p[2]
            if a == b or a not in self.st.cores or b not in self.st.cores:
                raise AssertionError("aa disjunction: bad cores")
            return {f"{pr}{s1}{s2}": [f"{dname}:{pr}{s1}{s2}"] for pr in "xy" for s1 in "+-" for s2 in "+-"}
        if p[0] == "ta":
            if "ta" not in self.strong or len(p) != 3:
                raise AssertionError("ta disjunction not allowed / malformed")
            i, key = int(p[1]), p[2]
            if not (0 <= i < self.N) or key not in self.st.cores:
                raise AssertionError("ta disjunction: bad fields")
            ops = [f"{k}{g}" for k in "uv" for g in "+-"] + \
                  [f"{pr}{s1}{s2}" for pr in "xy" for s1 in "+-" for s2 in "+-"]
            return {o: [f"{dname}:{o}"] for o in ops}
        return KC.CInst.options(self, dname)


def parse_cell(c):
    """'0101' -> (0,'1',0,'1'); '0B02' -> (0,'B',0,'2');  e-labels '0e000e11' -> (0,'e00',0,'e11')."""
    i = 1
    lx = c[i:i + 3] if c[i] == "e" else c[i]
    i += len(lx)
    iy = int(c[i])
    ly = c[i + 1:]
    return (int(c[0]), lx, iy, ly)


def check_record(holes, cells, signs, box, strong, tree):
    for s_ in strong:
        if s_ not in ("aa", "wl", "ta"):
            raise KC.Unsupported("strengthening " + s_)
    st = struct_for(holes, "wl" in strong)
    regions = [parse_cell(c) for c in cells]
    inst = SInst(st, regions, [(Fr(a), Fr(b)) for a, b in box], list(signs), strong)
    stats = KC.new_stats()
    KC.check_tree_c(inst, tree, frozenset(), stats)
    return stats


# ------------------------------------------------------------------ exact coverage (union area)
def union_area(boxes):
    xs = sorted(set([b[0][0] for b in boxes] + [b[0][1] for b in boxes]))
    tot = Fr(0)
    for x0, x1 in zip(xs, xs[1:]):
        ivs = sorted((b[1][0], b[1][1]) for b in boxes if b[0][0] <= x0 and x1 <= b[0][1])
        cur_a, cur_b, L = None, None, Fr(0)
        for a, b in ivs:
            if cur_b is None or a > cur_b:
                if cur_b is not None:
                    L += cur_b - cur_a
                cur_a, cur_b = a, b
            elif b > cur_b:
                cur_b = b
        if cur_b is not None:
            L += cur_b - cur_a
        tot += (x1 - x0) * L
    return tot


def clip(b):
    out = []
    for lo, hi in b:
        lo, hi = max(lo, X.MMIN), min(hi, X.MMAX)
        if lo >= hi:
            return None
        out.append((lo, hi))
    return tuple(out)


def main():
    mode = sys.argv[1]
    ok = True
    if mode == "wlboxes":
        holes = [(int(h[0]), int(h[1])) for h in sys.argv[2].split(",")]
        st0, st1 = struct_for(holes, False), struct_for(holes, True)
        for k in sorted(st1.cores):
            print(k, "W14", [str(float(v))[:8] for v in st0.cores[k]], "W+", [str(float(v))[:8] for v in st1.cores[k]])
        return
    for arg in sys.argv[2:]:
        try:
            if mode == "point":
                c = json.load(open(arg))
                holes = c.get("holes")
                if holes is None:
                    si = c["si"]
                    holes = [list(h) for h in X.hole_orbits()[si][0]]
                stt = check_record(holes, c["cells"], c["signs"], c["box"], c.get("strong", []), c["tree"])
                print(os.path.basename(arg), "cells", c["cells"], "signs", c["signs"], "strong", c.get("strong"),
                      "leaves", stt["leaves"], "rowuse", stt["rowuse"],
                      "minmarg %.3e" % float(stt["minmarg"]) if stt["minmarg"] is not None else "", "CERT OK", flush=True)
            elif mode == "tile":
                hdr = json.load(open(arg + ".header.json"))
                holes = hdr["holes"]
                if "si" in hdr:
                    rep = [list(h) for h in X.hole_orbits()[hdr["si"]][0]]
                    assert sorted(map(tuple, rep)) == sorted(map(tuple, holes)), "si / holes mismatch"
                N = len(hdr["cells"])
                boxes = []
                tl = 0
                mm = None
                rowuse = {}
                with gzip.open(arg + ".jsonl.gz", "rt") as fh:
                    for rec_i, line in enumerate(fh):
                        r = json.loads(line)
                        if len(r["box"]) != N:
                            raise AssertionError("box dimension")
                        stt = check_record(holes, hdr["cells"], hdr["signs"], r["box"], hdr["strong"], r["tree"])
                        tl += stt["leaves"]
                        for k_, v_ in stt["rowuse"].items():
                            rowuse[k_] = rowuse.get(k_, 0) + v_
                        if stt["minmarg"] is not None and (mm is None or stt["minmarg"] < mm):
                            mm = stt["minmarg"]
                        boxes.append(tuple((Fr(a), Fr(b)) for a, b in r["box"]))
                cov_boxes = list(boxes)
                if hdr.get("sym01"):
                    if not (N == 2 and hdr["cells"][0] == hdr["cells"][1] and hdr["signs"][0] == hdr["signs"][1]):
                        raise AssertionError("sym01 without equal cells and signs")
                    cov_boxes += [(b[1], b[0]) for b in boxes]
                if N != 2:
                    raise KC.Unsupported("coverage measure implemented for N = 2 only")
                cl = [b for b in (clip(b) for b in cov_boxes) if b is not None]
                area = union_area(cl)
                dom = (X.MMAX - X.MMIN) ** 2
                print(os.path.basename(arg), "cells", hdr["cells"], "signs", hdr["signs"], "strong", hdr["strong"],
                      "records", len(boxes), "exact leaves", tl, "rowuse", rowuse,
                      "minmarg %.3e" % float(mm) if mm is not None else "",
                      "ALL TREES OK; covered fraction %.4f" % float(area / dom),
                      "COMPLETE" if area == dom else "INCOMPLETE", flush=True)
            else:
                raise SystemExit("unknown mode")
        except KC.Unsupported as e:
            ok = False
            print(os.path.basename(arg), "UNSUPPORTED", str(e)[:200], flush=True)
        except KC.LeafFail as e:
            ok = False
            print(os.path.basename(arg), "FAIL", str(e.args[0])[:200], "path", (e.args[1] if len(e.args) > 1 else [])[:12], flush=True)
        except AssertionError as e:
            ok = False
            print(os.path.basename(arg), "FAIL", str(e)[:200], flush=True)
    print("KC_STRONG PASS" if ok else "KC_STRONG FAIL")


if __name__ == "__main__":
    main()
