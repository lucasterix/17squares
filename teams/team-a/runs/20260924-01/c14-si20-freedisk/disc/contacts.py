"""DISCOVERY: optimise the free radius from a cross start with given T tilts, then list active contacts."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
rng = random.Random(int(sys.argv[1]))
a, b = (float(x) for x in sys.argv[2].split(','))
Q = M.cross_start(math.radians(a), math.radians(b), rng)
M.descend(Q, [2.34, 2.34], 0.0, iters=800)
c0, P = M.best_spot(Q, 80)
bq, r = M.run(Q, P, max(c0, 0.05), rng, None)
Qb, Pb, rb = bq
names = ["A%d%d" % c for c in M.CELLS] + ["T1", "T2"]
print("r = %.4f  p = (%.4f, %.4f)" % (rb, Pb[0], Pb[1]))
for i, q in enumerate(Qb):
    print("  %s centre (%.4f, %.4f) tilt %.3f deg  dist to p %.4f" % (names[i], q[0], q[1], math.degrees(q[2]), M.sq_dist(Pb[0], Pb[1], *q)))
print("near contacts (SAT gap < 0.01):")
for i in range(16):
    for j in range(i + 1, 16):
        (x1, y1, t1), (x2, y2, t2) = Qb[i], Qb[j]
        best = -1e9
        for th in (t1, t2):
            c, sn = math.cos(th), math.sin(th)
            for nx, ny in ((c, sn), (-sn, c)):
                h1 = 0.5*(abs(nx*math.cos(t1)+ny*math.sin(t1)) + abs(-nx*math.sin(t1)+ny*math.cos(t1)))
                h2 = 0.5*(abs(nx*math.cos(t2)+ny*math.sin(t2)) + abs(-nx*math.sin(t2)+ny*math.cos(t2)))
                best = max(best, abs(nx*(x2-x1)+ny*(y2-y1)) - h1 - h2)
        if best < 0.01:
            print("   %s-%s gap %.4f" % (names[i], names[j], best))
