"""disc_grid.py (NEW; FLOAT DISCOVERY ONLY): LP relaxation on a grid of point tilts (degrees).
usage: python3 disc_grid.py coupled(0/1) REGS SIGNS d1lo:d1hi:n1 d2lo:d2hi:n2 [...] """
import sys, math, itertools, time
from fractions import Fraction as F
import c14x_tile as TT
TT.COUPLED = sys.argv[1] == "1"
regs = [(int(r[0]), r[1], int(r[2]), r[3]) for r in sys.argv[2].split("-")]
sg = [1 if c == "p" else -1 for c in sys.argv[3]]
axes = []
for a in sys.argv[4:4 + len(regs)]:
    lo, hi, n = a.split(":"); lo, hi, n = float(lo), float(hi), int(n)
    axes.append([lo + (hi - lo) * k / max(n - 1, 1) for k in range(n)])
st = TT.load_structures()[12]
for pt in itertools.product(*axes):
    ms = [F(math.tan(math.radians(t) / 2)).limit_denominator(10**7) for t in pt]
    t0 = time.time()
    status, tree, nn = TT.solve_box(st, regs, [(m, m, sg[i]) for i, m in enumerate(ms)], 60000, 0, stop_at_feasible=True)
    print([round(t, 2) for t in pt], status, nn, round(time.time() - t0, 1), flush=True)
