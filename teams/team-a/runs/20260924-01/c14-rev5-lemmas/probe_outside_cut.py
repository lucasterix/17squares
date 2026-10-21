"""probe_outside_cut.py -- DISCOVERY ONLY (worker c14-rev5-lemmas).  Floats choose; nothing here is a
certificate or a theorem.  Question: after the H16-R3 rank cut removes the closed box [1/128, r]^2,
is the strengthened coupled relaxation R14X+ (wl + aa(11 diagonal pairs) + ta, as in c14-orbit20-2)
of the si-20 cross pair (0101, 0202) still LP-feasible at tilt points just OUTSIDE the cut?
If yes, the rank cut alone does not close that pair (the closure needs triples or other lemmas).

It runs the PRODUCER's float branch-and-bound (o20_bnb.bnb2 of
teams/team-a/runs/20260923-04/c14-orbit20-2/c14x/, read-only, bytecode caching disabled) at point
tilt boxes [m, m].  Disclosed use of producer code, information only.  Output: probe_outside_cut.jsonl
in this directory.  Usage: python3 probe_outside_cut.py [secs_per_point]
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

R = F(54310919, 2 ** 30)
secs = float(sys.argv[1]) if len(sys.argv) > 1 else 150
TT.COUPLED = True
st = TT.load_structures()[20]
cells = ["0101", "0202"]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
points = [
    ((1, 1), (F(1, 128), F(1, 128))),            # inside the cut (orbit20-2's exact R14X+ point): sanity
    ((1, 1), (R + F(1, 2 ** 20), F(1, 128))),    # just outside the cut
    ((1, 1), (F(1, 8), F(1, 128))),
    ((1, 1), (F(1, 8), F(1, 8))),
    ((1, 1), (F(1, 4), F(1, 128))),
    ((1, 1), (F(2, 5), F(1, 128))),
    ((1, -1), (R + F(1, 2 ** 20), F(1, 128))),
]
out = os.path.join(HERE, "probe_outside_cut.jsonl")
for signs, ms in points:
    t0 = time.time()
    status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(m, m, g) for m, g in zip(ms, signs)], max_nodes=200000,
                                          zw=F(1, 16), want_point=True, deadline=time.time() + secs)
    rec = {"cells": cells, "signs": list(signs), "m": [str(m) for m in ms], "m_float": [float(m) for m in ms],
           "in_cut": all(m <= R for m in ms), "status": status, "nodes": nn, "secs": round(time.time() - t0, 1),
           "label": "DISCOVERY (float B&B, producer code)"}
    with open(out, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(rec, flush=True)
