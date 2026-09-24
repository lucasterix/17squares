"""disc_stuck.py (run 04, NEW; FLOAT DISCOVERY ONLY, not evidence): LP relaxation at the CENTRE point tilt of a sample
of the depth-exhausted open boxes of a job (producer solve_box at a point box, stop_at_feasible, node cap).
usage: python3 disc_stuck.py JOBNAME K [NODES]   -> prints feasible centres (m values) and a status count"""
import json, sys, time
from fractions import Fraction as F
import c14x_tile as TT
name, K = sys.argv[1], int(sys.argv[2])
nodes = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
lvl = name.split("_")[0]
r = {x["job"]: x for x in json.load(open(f"certs/{lvl}_summary.json"))}[name]
TT.COUPLED = lvl.startswith("c")
regs = [tuple(x) for x in r["regions"]]; sg = r["signs"]; N = len(regs)
st = TT.load_structures()[12]
ob = [b for b in r["open"] if not isinstance(b[-1], str)]
step = max(1, len(ob) // K)
cnt = {}
t0 = time.time()
for b in ob[::step][:K]:
    mids = [(F(x[0]) + F(x[1])) / 2 for x in b[:N]]
    s, tr, nn = TT.solve_box(st, regs, [(m, m, sg[i]) for i, m in enumerate(mids)], nodes, 0, stop_at_feasible=True)
    cnt[s] = cnt.get(s, 0) + 1
    if s != "cert":
        print(s, nn, [str(m) for m in mids], [round(float(m), 6) for m in mids], flush=True)
print(name, cnt, round(time.time() - t0, 1), "s", flush=True)
