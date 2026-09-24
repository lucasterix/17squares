"""DISCOVERY ONLY (floats): with the disk centre P FIXED, maximise the free radius over actual configurations of the
class (tilts clamped to their classes after each descent).  Starts: hand-built junction layouts with T1 at several
tilts, and cross/poke layouts.  Prints the best radius (with max violation) per start."""
import math, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maxdisk as M
import junction_opt2 as J
import maxdisk_poke as PK

def clamp(Q):
    for i, q in enumerate(Q):
        if i < 14:
            q[2] = max(-1 / 64, min(1 / 64, q[2]))
        else:
            sgn = 1 if q[2] >= 0 else -1
            q[2] = sgn * max(1 / 64 + 1e-6, min(math.pi / 4, abs(q[2])))

def maxviol(Q, P, r):
    v = 0.0
    for i in range(16):
        v = max(v, math.sqrt(M.cons_pen(i, Q[i])))
        for j in range(i + 1, 16):
            v = max(v, M.overlap(Q[i], Q[j]))
        v = max(v, r - M.sq_dist(P[0], P[1], *Q[i]))
    return v

def descend_fixed(Q, P, r, iters, lr=0.25):
    h = 1e-7
    for it in range(iters):
        grads = []
        for i in range(16):
            g = []
            for k in range(3):
                old = Q[i][k]
                Q[i][k] = old + h; ep = M.energy_terms(i, Q, P, r)
                Q[i][k] = old - h; em = M.energy_terms(i, Q, P, r)
                Q[i][k] = old
                g.append((ep - em) / (2 * h))
            grads.append(g)
        for i in range(16):
            for k in range(3):
                Q[i][k] -= lr * grads[i][k] * (0.3 if k == 2 else 1.0)
        if it % 100 == 0:
            clamp(Q)
    clamp(Q)

def best_r(Q, P, tol=2e-6):
    lo, hi = 0.30, 0.5
    Qbest = None
    Q0 = [q[:] for q in Q]
    descend_fixed(Q0, P, lo, 1500)
    if maxviol(Q0, P, lo) > tol:
        return None, maxviol(Q0, P, lo)
    Qbest = Q0
    while hi - lo > 5e-4:
        mid = (lo + hi) / 2
        Qt = [q[:] for q in Qbest]
        descend_fixed(Qt, P, mid, 1200)
        if maxviol(Qt, P, mid) <= tol:
            lo = mid; Qbest = Qt
        else:
            hi = mid
    return lo, Qbest

if __name__ == "__main__":
    rng = random.Random(int(sys.argv[1]))
    P = [float(sys.argv[2]), float(sys.argv[3])]
    for spec in sys.argv[4:]:
        kind, a, b = spec.split(":")
        if kind == "J":
            Q = J.build(float(a), float(b), 2.99, rng)
        else:
            Q = PK.poke_start(math.radians(float(a)), math.radians(float(b)), rng)
        r, Qb = best_r(Q, P)
        if r is None:
            print(spec, "no feasible start (viol %.2e)" % Qb, flush=True)
        else:
            print(spec, "P=(%.3f,%.3f) max free radius %.4f  T tilts %s" % (P[0], P[1], r, [round(math.degrees(q[2]), 2) for q in Qb[14:]]), flush=True)
