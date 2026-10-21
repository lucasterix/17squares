"""probe_pt.py -- DISCOVERY ONLY (c14-orbit20-2): point test of one pair job at one tilt point with a
chosen strengthening (env C14X_STRONG, C14X_AA_PAIRS, C14X_TA_CORES), printing the status and, if the
float B&B reaches a feasible leaf, the absolute float point (T centres, core centres) to out/pt_*.json.
Usage: python3 probe_pt.py CELLS SIGNS M0 M1 [secs] [tag]"""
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
ms = [F(sys.argv[3]), F(sys.argv[4])]
secs = float(sys.argv[5]) if len(sys.argv) > 5 else 120
tag = sys.argv[6] if len(sys.argv) > 6 else "probe"
TT.COUPLED = True
st = TT.load_structures()[20]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
t0 = time.time()
status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(m, m, g) for m, g in zip(ms, signs)], max_nodes=200000, zw=F(1, 16),
                                      want_point=True, deadline=time.time() + secs)
print(cells, signs, [str(m) for m in ms], "strong", sorted(o20_strong.STRONG), "aa", len(o20_strong.AA_PAIRS) or "all",
      "ta", len(o20_strong.TA_CORES) or "all", "->", status, "nodes", nn, "%.1fs" % (time.time() - t0))
if feas is not None:
    P = TT.make_problem(st, regs, [(m, m, g) for m, g in zip(ms, signs)], [(j, F(c), sd) for j, c, sd in feas["zsplits"]])
    z = [float(zt) + zc for zt, zc in zip(P.zeta, feas["z_centred"])]
    out = {"cells": cells, "signs": signs, "m": [str(m) for m in ms], "strong": sorted(o20_strong.STRONG),
           "T": [[z[2 * i], z[2 * i + 1]] for i in range(P.N)],
           "cores": {k: [z[P.cvar[k]], z[P.cvar[k] + 1]] for k in P.ckeys}, "chosen": feas["chosen"], "zsplits": feas["zsplits"]}
    json.dump(out, open(os.path.join(HERE, "out", f"pt_{tag}.json"), "w"), indent=1)
    print("T centres", [[round(v, 4) for v in t] for t in out["T"]])
