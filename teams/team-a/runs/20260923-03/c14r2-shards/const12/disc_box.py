"""disc_box.py (NEW; DISCOVERY): solve_box on open boxes of a job with a given node cap and zdepth.
usage: python3 disc_box.py LEVEL JOB K NODES ZDEPTH  (K = number of open boxes sampled)"""
import sys, json, time
from fractions import Fraction as F
import c14x_tile as TT
lvl, job, K, nodes, zd = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
s = {r["job"]: r for r in json.load(open(f"certs/{lvl}_summary.json"))}[job]
TT.COUPLED = lvl.startswith("c")
st = TT.load_structures()[s["si"]]
regs = [tuple(r) for r in s["regions"]]
ob = [b for b in s["open"] if not isinstance(b[-1], str)]
for b in ob[:: max(1, len(ob) // K)][:K]:
    box = [(F(x[0]), F(x[1]), s["signs"][i]) for i, x in enumerate(b)]
    t0 = time.time()
    status, tree, nn = TT.solve_box(st, regs, box, nodes, zd)
    print([[float(x[0]), float(x[1])] for x in box], status, nn, round(time.time() - t0, 1), flush=True)
