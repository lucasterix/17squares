"""adv_rationalise.py -- adversary-rks1: turn a float 16-square configuration (adv_pack16_search.py
output, one jsonl line) into EXACT rational data, or map an exact configuration by a symmetry of the
hole set {(1,1),(2,2)}.  The output is only a candidate: adv_pack16_exact.py decides everything
exactly.  (Rounding: centres and rotation parameters m = tan(angle/2) to denominators <= 10^8;
A squares: |mA| clamped to <= 1/128.)

Usage:
  python3 adv_rationalise.py float IN.jsonl LINE OUT.json
  python3 adv_rationalise.py map {transpose|rot180} IN.json OUT.json
Map semantics (exact): transpose (x,y) -> (y,x): cell kl -> lk, m -> -m (a reflection reverses the
rotation sense), T cells 0101 / 0202 fixed.  rot180 (x,y) -> (V-x, V-y): cell kl -> (3-k)(3-l), m kept,
T cell 0101 <-> 0202 (the two T squares are re-ordered so that T0 is again in 0101).
"""
import json
import math
import sys
from fractions import Fraction as F

V = F(11689, 2500)
DEN = 10 ** 8


def q(x):
    return F(x).limit_denominator(DEN)


def from_float(line):
    d = json.loads(line)
    x, keys, signs = d["x"], d["keys"], d["signs"]
    A = {}
    for i, k in enumerate(keys):
        cx, cy, ph = x[3 * i:3 * i + 3]
        th = math.sin(ph) / 64
        mA = q(math.tan(th / 2))
        mA = max(min(mA, F(1, 128)), F(-1, 128))
        A[k] = [str(q(cx)), str(q(cy)), str(mA)]
    T, m = [], []
    for i in range(2):
        cx, cy, t = x[42 + 3 * i:45 + 3 * i]
        T.append([str(q(cx)), str(q(cy))])
        m.append(str(q(math.tan(t / 2))))
    return {"cells": d["cells"], "signs": signs, "m": m, "T": T, "A": A,
            "provenance": "rationalised from float discovery (adv_pack16_search.py); exactness decided by adv_pack16_exact.py"}


def load_exact(d):
    if "A" in d:
        A = {k: [F(v[0]), F(v[1]), F(v[2])] for k, v in d["A"].items()}
    else:
        A = {k: [F(v[0]), F(v[1]), F(0)] for k, v in d["cores"].items()}
    return A, [[F(a), F(b)] for a, b in d["T"]], [F(x) for x in d["m"]], list(d["signs"])


def do_map(d, how):
    A, T, m, sg = load_exact(d)
    A2 = {}
    if how == "transpose":
        for k, (X, Y, mA) in A.items():
            A2[k[1] + k[0]] = [Y, X, -mA]
        T2 = [[t[1], t[0]] for t in T]
        m2 = list(m)                      # unsigned parameters unchanged ...
        sg2 = [-s for s in sg]            # ... the sense of rotation flips
    elif how == "rot180":
        for k, (X, Y, mA) in A.items():
            A2["%d%d" % (3 - int(k[0]), 3 - int(k[1]))] = [V - X, V - Y, mA]
        T2 = [[V - T[1][0], V - T[1][1]], [V - T[0][0], V - T[0][1]]]
        m2 = [m[1], m[0]]
        sg2 = [sg[1], sg[0]]
    else:
        raise SystemExit("unknown map")
    return {"cells": ["0101", "0202"], "signs": sg2, "m": [str(x) for x in m2],
            "T": [[str(a), str(b)] for a, b in T2], "A": {k: [str(v) for v in A2[k]] for k in sorted(A2)},
            "provenance": "exact image under %s of %s" % (how, d.get("_src", "input"))}


def main():
    mode = sys.argv[1]
    if mode == "float":
        lines = open(sys.argv[2]).read().strip().splitlines()
        out = from_float(lines[int(sys.argv[3])])
        json.dump(out, open(sys.argv[4], "w"), indent=0)
    elif mode == "map":
        d = json.load(open(sys.argv[3]))
        d["_src"] = sys.argv[3].split("/")[-1]
        json.dump(do_map(d, sys.argv[2]), open(sys.argv[4], "w"), indent=0)
    else:
        raise SystemExit(__doc__)
    print("written", sys.argv[-1])


if __name__ == "__main__":
    main()
