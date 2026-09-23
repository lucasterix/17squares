"""disc_triple.py (DISCOVERY ONLY, floats): centre-feasibility of a triple job over its F-domain
initial boxes, for every sign triple.  usage: disc_triple.py SI C1 C2 C3 [--coupled]"""
import itertools, math, sys, os, time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c14x_run as R, c14x_tile as TT
si = int(sys.argv[1]); TT.COUPLED = "--coupled" in sys.argv
st = TT.load_patterns()[si]
cells = {R.reg_code(c): c for c in R.elabeled_regions(st)}
rs = [cells[x] for x in sys.argv[2:5]]
deg = lambda m: 2 * math.degrees(math.atan(float(F(m))))
for sg in itertools.product((1, -1), repeat=3):
    t0 = time.time()
    fl = [R.fleaves("m", si, rs[q], sg[q]) for q in range(3)]
    boxes = list(itertools.product(*fl)); feas = []
    for p in boxes:
        box = [(F(x[0]), F(x[1])) for x in p]
        if TT.center_feasible(st, rs, list(sg), box, 3000):
            feas.append([(round(deg(x[0]), 2), round(deg(x[1]), 2)) for x in box])
    print("".join("p" if g > 0 else "m" for g in sg), "boxes", len(boxes), "feasible", len(feas), feas[:2], round(time.time() - t0, 1), "s", flush=True)
