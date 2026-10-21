"""probe2.py -- discovery/production helper (c14-orbit20): spatial-first B&B (o20_bnb.bnb2) at a tilt
box (point or box) for given cells/signs, coupled mode, strengthened families from env C14X_STRONG.
Usage: python3 probe2.py SI CELLS SIGNS M0s M1s MAXNODES ZW OUT.json   (M0s/M1s: comma lists)"""
import json
import sys
import time
from fractions import Fraction as F
import c14x_tile as TT
import o20_bnb

si = int(sys.argv[1])
cells = sys.argv[2].split(",")
signs = [int(x) for x in sys.argv[3].split(",")]
m0 = [F(x) for x in sys.argv[4].split(",")]
m1 = [F(x) for x in sys.argv[5].split(",")]
maxn = int(sys.argv[6])
zw = F(sys.argv[7])
out = sys.argv[8] if len(sys.argv) > 8 else None
st = TT.load_structures()[si]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
TT.COUPLED = True
t0 = time.time()
status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(a, b, g) for a, b, g in zip(m0, m1, signs)], max_nodes=maxn, zw=zw,
                                      want_point=True)
print("status", status, "nodes", nn, "secs %.1f" % (time.time() - t0))
if feas:
    print("feasible point: zsplits", feas["zsplits"][:6], "...")
if out and tree is not None:
    import o20_strong
    json.dump({"si": si, "cells": cells, "signs": signs, "box": [[str(a), str(b)] for a, b in zip(m0, m1)],
               "strong": sorted(o20_strong.STRONG), "aa_pairs": sorted(":".join(p) for p in o20_strong.AA_PAIRS),
               "ta_cores": sorted(o20_strong.TA_CORES), "tree": tree}, open(out, "w"))
