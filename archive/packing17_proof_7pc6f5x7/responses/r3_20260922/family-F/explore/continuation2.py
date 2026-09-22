"""DISCOVERY ONLY (float, no claims).  Continuation with structured (lattice) starts, random
type assignment, relocation moves when stuck.  Reports the smallest L reached.
Usage: python3 continuation2.py MODEL nT beta_deg seed restarts
"""
import math, random, sys
from continuation import make_problem, penalty, solve

def lattice_start(N, L, half, rng):
    # choose a rows x cols lattice with rows*cols >= N, positions jittered
    opts = [(4, 5), (5, 4), (5, 5), (4, 4)]
    r, c_ = rng.choice(opts)
    cells = [(i, j) for i in range(r) for j in range(c_)]
    rng.shuffle(cells)
    P = []
    for k in range(N):
        i, j = cells[k % len(cells)]
        x = (j + 0.5) * L / c_ + rng.gauss(0, 0.05)
        y = (i + 0.5) * L / r + rng.gauss(0, 0.05)
        P.append([min(max(x, half[k]), L - half[k]), min(max(y, half[k]), L - half[k])])
    return P

def worst_square(P, L, N, CL, half):
    # per-square penalty contribution (approx): recompute by perturbation-free bookkeeping
    contrib = [0.0] * N
    for i in range(N):
        h = half[i]
        for k in range(2):
            v = P[i][k]
            if v < h: contrib[i] += (h - v) ** 2
            elif v > L - h: contrib[i] += (v - L + h) ** 2
    for (i, j), cls in CL:
        dx = P[j][0] - P[i][0]; dy = P[j][1] - P[i][1]
        for clause in cls:
            bestv = None
            for (u, thr) in clause:
                viol = thr - abs(u[0] * dx + u[1] * dy)
                if viol <= 0: bestv = None; break
                if bestv is None or viol < bestv: bestv = viol
            if bestv is not None:
                contrib[i] += bestv ** 2; contrib[j] += bestv ** 2
    return max(range(N), key=lambda i: contrib[i])

def try_solve(P, L, N, CL, half, rng, rounds=6):
    P, pen = solve(P, L, N, CL, half, 2500, rng)
    for r in range(rounds):
        if pen < 1e-14: break
        k = worst_square(P, L, N, CL, half)
        Q = [p[:] for p in P]
        Q[k] = [rng.uniform(half[k], L - half[k]), rng.uniform(half[k], L - half[k])]
        Q, pq = solve(Q, L, N, CL, half, 2500, rng)
        if pq < pen: P, pen = Q, pq
    return P, pen

def run(model, nT, beta_deg, seed, restarts):
    rng = random.Random(seed)
    N, types, CL, half = make_problem(model, nT, beta_deg)
    best_L = 1e9; best_P = None
    for r in range(restarts):
        # random permutation of types for this restart
        perm = list(range(N)); rng.shuffle(perm)
        types_r = [types[p] for p in perm]
        N, types_r2, CL_r, half_r = make_problem(model, nT, beta_deg)
        # rebuild with permuted types: easier to permute positions instead -> just shuffle lattice cells (done in lattice_start)
        L = 5.1
        P = lattice_start(N, L, half, rng)
        P, pen = try_solve(P, L, N, CL, half, rng)
        if pen > 1e-14:
            print("  restart %d: infeasible even at L=%.2f (pen %.2e)" % (r, L, pen), flush=True); continue
        feasL, feasP = L, [p[:] for p in P]
        dL = 0.04
        while dL > 1e-4:
            Lt = feasL - dL
            Pt = [[min(max(p[0] * Lt / feasL, half[i]), Lt - half[i]), min(max(p[1] * Lt / feasL, half[i]), Lt - half[i])] for i, p in enumerate(feasP)]
            Pt, pen = try_solve(Pt, Lt, N, CL, half, rng, rounds=3)
            if pen < 1e-14: feasL, feasP = Lt, [p[:] for p in Pt]
            else: dL *= 0.5
        print("  restart %d: reached L = %.5f" % (r, feasL), flush=True)
        if feasL < best_L: best_L, best_P = feasL, feasP
    return best_L, best_P, types

if __name__ == "__main__":
    model = sys.argv[1]; nT = int(sys.argv[2]); beta = float(sys.argv[3]); seed = int(sys.argv[4]); rs = int(sys.argv[5])
    bL, bP, types = run(model, nT, beta, seed, rs)
    print("RESULT model=%s nT=%d beta=%g seed=%d min_L_reached %.5f" % (model, nT, beta, seed, bL))
    if bP is not None:
        for t, p in zip(types, bP): print("   %s %.6f %.6f" % (t, p[0], p[1]))
