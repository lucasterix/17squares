"""kc_strong_witness.py -- exact test of the known COUPLED relaxation witnesses (relaxation points of R14 ^ X14,
not packings) against the strengthening of DERIVATION_STRONG.md: do they satisfy Lemma S1 for every core
pair, Lemma W+ (constant structures), Lemma S2 for every (T square, core)?  A violation means the
strengthened relaxation excludes that witness point (not that the job closes).  Exact Fractions.

Witnesses: teams/team-a/runs/20260923-01/c14-shards/const-0/witness/*coupled*.json (si 20) and
teams/team-a/runs/20260923-03/c14r2-shards/*/witness/*.json with mode 'coupled'.
Usage: python3 kc_strong_witness.py            Prints one line per witness and KC_STRONG_WITNESS DONE.
"""
import glob
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_lib as X          # noqa: E402
import kc_coupled as KC     # noqa: E402
import kc_strong as KS      # noqa: E402


def load(path):
    w = json.load(open(path))
    if "cells" in w:
        cells = [KS.parse_cell(c) for c in w["cells"]]
        z = [Fr(c) for c in w["centres_abs"]]
        coupled = len(z) > 2 * len(cells)
    else:
        cells = [tuple(r) if len(r) == 4 else (r[0], "*", r[1], "*") for r in w["regions"]]
        z = [Fr(c) for c in w["centres"]]
        coupled = w.get("mode") == "coupled"
    return w, cells, z, coupled


def main():
    files = sorted(glob.glob(os.path.join(HERE, "..", "..", "20260923-01", "c14-shards", "const-0", "witness", "*.json")))
    files += sorted(glob.glob(os.path.join(HERE, "..", "c14r2-shards", "*", "witness", "*.json")))
    out = []
    for f in files:
        w, cells, z, coupled = load(f)
        name = os.path.relpath(f, os.path.join(HERE, "..", ".."))
        if not coupled:
            continue
        moving = any(str(c[1]).startswith("e") or str(c[3]).startswith("e") for c in cells)
        if moving:
            print(name, "moving pattern: W+ not derived; S1/S2 only")
            st = [X.pattern_struct(k) for k in X.moving_patterns()][int(w["si"])]
            holes = None
        else:
            holes = [list(h) for h in X.hole_orbits()[int(w["si"])][0]]
            st = X.const_struct([tuple(h) for h in holes])
        ms = [Fr(m) for m in w["m"]]
        inst = KS.SInst(st, cells, [[m, m] for m in ms], w["signs"], ["aa", "ta"])
        assert len(z) == len(inst.lo), "coordinate count"
        C = {k: (z[inst.cv[k]], z[inst.cv[k] + 1]) for k in inst.keys}
        r = {"witness": name, "si": int(w["si"])}
        # W+
        if holes is not None:
            wst = KS.wplus_struct(holes)
            outside = []
            for k, (x, y) in C.items():
                b = wst.cores[k]
                if not (b[0] <= x <= b[1] and b[2] <= y <= b[3]):
                    d = max(b[0] - x, x - b[1], b[2] - y, y - b[3])
                    outside.append((k, float(d)))
            r["wplus_outside"] = outside
        # S1
        viol = []
        keys = sorted(C)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                dx, dy = abs(C[b][0] - C[a][0]), abs(C[b][1] - C[a][1])
                v = max(dx + dy / 64, dy + dx / 64) - 1
                if v < 0:
                    viol.append((a, b, float(v)))
        r["s1_violations"] = sorted(viol, key=lambda t: t[2])
        # S2 (point tilts: exact coefficients)
        v2 = []
        for i in range(len(cells)):
            for k in keys:
                best = None
                for o, rows in inst.options(f"ta:{i}:{k}").items():
                    coef, rhi = inst.row(rows[0])
                    val = sum(c[0] * (z[j] - inst.zeta[j]) for j, c in coef.items()) - rhi   # <= 0 means holds
                    best = val if best is None else min(best, val)
                if best > 0:
                    v2.append((i, k, float(-best)))
        r["s2_violations"] = v2
        out.append(r)
        print(name, "W+ outside:", r.get("wplus_outside"), "| S1 violated pairs:", len(viol),
              [(a, b, "%.4f" % v) for a, b, v in r["s1_violations"][:4]], "| S2 violated:", len(v2), flush=True)
    json.dump(out, open(os.path.join(HERE, "kc_strong_witness.json"), "w"), indent=1)
    print("KC_STRONG_WITNESS DONE")


if __name__ == "__main__":
    main()
