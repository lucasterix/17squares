"""disc_triples.py -- DISCOVERY ONLY (floats; nothing here is evidence).
For each open 3-multiset of structure si (from a verify.json closure) and each sign triple,
test the linearised relaxation at the centre tilt of the F-domain initial boxes
(c14x_tile.center_feasible), decoupled or coupled; stops at the first feasible centre.
Usage: disc_triples.py SI {decoupled|coupled} VERIFY_JSON OUT"""
import itertools, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction as F
import c14x_run as RUN
import c14x_tile as TT
si = int(sys.argv[1]); TT.COUPLED = sys.argv[2] == "coupled"
vj = json.load(open(sys.argv[3])); out = sys.argv[4]
st = TT.load_patterns()[si]
S = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs/msingles_summary.json")))}
def fl(c, g):
    return [b[0] for b in S[RUN.job_name("msingles", si, (c,), (g,))]["open"]]
oms = [tuple(tuple(r) for r in ms) for c in vj["closure_moving"] if c["si"] == si for ms in c["open_multisets"]]
# order: multisets with fewer F-domain boxes first (cheap), repeated cells last
def nboxes(ms):
    n = 1
    for c in ms:
        n *= max(len(fl(c, 1)), len(fl(c, -1)), 1)
    return (len(set(ms)) < 3, n)
oms.sort(key=nboxes)
if os.environ.get("DISC_SKIP_REPEATED"):
    oms = [ms for ms in oms if len(set(ms)) == 3]
done = set()
if os.path.exists(out):
    for l in open(out):
        d = json.loads(l); done.add((tuple(tuple(c) for c in d["cells"]), tuple(d["signs"])))
for ms in oms:
    for sg in itertools.product((1, -1), repeat=3):
        if (ms, sg) in done:
            continue
        fls = [fl(ms[q], sg[q]) for q in range(3)]
        if any(not f for f in fls):
            continue
        t0 = time.time(); tot = 0; feas = None
        for bs in itertools.product(*fls):
            box = [(F(b[0]), F(b[1])) for b in bs]
            tot += 1
            if TT.center_feasible(st, list(ms), list(sg), box, 3000):
                feas = [[str(b[0]), str(b[1])] for b in box]; break
        rec = {"si": si, "cells": [list(c) for c in ms], "signs": list(sg), "tested": tot,
               "of": len(list(itertools.product(*fls))), "feasible_box": feas, "secs": round(time.time() - t0, 1)}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(RUN.job_name("mtriples", si, ms, sg), "FEAS" if feas else "none", tot, rec["secs"], "s", flush=True)
