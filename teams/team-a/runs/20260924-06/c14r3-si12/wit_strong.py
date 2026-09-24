"""wit_strong.py (c14r3-si12, NEW, exact): evaluate the strengthening devices of Lemmas W+, S1, S2 at an
exact relaxation point (T centres, core centres = A centres, point tilts) using the VERIFIER's own row code
(o20_verify.Inst, copied byte-identically from c14-orbit20-2 @ 431e83c).

For every disjunction the best option slack is reported (a row is  sum coef*delta <= rhs  in centred variables;
slack = rhs - lhs; >= 0 means the row holds).  Also reports whether every core centre lies in its Lemma W+ box.
Direction: a violated disjunction at the point means that this POINT is not a point of the strengthened
relaxation (a point-specific statement; it is NOT infeasibility of any relaxation over a tilt box).
Variable order of the input file: x_0, y_0, ..., x_{N-1}, y_{N-1}, then the core centres (X, Y) in sorted key
order (the order of c14x_verify.Inst and o20_verify.Inst).
Usage: python3 wit_strong.py WITNESS.json"""
import json
import sys
from fractions import Fraction as Q

import o20_verify as O

HOLES = {12: [(0, 1), (1, 2)], 20: [(1, 1), (2, 2)]}


def evaluate(path):
    w = json.load(open(path))
    holes = HOLES[w["si"]]
    cells = ["%d%s%d%s" % tuple(r) for r in w["regions"]]
    ms = [Q(m) for m in w["m"]]
    N = len(cells)
    z = [Q(x) for x in w["centres"]]
    out = {"file": path, "cells": cells, "signs": w["signs"], "m": [str(m) for m in ms]}
    # 1. Lemma W+ boxes (wl) versus the W14 boxes
    for wl in (False, True):
        st = O.build_structure(holes, wl)
        inst = O.Inst(st, cells, [(m, m) for m in ms], w["signs"], ["aa", "ta"] + (["wl"] if wl else []))
        assert len(z) == len(inst.lo) == 2 * N + 2 * len(inst.keys)
        bad = [(j, float(inst.lo[j] - z[j]) if z[j] < inst.lo[j] else float(z[j] - inst.hi[j]))
               for j in range(len(z)) if not (inst.lo[j] <= z[j] <= inst.hi[j])]
        out["box_violations_wl" if wl else "box_violations_w14"] = bad
    # rows evaluated with the W14 instance (the row value n.(C - z) does not depend on the box centre zeta)
    st = O.build_structure(holes, False)
    inst = O.Inst(st, cells, [(m, m) for m in ms], w["signs"], ["aa", "ta"])
    delta = [z[j] - inst.zeta[j] for j in range(len(z))]

    def slack(rowname):
        coef, rhs = inst.row(rowname)
        lhs = sum(max(c[0] * delta[j], c[1] * delta[j]) for j, c in coef.items())
        return rhs[0] - lhs

    def best(dname):
        b = None
        for on, rows in inst.options(dname).items():
            v = min(slack(r) for r in rows)
            if b is None or v > b[1]:
                b = (on, v)
        return b
    keys = inst.keys
    aa = {}
    for ia, a in enumerate(keys):
        for b in keys[ia + 1:]:
            on, v = best(f"aa:{a}:{b}")
            aa[f"{a}:{b}"] = (on, v)
    ta = {}
    for i in range(N):
        for k in keys:
            on, v = best(f"ta:{i}:{k}")
            ta[f"{i}:{k}"] = (on, v)
    out["aa_violated"] = sorted(((k, on, float(v)) for k, (on, v) in aa.items() if v < 0), key=lambda t: t[2])
    out["ta_violated"] = sorted(((k, on, float(v)) for k, (on, v) in ta.items() if v < 0), key=lambda t: t[2])
    out["aa_min"] = float(min(v for _, v in aa.values()))
    out["ta_min"] = float(min(v for _, v in ta.values()))
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = evaluate(p)
        print(json.dumps({k: r[k] for k in ("file", "cells", "signs", "m", "aa_min", "ta_min")}))
        print("  W14 box violations:", r["box_violations_w14"])
        print("  W+  box violations:", r["box_violations_wl"])
        print("  S1 (aa) violated pairs:", r["aa_violated"])
        print("  S2 (ta) violated pairs:", r["ta_violated"])
