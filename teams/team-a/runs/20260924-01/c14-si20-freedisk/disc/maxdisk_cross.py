"""DISCOVERY ONLY: max free disk from cross-like starts with prescribed T tilts (degrees)."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
rng = random.Random(int(sys.argv[1]))
for spec in sys.argv[2:]:
    a, b = (float(x) for x in spec.split(','))
    Q = M.cross_start(math.radians(a), math.radians(b), rng)
    c0, P = M.best_spot(Q, 80)
    # first remove overlaps at r = 0
    M.descend(Q, P, 0.0, iters=800)
    c0, P = M.best_spot(Q, 80)
    bq, r = M.run(Q, P, max(c0, 0.05), rng, None)
    if bq:
        Qb, Pb, rb = bq
        print("tilts", spec, "max r %.4f at p=(%.3f,%.3f) T tilts %s" % (rb, Pb[0], Pb[1], [round(math.degrees(q[2]), 2) for q in Qb[14:]]), flush=True)
    else:
        print("tilts", spec, "no feasible", flush=True)
