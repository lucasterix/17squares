import sys, math
import fd_bnb as B, fd_core as C
from fractions import Fraction as F
P = (F(sys.argv[1]), F(sys.argv[2])); rho = F(sys.argv[3]); m = F(sys.argv[4]); sg = int(sys.argv[5]); i = int(sys.argv[6])
cells = [tuple(int(ch) for ch in c) for c in sys.argv[7].split(",")]
g = B.Gen(P, rho, {i: C.Tilt(m, m, sg)}, {"aa"}, max_nodes=5000, cells=cells, ts=(i,))
st = {}
old = B.Gen.lp
def lp(self, box, rows):
    r = old(self, box, rows); st['r'] = r; st['rows'] = rows; st['box'] = box; return r
B.Gen.lp = lp
try:
    g.run(); print("CERT", g.nodes)
except ValueError as e:
    print("OPEN", e)
    v = dict(zip(g.vars, st['r'][1]))
    print({k: round(x, 4) for k, x in v.items()})
    print([r[2] for r in st['rows'] if not r[2].startswith('ch:')])
    t = 2*math.atan(float(m))*sg
    sq = [("A"+C.key(*c), v["X"+C.key(*c)], v["Y"+C.key(*c)], 0.0) for c in cells] + [("T%d" % i, v["x%d" % i], v["y%d" % i], t)]
    def sqd(px, py, cx, cy, th):
        c, s = math.cos(th), math.sin(th); dx, dy = px-cx, py-cy
        u = c*dx+s*dy; w = -s*dx+c*dy
        return math.hypot(max(abs(u)-.5, 0), max(abs(w)-.5, 0))
    print("dists", sorted((round(sqd(float(P[0]), float(P[1]), *q[1:]), 4), q[0]) for q in sq))
