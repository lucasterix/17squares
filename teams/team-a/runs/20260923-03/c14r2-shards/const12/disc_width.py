"""disc_width.py (NEW; DISCOVERY): certification status of square boxes of decreasing width around
a point tilt.  usage: python3 disc_width.py coupled REGS SIGNS deg1,deg2[,deg3]"""
import sys, math, time
from fractions import Fraction as F
import c14x_tile as TT
TT.COUPLED = sys.argv[1] == "1"
regs = [(int(r[0]), r[1], int(r[2]), r[3]) for r in sys.argv[2].split("-")]
sg = [1 if c == "p" else -1 for c in sys.argv[3]]
c = [F(math.tan(math.radians(float(t)) / 2)).limit_denominator(10**7) for t in sys.argv[4].split(",")]
st = TT.load_structures()[12]
for k in range(8, 20):
    w = F(1, 2 ** k)
    box = [(x - w / 2, min(x + w / 2, F(41422, 100000)), sg[i]) for i, x in enumerate(c)]
    t = time.time(); s, tr, nn = TT.solve_box(st, regs, box, 100000, 1)
    print(f"width 2^-{k} = {float(w):.2e}", s, nn, round(time.time() - t, 1), flush=True)
    if s == "cert":
        break
