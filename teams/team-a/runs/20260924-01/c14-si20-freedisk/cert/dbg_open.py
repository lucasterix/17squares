import sys, math
import fd_bnb as B, fd_core as C
from fractions import Fraction as F
P = (F(sys.argv[1]), F(sys.argv[2])); rho = F(sys.argv[3])
m1, m2, s1, s2 = sys.argv[4].split(",")
T = (C.Tilt(F(m1), F(m1), int(s1)), C.Tilt(F(m2), F(m2), int(s2)))
g = B.Gen(P, rho, T, {"aa"}, max_nodes=5000)
state = {}
old_solve = B.Gen.solve
def solve(self, box, frows):
    r = old_solve(self, box, frows)
    if r[0] == "feas":
        state["v"] = r[1]; state["rows"] = [fr[2][2] for fr in frows]
    return r
B.Gen.solve = solve
try:
    g.run(); print("CERT")
except ValueError as e:
    print("OPEN", e)
    v = dict(zip(g.vars, state["v"]))
    for k in sorted(v): print("  %s = %.4f" % (k, v[k]))
    print("chosen rows:", [r for r in state["rows"] if not r.startswith("ch:")])
    # actual geometry check: squares axis-parallel at cores, T's with point tilts
    sq = []
    for c in C.CELLS:
        k = C.key(*c); sq.append(("A" + k, v["X" + k], v["Y" + k], 0.0))
    for i in (1, 2):
        t = 2*math.atan(float(T[i-1].m0)) * T[i-1].sg
        sq.append(("T%d" % i, v["x%d" % i], v["y%d" % i], t))
    def sqd(px, py, cx, cy, th):
        c, s = math.cos(th), math.sin(th); dx, dy = px - cx, py - cy
        u = c*dx + s*dy; w = -s*dx + c*dy
        return math.hypot(max(abs(u) - .5, 0), max(abs(w) - .5, 0))
    print("disk dists:", sorted((round(sqd(float(P[0]), float(P[1]), *q[1:]), 4), q[0]) for q in sq)[:6])
    def gap(a, b):
        (x1, y1, t1), (x2, y2, t2) = a, b
        best = -9
        for th in (t1, t2):
            c, s = math.cos(th), math.sin(th)
            for nx, ny in ((c, s), (-s, c)):
                h1 = .5*(abs(nx*math.cos(t1)+ny*math.sin(t1)) + abs(-nx*math.sin(t1)+ny*math.cos(t1)))
                h2 = .5*(abs(nx*math.cos(t2)+ny*math.sin(t2)) + abs(-nx*math.sin(t2)+ny*math.cos(t2)))
                best = max(best, abs(nx*(x2-x1) + ny*(y2-y1)) - h1 - h2)
        return best
    bad = []
    for i in range(16):
        for j in range(i+1, 16):
            gg = gap(sq[i][1:], sq[j][1:])
            if gg < -1e-6: bad.append((round(gg, 4), sq[i][0], sq[j][0]))
    print("overlaps of actual squares at this point:", sorted(bad)[:12])
