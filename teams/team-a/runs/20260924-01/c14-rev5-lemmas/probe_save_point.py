"""probe_save_point.py -- DISCOVERY ONLY (worker c14-rev5-lemmas): like probe_outside_cut.py, but for
one tilt point it also saves the float point (T centres, core centres) that the PRODUCER's float B&B
(c14-orbit20-2/c14x/o20_bnb.bnb2, read-only, bytecode caching disabled) reaches, in the START format
of c14-orbit20-2's exact_point.py.  Output only in this directory.
Usage: python3 probe_save_point.py M0 M1 S0 S1 OUT.json   (cells (0101,0202), si 20, strong wl+aa(11)+ta)
"""
import json
import os
import sys
import time
from fractions import Fraction as F

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
AA11 = "01:10,01:12,02:13,03:12,10:21,12:21,12:23,20:31,21:30,21:32,23:32"
os.environ["C14X_STRONG"] = "wl,aa,ta"
os.environ["C14X_AA_PAIRS"] = AA11
os.environ["C14X_TA_CORES"] = ""
sys.path.insert(0, os.path.join(ROOT, "teams/team-a/runs/20260923-04/c14-orbit20-2/c14x"))
import c14x_tile as TT   # noqa: E402
import o20_bnb           # noqa: E402

ms = [F(sys.argv[1]), F(sys.argv[2])]
signs = [int(sys.argv[3]), int(sys.argv[4])]
out = sys.argv[5]
if not os.path.abspath(out).startswith(HERE + os.sep):
    raise SystemExit("output must be inside " + HERE)
TT.COUPLED = True
st = TT.load_structures()[20]
cells = ["0101", "0202"]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
t0 = time.time()
status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(m, m, g) for m, g in zip(ms, signs)], max_nodes=200000, zw=F(1, 16),
                                      want_point=True, deadline=time.time() + 300)
print("status", status, "nodes", nn, "%.1fs" % (time.time() - t0))
if feas is None:
    raise SystemExit("no float point")
P = TT.make_problem(st, regs, [(m, m, g) for m, g in zip(ms, signs)], [(j, F(c), sd) for j, c, sd in feas["zsplits"]])
z = [float(zt) + zc for zt, zc in zip(P.zeta, feas["z_centred"])]
res = {"cells": cells, "signs": signs, "m": [str(m) for m in ms], "strong": ["aa", "ta", "wl"],
       "aa_pairs": AA11.split(","), "T": [[z[2 * i], z[2 * i + 1]] for i in range(P.N)],
       "cores": {k: [z[P.cvar[k]], z[P.cvar[k] + 1]] for k in P.ckeys}, "label": "DISCOVERY float point"}
json.dump(res, open(out, "w"), indent=1)
print("saved", out)
