"""Positive controls for engine bb2: boxes containing an exact R_core^0 witness must never be killed (JB off).
Usage: python3 bb2_controls.py   (expected last line: CONTROLS PASSED)"""
import json, sys
from fractions import Fraction as Fr
import bb2

def tpar(u):
    c, g = Fr(u[0]), Fr(u[1])
    for n in [(c, g), (-g, c), (-c, -g), (g, -c)]:
        if n[0] > 0 and n[1] >= 0:
            return n[1] / (1 + n[0])

def boxes_containing(root, t, x, y, depths):
    out = []
    for K in depths:
        b = [root]
        for (lo, hi), v in zip(bb2.ROOTS[root], (t, x, y)):
            w = (hi - lo) / 2 ** K
            i = int((v - lo) / w)
            i = min(max(i, 0), 2 ** K - 1)
            assert lo + i * w <= v <= lo + (i + 1) * w
            b += [K, i]
        out.append(tuple(b))
    return out

def main():
    bb2.set_roots()
    ok = True
    cands = [("PAIR-WITNESS r=3", "run01_copy/cands/PAIRW_p.json", 3)]
    extra = [a for a in sys.argv[1:]]
    for f in extra:
        cands.append((f, f, None))
    for name, path, r in cands:
        c = json.load(open(path))
        r = int(c["r"]) if r is None else r
        q = [(tpar(c[k]["u"]), Fr(c[k]["z"][0]), Fr(c[k]["z"][1])) for k in ("Q1", "Q2")]
        if q[0][1] > bb2._V / 2:     # mirror WLOG x1 <= V/2 is only for the certificate root; controls use the
            q[0], q[1] = q[1], q[0]  # labelling with Q1 in root 1
        if q[0][1] > bb2._V / 2:
            print("skip", name, "(no square with x <= V/2)"); continue
        B1 = boxes_containing(1, *q[0], range(0, 17))
        B2 = boxes_containing(2, *q[1], range(0, 17))
        for jb in (False, True):
            first_kill = None
            for b1, b2 in zip(B1, B2):
                for M in (bb2.EX, bb2.FL):
                    k = bb2.node_kill(b1, b2, r, jb, M)
                    if k and first_kill is None:
                        first_kill = (b1[1], "exact" if M.exact else "float", k)
            print(name, "JB" if jb else "noJB", "first kill:", first_kill)
            if not jb and first_kill is not None:
                ok = False
    print("CONTROLS PASSED" if ok else "CONTROLS FAILED")

main()
