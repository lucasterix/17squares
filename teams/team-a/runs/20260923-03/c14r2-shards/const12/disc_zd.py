"""disc_zd.py (NEW; DISCOVERY): certification of a square tilt box of width 2^-k around a point
for several spatial-split depths (zdepth_max of the producer's bnb).
usage: python3 disc_zd.py coupled REGS SIGNS deg,deg k zd1,zd2,... [nodes]"""
import sys, math, time
from fractions import Fraction as F
import c14x_tile as TT
TT.COUPLED = sys.argv[1] == "1"
regs = [(int(r[0]), r[1], int(r[2]), r[3]) for r in sys.argv[2].split("-")]
sg = [1 if c == "p" else -1 for c in sys.argv[3]]
c = [F(math.tan(math.radians(float(t)) / 2)).limit_denominator(10**7) for t in sys.argv[4].split(",")]
w = F(1, 2 ** int(sys.argv[5]))
nodes = int(sys.argv[7]) if len(sys.argv) > 7 else 20000
st = TT.load_structures()[12]
box = [(max(x - w / 2, F(1, 128)), min(x + w / 2, F(41422, 100000)), sg[i]) for i, x in enumerate(c)]
for zd in [int(z) for z in sys.argv[6].split(",")]:
    t = time.time(); s, tr, nn = TT.solve_box(st, regs, box, nodes, zd)
    print(sys.argv[4], "k", sys.argv[5], "zdepth", zd, s, nn, round(time.time() - t, 1), flush=True)
