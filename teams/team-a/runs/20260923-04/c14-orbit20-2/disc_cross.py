"""disc_cross.py -- DISCOVERY ONLY (c14-orbit20-2): point scan of the cross-pair orbit representatives of
si 20 under the strengthened coupled relaxation R14X+ (wl + aa on the 11 diagonal pairs).  At each tilt
point the producer B&B (o20_bnb.bnb2, want_point) returns 'cert' (an exact certificate of infeasibility
at that point exists; not saved), 'feasible' (a B&B leaf whose float LP satisfies every disjunction) or
'open' (budget).  Nothing here is a certificate.  Output: out/disc_cross.jsonl (resumable).
Usage: python3 disc_cross.py [secs_per_point]"""
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("C14X_STRONG", "wl,aa")
os.environ.setdefault("C14X_AA_PAIRS", "01:10,01:12,02:13,03:12,10:21,12:21,12:23,20:31,21:30,21:32,23:32")
sys.path.insert(0, os.path.join(HERE, "c14x"))
import c14x_tile as TT   # noqa: E402
import o20_bnb           # noqa: E402

secs = float(sys.argv[1]) if len(sys.argv) > 1 else 60
TT.COUPLED = True
st = TT.load_structures()[20]
assert st["holes"] == [[1, 1], [2, 2]] or [tuple(h) for h in st["holes"]] == [(1, 1), (2, 2)]
orbits = json.load(open(os.path.join(HERE, "jobs_cross.json")))
MS = [F(1, 50), F(21, 100), F(2, 5)]
out = os.path.join(HERE, "out", "disc_cross.jsonl")
done = set()
if os.path.exists(out):
    for line in open(out):
        r = json.loads(line)
        done.add((r["job"], tuple(r["m"])))
for o in orbits:
    rep = o["rep"]
    regs = [(int(c[0]), c[1], int(c[2]), c[3]) for c in rep["cells"]]
    for m0 in MS:
        for m1 in MS:
            key = (rep["name"], (str(m0), str(m1)))
            if key in done:
                continue
            t0 = time.time()
            status, tree, nn, feas = o20_bnb.bnb2(st, regs, [(m0, m0, rep["signs"][0]), (m1, m1, rep["signs"][1])],
                                                  max_nodes=40000, zw=F(1, 16), want_point=True, deadline=time.time() + secs)
            rec = {"job": rep["name"], "m": [str(m0), str(m1)], "status": status, "nodes": nn, "secs": round(time.time() - t0, 1)}
            with open(out, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
            print(rec, flush=True)
