"""probe_point.py -- discovery helper (c14-orbit20): run the producer B&B at POINT tilts for given
cells/signs, coupled mode, with or without the strengthened families (env C14X_STRONG).
Prints status cert/feasible/open and the node count.  A 'cert' tree is written to OUT if given."""
import json
import sys
import time
from fractions import Fraction as F
import c14x_tile as TT

si = int(sys.argv[1])
cells = sys.argv[2].split(",")
signs = [int(x) for x in sys.argv[3].split(",")]
ms = [F(x) for x in sys.argv[4].split(",")]
maxn = int(sys.argv[5]) if len(sys.argv) > 5 else 20000
zd = int(sys.argv[6]) if len(sys.argv) > 6 else 1
out = sys.argv[7] if len(sys.argv) > 7 else None
st = TT.load_structures()[si]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
TT.COUPLED = True
t0 = time.time()
status, tree, nn = TT.solve_box(st, regs, [(m, m, g) for m, g in zip(ms, signs)], maxn, zd, stop_at_feasible=bool(int(__import__("os").environ.get("STOPF","0"))))
print("status", status, "nodes", nn, "secs %.1f" % (time.time() - t0))
if out and tree is not None:
    json.dump({"si": si, "cells": cells, "signs": signs, "m": [str(m) for m in ms], "tree": tree}, open(out, "w"))
