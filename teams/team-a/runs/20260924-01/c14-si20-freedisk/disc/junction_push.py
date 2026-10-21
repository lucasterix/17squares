"""DISCOVERY ONLY (floats): starting from the hand-built left-junction configuration, push the free radius r up in
small steps; after each step run a long penalty descent (squares AND disk centre free) and measure the true maximal
violation (overlap depth, constraint violations, disk intrusion).  Reports the largest r with max violation < tol."""
import math, random, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
import junction_opt2 as J

def clamp(Q):
    for i, q in enumerate(Q):
        if i < 14:
            q[2] = max(-1 / 64, min(1 / 64, q[2]))
        else:
            sgn = 1 if q[2] >= 0 else -1
            q[2] = sgn * max(1 / 64 + 1e-6, min(math.pi / 4, abs(q[2])))


def viol_detail(Q, P, r):
    out = []
    for i in range(16):
        out.append((math.sqrt(M.cons_pen(i, Q[i])), "cons%d" % i))
        for j in range(i + 1, 16):
            out.append((M.overlap(Q[i], Q[j]), "ov%d-%d" % (i, j)))
        out.append((r - M.sq_dist(P[0], P[1], *Q[i]), "disk%d" % i))
    return sorted(out, reverse=True)[:3]


def max_violation(Q, P, r):
    v = 0.0
    for i in range(16):
        v = max(v, math.sqrt(M.cons_pen(i, Q[i])))
        for j in range(i + 1, 16):
            v = max(v, M.overlap(Q[i], Q[j]))
        v = max(v, r - M.sq_dist(P[0], P[1], *Q[i]))
    v = max(v, r - P[0], P[0] - (M.V - r), r - P[1], P[1] - (M.V - r))
    return v

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    a, b, y02 = (float(v) for v in sys.argv[2].split(","))
    Q = J.build(a, b, y02, rng)
    P = [1.45, 2.215]
    clamp(Q); M.descend(Q, P, 0.0, iters=2000); clamp(Q); M.descend(Q, P, 0.0, iters=1000)
    print("after repair:", viol_detail(Q, P, 0.0), flush=True)
    r = 0.49
    best = None
    step = 0.001
    while step > 1e-5:
        Qt = [q[:] for q in Q]; Pt = P[:]
        M.descend(Qt, Pt, r, iters=3000, lr=0.2); clamp(Qt); M.descend(Qt, Pt, r, iters=1500, lr=0.2)
        mv = max_violation(Qt, Pt, r)
        print("r=%.5f maxviol=%.2e P=(%.4f,%.4f) T tilts %s worst %s" % (r, mv, Pt[0], Pt[1], [round(math.degrees(q[2]), 2) for q in Qt[14:]], viol_detail(Qt, Pt, r)[:2]), flush=True)
        if mv < 1e-7:
            Q, P = Qt, Pt; best = (r, [q[:] for q in Q], P[:]); r += step
        else:
            r -= step; step /= 2; r += step
    if best:
        json.dump({"r": best[0], "Q": best[1], "P": best[2]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "junction_push_%s.json" % sys.argv[2].replace(",", "_")), "w"))
        print("BEST r %.5f" % best[0])
