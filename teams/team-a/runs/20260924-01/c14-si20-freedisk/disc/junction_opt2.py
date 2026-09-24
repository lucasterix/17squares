"""DISCOVERY ONLY (floats): hand-built 'left junction' configuration.  Column 0: A00 (0.5,0.5), A01 low, gap, A02,
A03 at the top wall; A12 pushed right/up against T2 (near axis, far right of hole (2,2)) and A32 at the wall;
T1 tilted ~45 deg in the lower right of hole (1,1), poking into the row-0 gap between A10 and A20.
Free disk near (1.43, 2.24).  Then local maximisation of the free radius."""
import math, random, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
V = M.V

def build(t1deg, t2deg, y02, rng, jit=0.002):
    pos = {(0, 0): (0.5, 0.5), (0, 1): (0.5, 1.4925), (0, 2): (0.5, y02), (0, 3): (0.5, 4.1756),
           (1, 0): (1.4925, 0.5), (1, 2): (2.17, 3.17), (1, 3): (2.0, 4.1756),
           (2, 0): (3.1756, 0.5), (2, 1): (3.1756, 2.165), (2, 3): (3.12, 4.1756),
           (3, 0): (4.1756, 0.5), (3, 1): (4.1756, 1.55), (3, 2): (4.1756, 3.17), (3, 3): (4.1756, 4.1756)}
    Q = [[pos[c][0] + rng.uniform(-jit, jit), pos[c][1] + rng.uniform(-jit, jit), 0.0] for c in M.CELLS]
    Q.append([2.16, 1.5, math.radians(t1deg)])
    Q.append([3.17, 3.17, math.radians(t2deg)])
    return Q

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    for spec in sys.argv[2:]:
        a, b, y02 = (float(v) for v in spec.split(","))
        Q = build(a, b, y02, rng)
        pen0 = M.total(Q, [1.43, 2.24], 0.0)
        M.descend(Q, [1.43, 2.24], 0.0, iters=1500)
        c0, P = M.best_spot(Q, 120)
        print(spec, "start overlap-penalty %.2e, after repair clearance %.4f at (%.3f,%.3f)" % (pen0, c0, P[0], P[1]), flush=True)
        bq, r = M.run(Q, P, max(c0, 0.05), rng, None)
        if bq:
            Qb, Pb, rb = bq
            print(spec, "max r %.4f at p=(%.3f,%.3f) T tilts %s" % (rb, Pb[0], Pb[1], [round(math.degrees(q[2]), 2) for q in Qb[14:]]), flush=True)
            json.dump({"Q": Qb, "P": Pb, "r": rb}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "junction2_%s.json" % spec.replace(",", "_")), "w"))
