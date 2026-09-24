"""point_cert.py -- NEW (c14-orbit20-2): producer of a single point (or box) certificate file for
o20_verify.py (single mode).  Usage: python3 point_cert.py CELLS SIGNS M0 M1 OUT.json [M0hi M1hi]
env C14X_STRONG / C14X_AA_PAIRS select the strengthening (recorded in the file)."""
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "c14x"))
import c14x_tile as TT   # noqa: E402
import o20_bnb           # noqa: E402
import o20_strong        # noqa: E402

cells = sys.argv[1].split(",")
signs = [int(x) for x in sys.argv[2].split(",")]
lo = [F(sys.argv[3]), F(sys.argv[4])]
hi = [F(sys.argv[6]), F(sys.argv[7])] if len(sys.argv) > 7 else lo
TT.COUPLED = True
st = TT.load_structures()[20]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
t0 = time.time()
status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(a, b, g) for a, b, g in zip(lo, hi, signs)], max_nodes=200000,
                                      zw=F(1, 16), deadline=time.time() + 600)
print(cells, signs, [str(x) for x in lo], [str(x) for x in hi], status, "nodes", nn, "%.1fs" % (time.time() - t0))
if status == "cert":
    json.dump({"holes": [[1, 1], [2, 2]], "cells": cells, "signs": signs, "box": [[str(a), str(b)] for a, b in zip(lo, hi)],
               "strong": sorted(o20_strong.STRONG), "aa_pairs": sorted(":".join(p) for p in o20_strong.AA_PAIRS),
               "tree": tree}, open(sys.argv[5], "w"))
