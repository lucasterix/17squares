"""o20_scan45.py -- DISCOVERY: point tests of R14X+ near 45 degrees (m in {0.39, 0.40, 0.41, 20711/50000,
41421/100000}) for a pair job.  Same output format as o20_scan.py."""
import json
import math
import sys
import time
from fractions import Fraction as F
import c14x_tile as TT
import o20_bnb

job, cells, signs, out = sys.argv[1], sys.argv[2].split(","), [int(x) for x in sys.argv[3].split(",")], sys.argv[4]
TT.COUPLED = True
st = TT.load_structures()[20]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
ms = [F(39, 100), F(40, 100), F(41, 100), F(20711, 50000), F(41421, 100000)]
for i, a in enumerate(ms):
    for j, b in enumerate(ms):
        if signs[0] == signs[1] and j < i:
            continue
        t0 = time.time()
        status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(a, a, signs[0]), (b, b, signs[1])], max_nodes=8000,
                                              zw=F(1, 16), want_point=True, deadline=time.time() + 150)
        rec = {"job": job, "m": [str(a), str(b)], "t_deg": [round(math.degrees(2 * math.atan(float(x))), 3) for x in (a, b)],
               "status": status, "nodes": nn, "secs": round(time.time() - t0, 1)}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(rec, flush=True)
