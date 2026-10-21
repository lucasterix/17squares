"""disc_point.py (NEW; FLOAT DISCOVERY ONLY): LP relaxation at a point tilt, decoupled or coupled.
usage: python3 disc_point.py coupled(0/1) REGS SIGNS m1,m2,.. [nodes]
REGS like 0102-0102 ; SIGNS like mm ; m as fractions or floats."""
import sys, time
from fractions import Fraction as F
import c14x_tile as TT
TT.COUPLED = sys.argv[1] == "1"
regs = [(int(r[0]), r[1], int(r[2]), r[3]) for r in sys.argv[2].split("-")]
sg = [1 if c == "p" else -1 for c in sys.argv[3]]
ms = [F(x).limit_denominator(10**9) for x in sys.argv[4].split(",")]
nodes = int(sys.argv[5]) if len(sys.argv) > 5 else 20000
st = TT.load_structures()[12]
t0 = time.time()
status, tree, nn = TT.solve_box(st, regs, [(m, m, sg[i]) for i, m in enumerate(ms)], nodes, 0, stop_at_feasible=True)
print(status, nn, round(time.time() - t0, 1), "s")
