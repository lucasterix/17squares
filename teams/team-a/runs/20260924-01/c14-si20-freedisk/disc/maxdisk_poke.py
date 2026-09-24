"""DISCOVERY ONLY: max free disk from 'double-poke' starts (row/column slack placed next to the T squares so that
T1 can poke into the row-0 and column-0 gaps and T2 into the row-3 and column-3 gaps)."""
import math, random, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
V = M.V; g = M.gam

def poke_start(t1, t2, rng, jit=0.01, p1=True, p2=True):
    # column/row centres: slack after cell 0 for lines touching T1's pokes, after cell 2 for T2's
    lo = [0.5, 1.5 + g, 2.5 + g, 3.5 + g]      # slack after cell 0
    hi = [0.5, 1.5, 2.5, 3.5 + g]               # slack after cell 2
    Q = []
    for (k, l) in M.CELLS:
        if l == 0 and p1:
            x = lo[k]
        elif l == 3 and p2:
            x = hi[k]
        else:
            x = [0.5, 1.5, 2.5 + g, 3.5 + g][k]
        if k == 0 and p1:
            y = lo[l]
        elif k == 3 and p2:
            y = hi[l]
        else:
            y = [0.5, 1.5, 2.5 + g, 3.5 + g][l]
        Q.append([x + rng.uniform(-jit, jit), y + rng.uniform(-jit, jit), 0.0])
    Q.append([1.55, 1.55, t1]); Q.append([V - 1.55, V - 1.55, t2])
    return Q

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    for spec in sys.argv[2:]:
        a, b = (math.radians(float(v)) for v in spec.split(","))
        best = None
        for trial in range(3):
            Q = poke_start(a, b, rng)
            M.descend(Q, [2.3378, 2.3378], 0.0, iters=1000)
            c0, P = M.best_spot(Q, 80)
            bq, r = M.run(Q, P, max(c0, 0.05), rng, None)
            if bq and (best is None or bq[2] > best[2]):
                best = bq
        if best:
            Qb, Pb, rb = best
            print("tilts", spec, "max r %.4f at p=(%.3f,%.3f) T tilts %s" % (rb, Pb[0], Pb[1], [round(math.degrees(q[2]), 2) for q in Qb[14:]]), flush=True)
            json.dump({"Q": Qb, "P": Pb, "r": rb}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "poke_%s.json" % spec.replace(",", "_").replace("-", "m")), "w"))
        else:
            print("tilts", spec, "no feasible", flush=True)
