"""discover3.py -- DISCOVERY ONLY (floats; nothing here is evidence).
Centre-feasibility (c14x_tile.center_feasible) of triples of cells at the centres of all
products of F-domain boxes, per sign triple.  usage: python3 discover3.py si A-B-C[,..] [--coupled]"""
import itertools, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c14x_tile as TT
import c14x_run as R
from fractions import Fraction as F
si = int(sys.argv[1]); TT.COUPLED = "--coupled" in sys.argv
st = TT.load_patterns()[si]
ss = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs", "msingles_summary.json")))}
def parse(c): return (int(c[0]), c[1:4], int(c[4]), c[5:8])
for tri in sys.argv[2].split(","):
    cs = [parse(c) for c in tri.split("-")]
    res = []; t0 = time.time()
    for sg in itertools.product((1, -1), repeat=3):
        fl = [[b[0] for b in ss[R.job_name("msingles", si, (c,), (g,))]["open"]] for c, g in zip(cs, sg)]
        if any(not f for f in fl): res.append("-"); continue
        nf = nt = 0
        for bs in itertools.product(*fl):
            nt += 1
            if TT.center_feasible(st, cs, list(sg), [(F(b[0]), F(b[1])) for b in bs], 3000): nf += 1
        res.append(f"{nf}/{nt}")
    print(si, tri, " ".join(res), round(time.time() - t0, 1), "s", "coupled" if TT.COUPLED else "", flush=True)
