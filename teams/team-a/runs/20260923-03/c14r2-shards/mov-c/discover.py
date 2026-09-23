"""discover.py -- DISCOVERY ONLY (floats inside the producer's LP; nothing here is evidence).

For each structure si in the list and each pair of open cells (a, b) and sign pair,
test the producer's centre-feasibility routine (c14x_tile.center_feasible, the same
test the tiler uses to flag 'F') at the centre of every product of F-domain boxes
(the open leaves of the verified single jobs).  Reports, per pair, how many sign
cases have an LP-feasible centre point.  An 'F' is a float statement about the
decoupled linearised relaxation at one point tilt; it is NOT a witness.

usage: python3 discover.py 182,185 > logs/discover.txt
"""
import itertools
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT                      # noqa: E402
import c14x_run as R                        # noqa: E402
from fractions import Fraction as F         # noqa: E402

sis = [int(x) for x in sys.argv[1].split(",")]
TT.COUPLED = "--coupled" in sys.argv
sts = TT.load_patterns()
ss = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", "msingles_summary.json")))}
out = {}
for si in sis:
    st = sts[si]
    cells = R.elabeled_regions(st)
    fd = {}
    for c in cells:
        for g in (1, -1):
            r = ss[R.job_name("msingles", si, (c,), (g,))]
            fd[(c, g)] = [b[0] for b in r["open"]]
    live = [c for c in cells if fd[(c, 1)] or fd[(c, -1)]]
    print("si", si, "live cells", [R.reg_code(c) for c in live], flush=True)
    for a, b in itertools.combinations_with_replacement(live, 2):
        res = []
        t0 = time.time()
        for ga, gb in itertools.product((1, -1), repeat=2):
            if not fd[(a, ga)] or not fd[(b, gb)]:
                res.append("-")
                continue
            nf = 0
            ntot = 0
            for ba, bb in itertools.product(fd[(a, ga)], fd[(b, gb)]):
                ntot += 1
                box = [(F(ba[0]), F(ba[1])), (F(bb[0]), F(bb[1]))]
                if TT.center_feasible(st, [a, b], [ga, gb], box, 3000):
                    nf += 1
            res.append(f"{nf}/{ntot}")
        key = f"{si} {R.reg_code(a)}-{R.reg_code(b)}"
        out[key] = res
        print(key, " ".join(res), round(time.time() - t0, 1), "s", flush=True)
json.dump(out, open(os.path.join(HERE, "logs", "discover_" + "_".join(map(str, sis)) + ("_c" if TT.COUPLED else "") + ".json"), "w"))
