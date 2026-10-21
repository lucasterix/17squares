"""split_exp.py -- discovery/timing experiment (not evidence): tile ONE initial box of a
pair job with a given split-weight vector and report boxes, leaves, open, seconds."""
import json, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT
si = int(sys.argv[1]); regs = json.loads(sys.argv[2]); signs = json.loads(sys.argv[3])
box = json.loads(sys.argv[4]); w = sys.argv[5]; secs = float(sys.argv[6])
TT.SPLIT_W = None if w == "none" else [F(x) for x in w.split(",")]
TT.ABORT_FEASIBLE = True
TT.COUPLED = len(sys.argv) > 7 and sys.argv[7] == "coupled"
TT.DEADLINE = time.time() + secs
st = TT.load_structures()[si]
t0 = time.time()
certs, opens = TT.tile(st, [tuple(r) for r in regs], signs, depth=14, max_nodes=20000, init_boxes=[box])
def nl(t):
    if "f" in t or "e" in t: return 1
    if "z" in t: return nl(t["lo"]) + nl(t["hi"])
    return sum(nl(c) for c in t["c"].values())
print("w", w, "coupled", TT.COUPLED, "boxes", len(certs), "leaves", sum(nl(t) for b, t in certs), "open", len(opens),
      sorted(set(str(o[-1]) for o in opens if isinstance(o[-1], str))), round(time.time() - t0, 1), "s", flush=True)
