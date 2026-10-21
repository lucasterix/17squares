"""disc_where.py (DISCOVERY ONLY, floats): list the F-domain initial boxes (in degrees) of a
pair job whose centre tilt is LP-feasible.  usage: disc_where.py SI CELL1 CELL2 SIGNS [--coupled]"""
import itertools, json, math, sys, os
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c14x_run as R, c14x_tile as TT
si = int(sys.argv[1]); TT.COUPLED = "--coupled" in sys.argv
st = TT.load_patterns()[si]
cells = {R.reg_code(c): c for c in R.elabeled_regions(st)}
a, b = cells[sys.argv[2]], cells[sys.argv[3]]
sg = [1 if ch == "p" else -1 for ch in sys.argv[4]]
deg = lambda m: 2 * math.degrees(math.atan(float(F(m))))
fa = R.fleaves("m", si, a, sg[0]); fb = R.fleaves("m", si, b, sg[1])
for p in itertools.product(fa, fb):
    box = [(F(x[0]), F(x[1])) for x in p]
    if TT.center_feasible(st, [a, b], sg, box, 3000):
        print("feasible centre:", [(round(deg(x[0]), 2), round(deg(x[1]), 2)) for x in box])
