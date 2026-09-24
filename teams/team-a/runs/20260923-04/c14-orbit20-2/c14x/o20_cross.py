"""o20_cross.py -- DISCOVERY (c14-orbit20): re-test the shard's float-feasible cross-pair points of
orbit 20 (disc_cross_20.jsonl, original coupled relaxation) under the strengthened relaxation R14X+.
For each (pair, signs) entry, takes the first listed feasible point (and optionally the middle one)
and runs bnb2 at the point tilts (want_point).  Output: status cert / feasible / open per point."""
import json
import sys
import time
from fractions import Fraction as F
import c14x_tile as TT
import o20_bnb

inp, out = sys.argv[1], sys.argv[2]
only_signs = sys.argv[3] if len(sys.argv) > 3 else None
npts = int(sys.argv[4]) if len(sys.argv) > 4 else 1
cap = float(sys.argv[5]) if len(sys.argv) > 5 else 60
TT.COUPLED = True
st = TT.load_structures()[20]
done = set()
try:
    for l in open(out):
        r = json.loads(l)
        done.add((json.dumps(r["pair"]), json.dumps(r["signs"]), json.dumps(r["m"])))
except FileNotFoundError:
    pass
for l in open(inp):
    e = json.loads(l)
    if only_signs and "".join("p" if g > 0 else "m" for g in e["signs"]) != only_signs:
        continue
    pts = e["feasible_points"]
    if not pts:
        continue
    pick = [pts[0]] + ([pts[len(pts) // 2]] if npts > 1 and len(pts) > 1 else [])
    regs = [tuple(r) for r in e["pair"]]
    for p in pick:
        key = (json.dumps(e["pair"]), json.dumps(e["signs"]), json.dumps(p))
        if key in done:
            continue
        ms = [F(x) for x in p]
        t0 = time.time()
        status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(m, m, g) for m, g in zip(ms, e["signs"])], max_nodes=6000,
                                              zw=F(1, 16), want_point=True, deadline=time.time() + cap)
        rec = {"pair": e["pair"], "signs": e["signs"], "m": p, "status": status, "nodes": nn, "secs": round(time.time() - t0, 1)}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(rec, flush=True)
