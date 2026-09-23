"""disc_aniso.py (NEW; DISCOVERY): which tilt dimension must be narrow for certification.
usage: python3 disc_aniso.py coupled REGS SIGNS 'deg,deg;deg,deg;...' 'k0,k1;k0,k1;...'"""
import sys, math
from fractions import Fraction as F
import c14x_tile as TT
TT.COUPLED = sys.argv[1] == "1"
regs = [(int(r[0]), r[1], int(r[2]), r[3]) for r in sys.argv[2].split("-")]
sg = [1 if c == "p" else -1 for c in sys.argv[3]]
st = TT.load_structures()[12]
for p in sys.argv[4].split(";"):
    c = [F(math.tan(math.radians(float(t)) / 2)).limit_denominator(10**7) for t in p.split(",")]
    out = []
    for ks in sys.argv[5].split(";"):
        w = [F(1, 2 ** int(k)) for k in ks.split(",")]
        box = [(max(c[i] - w[i] / 2, F(1, 128)), min(c[i] + w[i] / 2, F(41422, 100000)), sg[i]) for i in range(len(c))]
        s, tr, nn = TT.solve_box(st, regs, box, 100000, 1)
        out.append(f"{ks}:{s[0]}{nn}")
    print(p, " ".join(out), flush=True)
