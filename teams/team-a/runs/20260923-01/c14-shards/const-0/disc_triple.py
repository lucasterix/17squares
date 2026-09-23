"""disc_triple.py -- FLOAT DISCOVERY ONLY (not evidence): coupled-mode LP feasibility of
triples of T squares in si 20 at point tilts (c14x_tile.solve_box, stop_at_feasible).
Writes JSON lines; stops a triple at its first feasible point.
Usage: python3 disc_triple.py OUT CODES SIGNS [maxnodes]   e.g. 0101-0202-0102 ppp"""
import itertools, json, os, sys, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as R
import c14x_tile as TT
TT.COUPLED = True
si = 20
st = TT.load_structures()[si]
out, codes, sgs = sys.argv[1], sys.argv[2].split("-"), [1 if c == "p" else -1 for c in sys.argv[3]]
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
regs = {R.reg_code(r): r for r in R.labeled_regions(st)}
rs = [regs[c] for c in codes]
def pts(reg, sg):
    fl = R.fleaves("", si, reg, sg)
    if len(fl) >= 8:
        return [F(1, 64), F(1, 4), F(7, 20), F(41, 100)]
    ms = set()
    for a, b in fl:
        ms.add((F(a) + F(b)) / 2); ms.add(F(b))
    return sorted(ms)
P = [pts(r, g) for r, g in zip(rs, sgs)]
t0 = time.time(); res = []
for combo in itertools.product(*P):
    try:
        s_, tr, nn = TT.solve_box(st, rs, [(m, m, g) for m, g in zip(combo, sgs)], mx, 0, stop_at_feasible=True)
    except RuntimeError as e:
        s_, nn = "lp-error", 0
    res.append([[str(m) for m in combo], s_, nn])
    if s_ == "feasible":
        break
with open(out, "a") as fh:
    fh.write(json.dumps({"codes": codes, "signs": sgs, "results": res, "secs": round(time.time() - t0, 1)}) + "\n")
print(codes, sgs, [(r[0], r[1]) for r in res if r[1] != "cert"][:3], "tested", len(res), round(time.time() - t0, 1), "s", flush=True)
