"""DISCOVERY ONLY (floats): maximise the free radius with the disk near the LEFT junction (A01, A02, A12, T1)
from hand-built starts (A01/A02 pushed to the left wall and apart, A12 up-right, T1 tilted in the lower right of its
hole, T2 at the far right of hole (2,2)).  Prints the best radius and the configuration."""
import math, random, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
V = M.V; g = M.gam

def start(t1deg, t2deg, rng, jit=0.005):
    pos = {}
    # columns 0 and 3 at the walls; rows 0 and 3 at the walls
    for (k, l) in M.CELLS:
        x = [0.5, 1.5, 2.5 + g, 3.5 + g][k]
        y = [0.5, 1.5, 2.5 + g, 3.5 + g][l]
        pos[(k, l)] = [x, y]
    # column 0: gap between rows 1 and 2
    pos[(0, 0)] = [0.5, 0.5]; pos[(0, 1)] = [0.5, 1.5]; pos[(0, 2)] = [0.5, 2.5 + g]; pos[(0, 3)] = [0.5, 3.5 + g]
    # A12 up and right, A13 above it
    pos[(1, 2)] = [2.17, 3.17]; pos[(1, 3)] = [1.9, 4.1756]
    # row 2: T2 right of A12, A32 at the wall
    pos[(3, 2)] = [4.1756, 3.0]
    Q = [[pos[c][0] + rng.uniform(-jit, jit), pos[c][1] + rng.uniform(-jit, jit), 0.0] for c in M.CELLS]
    Q.append([2.1, 1.55, math.radians(t1deg)])
    Q.append([3.17, 2.95, math.radians(t2deg)])
    return Q

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    best = None
    for spec in sys.argv[2:]:
        a, b = (float(v) for v in spec.split(","))
        for trial in range(2):
            Q = start(a, b, rng)
            M.descend(Q, [1.43, 2.24], 0.0, iters=1200)
            c0, P = M.best_spot(Q, 90)
            bq, r = M.run(Q, P, max(c0, 0.05), rng, None)
            if bq:
                Qb, Pb, rb = bq
                print(spec, "trial", trial, "max r %.4f at p=(%.3f,%.3f) T tilts %s" % (rb, Pb[0], Pb[1], [round(math.degrees(q[2]), 2) for q in Qb[14:]]), flush=True)
                if best is None or rb > best[2]:
                    best = (Qb, Pb, rb)
    if best:
        json.dump({"Q": best[0], "P": best[1], "r": best[2]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "junction_best.json"), "w"))
