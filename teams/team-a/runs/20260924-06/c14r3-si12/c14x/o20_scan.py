"""o20_scan.py -- DISCOVERY (c14-orbit20): point tests of the strengthened relaxation on a grid of
tilt pairs for a pair job.  For each grid point m = MMIN + (k+1/2)(MMAX-MMIN)/G: bnb2 at the point
tilt box with want_point (stop at the first LP-feasible leaf satisfying every disjunction), node cap
and wall-clock cap.  Output one JSON line per point: status cert / feasible / open.  A 'cert' here is
a real certificate for the point (not saved); 'feasible' means the linearised relaxation has a point
there (at point tilts the rows are exact, so this is a float witness of R14X+)."""
import json
import sys
import time
from fractions import Fraction as F
import c14x_tile as TT
import o20_bnb
from c14x_geom import MMAX, MMIN

job, si, cells, signs, G, out = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","), [int(x) for x in sys.argv[4].split(",")], int(sys.argv[5]), sys.argv[6]
maxn = int(sys.argv[7]) if len(sys.argv) > 7 else 4000
cap = float(sys.argv[8]) if len(sys.argv) > 8 else 90
sym = signs[0] == signs[1] and cells[0] == cells[1]
TT.COUPLED = True
st = TT.load_structures()[si]
regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in cells]
ms = [MMIN + (k + F(1, 2)) * (MMAX - MMIN) / G for k in range(G)]
done = set()
try:
    for l in open(out):
        r = json.loads(l)
        done.add(tuple(r["m"]))
except FileNotFoundError:
    pass
for i, a in enumerate(ms):
    for j, b in enumerate(ms):
        if sym and j < i:
            continue
        key = (str(a), str(b))
        if key in done:
            continue
        t0 = time.time()
        status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(a, a, signs[0]), (b, b, signs[1])], max_nodes=maxn,
                                              zw=F(1, 16), want_point=True, deadline=time.time() + cap)
        rec = {"job": job, "m": list(key), "t_deg": [round(float(2 * __import__("math").atan(float(x))) * 57.29577951, 2) for x in (a, b)],
               "status": status, "nodes": nn, "secs": round(time.time() - t0, 1)}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(rec, flush=True)
