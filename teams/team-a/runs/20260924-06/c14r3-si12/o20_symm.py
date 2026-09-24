"""o20_symm.py -- NEW (worker c14-orbit20-2): rename a certificate job of the strengthened coupled
relaxation R14X+ (o20 format) under a symmetry of the constant hole structure si 20,
holes {(1,1),(2,2)}:

  D  : (x, y) -> (y, x)            (diagonal reflection; flips every tilt sign)
  H  : (x, y) -> (V - x, V - y)    (half-turn; keeps every tilt sign)
  DH : H followed by D.

The OUTPUT IS NOT TRUSTED: it is only a candidate certificate of the image job, which must be
verified from scratch by o20_verify.py (tile mode) like any other job.  The renaming is therefore a
'checked renaming': no equivariance of the relaxation is assumed anywhere in the logic.

Maps (N T squares, core keys 'kl'):
  D: cell (ix,lx,iy,ly) -> (iy,ly,ix,lx); signs -> -signs; key kl -> lk; T var 2i+c -> 2i+(1-c);
     core var (kl,c) -> (lk,1-c); z-split value unchanged;
     pk:i:L/R/B/T -> B/T/L/R (options and parts unchanged); tt option o k g -> o k' g (u<->v);
     tc:i:kl:opt -> tc:i:lk:opt' (xr<->yu, xl<->yd, u+-<->v+-); ch:x:a:b -> ch:y:a':b';
     aa:a:b:(p,s1,s2) -> aa:a':b':(p',s1,s2) if a'<b', else aa:b':a':(p',-s1,-s2);
     ta:i:kl:opt -> ta:i:lk:opt' (u<->v; x s1 s2 -> y s1 s2).
  H: labels 1<->2 on both axes (component index kept: si 20 has one live component per axis,
     symmetric under x -> V-x); signs kept; key kl -> (3-k)(3-l); variables kept, z-split value
     c -> V - c with the 'lo'/'hi' subtrees exchanged;
     pk:i:L/R/B/T -> R/L/T/B, option mM -> m(4-M), parts lo<->hi, lc<->hc (p, np kept);
     tt option o k g -> o k (-g); tc: xr<->xl, yu<->yd, u+<->u-, v+<->v-;
     ch:x:a:b -> ch:x:H(b):H(a); aa:a:b:opt -> aa:H(b):H(a):opt (H reverses the key order);
     ta: u+<->u-, v+<->v-, x s1 s2 -> x (-s1)(-s2).
  S: (two T squares) exchange the labels of T0 and T1: T variables 0<->1, pk:i -> pk:(1-i), tc/ta:i -> (1-i),
     tt:0:1:o k g -> tt:0:1:(1-o) k (-g) (the row g n_o.(z_1 - z_0) >= K read with exchanged labels),
     tilt boxes and cells/signs exchanged; aa, ch unchanged.
Usage: python3 o20_symm.py SYMS SRC_BASE DST_BASE   (SYMS a word over D, H, S applied right to left, e.g. DS =
S first, then D; bases without .header.json / .jsonl.gz)"""
import gzip
import json
import os
import sys
from fractions import Fraction as Q

V = Q(11689, 2500)
SWAPLAB = {"1": "2", "2": "1", "B": "B", "*": "*"}


def keyD(k):
    return k[1] + k[0]


def keyH(k):
    return str(3 - int(k[0])) + str(3 - int(k[1]))


def flipsign(c):
    return "-" if c == "+" else "+"


class RenS:
    """label exchange of the two T squares (N = 2)."""

    def __init__(self, N):
        assert N == 2
        self.sym = "S"

    def var(self, j):
        return {0: 2, 1: 3, 2: 0, 3: 1}.get(j, j)

    def row(self, name):
        p = name.split(":")
        if p[0] in ("pk", "tc", "ta"):
            return ":".join([p[0], str(1 - int(p[1]))] + p[2:])
        if p[0] == "tt":
            assert p[1] == "0" and p[2] == "1"
            o, k, g = p[3][0], p[3][1], p[3][2:]
            return f"tt:0:1:{1 - int(o)}{k}{ {'+1': '-1', '-1': '+1'}[g] }".replace(" ", "")
        return name

    def dname(self, name):
        p = name.split(":")
        if p[0] in ("pk", "tc", "ta"):
            return ":".join([p[0], str(1 - int(p[1]))] + p[2:])
        return name

    def opt(self, dname_src, on):
        if dname_src.startswith("tt:"):
            return str(1 - int(on[0])) + on[1] + flipsign(on[2])
        return on

    def tree(self, t):
        if "e" in t:
            return {"e": 1}
        if "f" in t:
            return {"f": [[self.row(n), y] for n, y in t["f"]]}
        if "z" in t:
            return {"z": [self.var(int(t["z"][0])), t["z"][1]], "lo": self.tree(t["lo"]), "hi": self.tree(t["hi"])}
        dn = t["b"]
        return {"b": self.dname(dn), "c": {self.opt(dn, on): self.tree(sub) for on, sub in t["c"].items()}}


class Ren:
    def __init__(self, sym, N, keys):
        assert sym in ("D", "H")
        self.sym, self.N, self.keys = sym, N, sorted(keys)
        self.kmap = {k: (keyD(k) if sym == "D" else keyH(k)) for k in self.keys}
        assert sorted(self.kmap.values()) == self.keys, "key set not invariant"
        self.cv = {k: 2 * N + 2 * q for q, k in enumerate(self.keys)}
        self.inv = {}
        for k, j in self.cv.items():
            self.inv[j] = (k, 0)
            self.inv[j + 1] = (k, 1)

    def var(self, j):
        if j < 2 * self.N:
            i, c = divmod(j, 2)
            return 2 * i + (1 - c) if self.sym == "D" else j
        k, c = self.inv[j]
        k2 = self.kmap[k]
        return self.cv[k2] + ((1 - c) if self.sym == "D" else c)

    def aa_pair(self, a, b, opt):
        a2, b2 = self.kmap[a], self.kmap[b]
        prim, s1, s2 = opt[0], opt[1], opt[2]
        if self.sym == "D":
            prim = "y" if prim == "x" else "x"
        else:
            s1, s2 = flipsign(s1), flipsign(s2)          # Delta -> -Delta
        if a2 > b2:                                      # canonical order a < b: Delta -> -Delta
            a2, b2 = b2, a2
            s1, s2 = flipsign(s1), flipsign(s2)
        return a2, b2, prim + s1 + s2

    def dname(self, name):
        p = name.split(":")
        if p[0] == "pk":
            sd = {"L": "B", "R": "T", "B": "L", "T": "R"} if self.sym == "D" else {"L": "R", "R": "L", "B": "T", "T": "B"}
            return f"pk:{p[1]}:{sd[p[2]]}"
        if p[0] in ("tt",):
            return name
        if p[0] in ("tc", "ta"):
            return f"{p[0]}:{p[1]}:{self.kmap[p[2]]}"
        if p[0] == "aa":
            a2, b2, _ = self.aa_pair(p[1], p[2], "x++")
            return f"aa:{a2}:{b2}"
        raise ValueError(name)

    def opt(self, dname_src, on):
        p = dname_src.split(":")
        if p[0] == "pk":
            if on == "np":
                return on
            m = int(on[1:])
            return on if self.sym == "D" else f"m{4 - m}"
        if p[0] == "tt":
            o, k, g = on[0], on[1], on[2]
            if self.sym == "D":
                k = "v" if k == "u" else "u"
            else:
                g = flipsign(g)
            return o + k + g
        if p[0] == "tc":
            if self.sym == "D":
                return {"xr": "yu", "yu": "xr", "xl": "yd", "yd": "xl", "u+": "v+", "v+": "u+", "u-": "v-", "v-": "u-"}[on]
            return {"xr": "xl", "xl": "xr", "yu": "yd", "yd": "yu", "u+": "u-", "u-": "u+", "v+": "v-", "v-": "v+"}[on]
        if p[0] == "aa":
            return self.aa_pair(p[1], p[2], on)[2]
        if p[0] == "ta":
            if on[0] in "uv":
                if self.sym == "D":
                    return ("v" if on[0] == "u" else "u") + on[1]
                return on[0] + flipsign(on[1])
            if self.sym == "D":
                return ("y" if on[0] == "x" else "x") + on[1:]
            return on[0] + flipsign(on[1]) + flipsign(on[2])
        raise ValueError(dname_src)

    def row(self, name):
        p = name.split(":")
        if p[0] == "pk":
            dn = self.dname(":".join(p[:3]))
            o2 = self.opt(":".join(p[:3]), p[3])
            if len(p) == 4:
                return f"{dn}:{o2}"
            part = p[4]
            if self.sym == "H":
                part = {"p": "p", "lo": "hi", "hi": "lo", "lc": "hc", "hc": "lc"}[part]
            return f"{dn}:{o2}:{part}"
        if p[0] == "tt":
            o, k, g = p[3][0], p[3][1], p[3][2:]
            if self.sym == "D":
                k = "v" if k == "u" else "u"
            else:
                g = {"+1": "-1", "-1": "+1"}[g]
            return f"tt:{p[1]}:{p[2]}:{o}{k}{g}"
        if p[0] in ("tc", "ta"):
            return f"{self.dname(':'.join(p[:3]))}:{self.opt(':'.join(p[:3]), p[3])}"
        if p[0] == "aa":
            a2, b2, o2 = self.aa_pair(p[1], p[2], p[3])
            return f"aa:{a2}:{b2}:{o2}"
        if p[0] == "ch":
            a2, b2 = self.kmap[p[2]], self.kmap[p[3]]
            if self.sym == "D":
                return f"ch:{'y' if p[1] == 'x' else 'x'}:{a2}:{b2}"
            return f"ch:{p[1]}:{b2}:{a2}"
        raise ValueError(name)

    def tree(self, t):
        if "e" in t:
            return {"e": 1}
        if "f" in t:
            return {"f": [[self.row(n), y] for n, y in t["f"]]}
        if "z" in t:
            j, c = int(t["z"][0]), Q(t["z"][1])
            j2 = self.var(j)
            if self.sym == "D":
                return {"z": [j2, str(c)], "lo": self.tree(t["lo"]), "hi": self.tree(t["hi"])}
            return {"z": [j2, str(V - c)], "lo": self.tree(t["hi"]), "hi": self.tree(t["lo"])}
        dn = t["b"]
        return {"b": self.dname(dn), "c": {self.opt(dn, on): self.tree(sub) for on, sub in t["c"].items()}}


def cell_map(sym, code):
    ix, lx, iy, ly = code[0], code[1], code[2], code[3]
    if sym == "D":
        return iy + ly + ix + lx
    assert ix == "0" and iy == "0", "H renaming written for one live component per axis (si 20)"
    return ix + SWAPLAB[lx] + iy + SWAPLAB[ly]


def main():
    syms, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    assert syms and set(syms) <= set("DHS")
    hdr = json.load(open(src + ".header.json"))
    assert hdr["holes"] == [[1, 1], [2, 2]] and hdr["si"] == 20
    assert not os.path.exists(dst + ".jsonl.gz") and not os.path.exists(dst + ".header.json"), "refusing to overwrite"
    N = len(hdr["cells"])
    occ = [f"{k}{l}" for k in range(4) for l in range(4) if [k, l] not in hdr["holes"]]
    steps = list(syms[::-1])            # 'DH' = H first, then D
    recs = []
    with gzip.open(src + ".jsonl.gz", "rt") as fh:
        for line in fh:
            recs.append(json.loads(line))
    cells, signs = list(hdr["cells"]), list(hdr["signs"])
    aa_pairs = list(hdr.get("aa_pairs", []))
    for sym in steps:
        if sym == "S":
            R = RenS(N)
            recs = [{"box": [r["box"][1], r["box"][0]], "tree": R.tree(r["tree"])} for r in recs]
            cells, signs = [cells[1], cells[0]], [signs[1], signs[0]]
            continue
        R = Ren(sym, N, occ)
        recs = [{"box": r["box"], "tree": R.tree(r["tree"])} for r in recs]
        cells = [cell_map(sym, c) for c in cells]
        if sym == "D":
            signs = [-g for g in signs]
        aa_pairs = sorted(":".join(R.aa_pair(p.split(":")[0], p.split(":")[1], "x++")[:2]) for p in aa_pairs)
    h2 = dict(hdr)
    if "S" in syms:
        h2["half"] = False
    h2.update({"job": os.path.basename(dst), "cells": cells, "signs": signs, "aa_pairs": aa_pairs,
               "derived_from": {"job": hdr["job"], "symmetry": syms, "note": "checked renaming; verify with o20_verify.py tile"}})
    with gzip.open(dst + ".jsonl.gz", "wt") as fh:
        for r in recs:
            fh.write(json.dumps(r, separators=(",", ":")) + "\n")
    json.dump(h2, open(dst + ".header.json", "w"))
    print("renamed", src, "->", dst, "by", syms, "records", len(recs), "cells", cells, "signs", signs)


if __name__ == "__main__":
    main()
