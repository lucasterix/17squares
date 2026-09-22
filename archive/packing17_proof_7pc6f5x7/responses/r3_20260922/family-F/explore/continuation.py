"""DISCOVERY ONLY (float, no claims).  Continuation: start feasible at large L, shrink L,
re-solve by penalty descent with backtracking; report the smallest L reached per model/nT.
Usage: python3 continuation.py MODEL nT beta_deg seed [restarts]
Models as in twoframe_search.py: box | twoframe | exact."""
import math, random, sys

def make_problem(model, nT, beta_deg):
    N = 17; nA = N - nT
    beta = math.radians(beta_deg); c, s = math.cos(beta), math.sin(beta)
    w = c + s; b = 1.0 / w
    types = ['A'] * nA + ['T'] * nT
    ex, ey, n, np_ = (1.0, 0.0), (0.0, 1.0), (c, s), (-s, c)
    def clauses(ti, tj):
        if ti == 'A' and tj == 'A': return [[(ex, 1.0), (ey, 1.0)]]
        if ti == 'T' and tj == 'T':
            if model == 'box': return [[(ex, b), (ey, b)]]
            return [[(n, 1.0), (np_, 1.0)]]
        if model == 'exact':
            h = (1.0 + w) / 2; return [[(ex, h), (ey, h), (n, h), (np_, h)]]
        h = (1.0 + b) / 2
        if model == 'twoframe': return [[(ex, h), (ey, h)], [(n, h), (np_, h)]]
        return [[(ex, h), (ey, h)]]
    CL = [((i, j), clauses(types[i], types[j])) for i in range(N) for j in range(i + 1, N)]
    half = [0.5 if t == 'A' else w / 2 for t in types]
    return N, types, CL, half

def penalty(P, L, N, CL, half, grad=True):
    g = [[0.0, 0.0] for _ in range(N)] if grad else None; pen = 0.0
    for i in range(N):
        h = half[i]
        for k in range(2):
            v = P[i][k]
            if v < h:
                d = h - v; pen += d * d
                if grad: g[i][k] -= 2 * d
            elif v > L - h:
                d = v - (L - h); pen += d * d
                if grad: g[i][k] += 2 * d
    for (i, j), cls in CL:
        dx = P[j][0] - P[i][0]; dy = P[j][1] - P[i][1]
        for clause in cls:
            bestv = None
            for (u, thr) in clause:
                pr = u[0] * dx + u[1] * dy
                viol = thr - abs(pr)
                if viol <= 0: bestv = None; break
                if bestv is None or viol < bestv[0]: bestv = (viol, u, pr)
            if bestv is not None:
                viol, u, pr = bestv
                pen += viol * viol
                if grad:
                    sg = 1.0 if pr >= 0 else -1.0
                    g[j][0] -= 2 * viol * sg * u[0]; g[j][1] -= 2 * viol * sg * u[1]
                    g[i][0] += 2 * viol * sg * u[0]; g[i][1] += 2 * viol * sg * u[1]
    return pen, g

def solve(P, L, N, CL, half, iters, rng, tol=1e-20):
    step = 0.05
    pen, g = penalty(P, L, N, CL, half)
    for it in range(iters):
        if pen < tol: break
        Q = [[P[i][0] - step * g[i][0], P[i][1] - step * g[i][1]] for i in range(N)]
        pq, gq = penalty(Q, L, N, CL, half)
        if pq < pen:
            P, pen, g = Q, pq, gq; step *= 1.15
        else:
            step *= 0.5
            if step < 1e-9:
                # stuck: shake worst pair slightly
                k = rng.randrange(N); P[k][0] += rng.gauss(0, 0.05); P[k][1] += rng.gauss(0, 0.05)
                pen, g = penalty(P, L, N, CL, half); step = 0.02
    return P, pen

def run(model, nT, beta_deg, seed, restarts=4):
    rng = random.Random(seed)
    N, types, CL, half = make_problem(model, nT, beta_deg)
    best_L = 1e9; best_P = None
    for r in range(restarts):
        L = 5.3
        P = [[rng.uniform(half[i], L - half[i]), rng.uniform(half[i], L - half[i])] for i in range(N)]
        P, pen = solve(P, L, N, CL, half, 4000, rng)
        if pen > 1e-14:
            continue
        feasL = L; feasP = [p[:] for p in P]
        dL = 0.05
        while dL > 2e-4:
            Lt = feasL - dL
            Pt = [[min(max(p[0] * Lt / feasL, half[i]), Lt - half[i]), min(max(p[1] * Lt / feasL, half[i]), Lt - half[i])] for i, p in enumerate(feasP)]
            Pt, pen = solve(Pt, Lt, N, CL, half, 3000, rng)
            if pen < 1e-14:
                feasL = Lt; feasP = [p[:] for p in Pt]
            else:
                # a couple of shaken retries before halving the step
                ok = False
                for tr in range(2):
                    Ps = [[p[0] + rng.gauss(0, 0.03), p[1] + rng.gauss(0, 0.03)] for p in Pt]
                    Ps, pen = solve(Ps, Lt, N, CL, half, 3000, rng)
                    if pen < 1e-14:
                        feasL = Lt; feasP = [p[:] for p in Ps]; ok = True; break
                if not ok: dL *= 0.5
        if feasL < best_L: best_L = feasL; best_P = feasP
        print("  restart %d: reached L = %.5f" % (r, feasL), flush=True)
    return best_L, best_P, types

if __name__ == "__main__":
    model = sys.argv[1]; nT = int(sys.argv[2]); beta = float(sys.argv[3]); seed = int(sys.argv[4])
    rs = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    bL, bP, types = run(model, nT, beta, seed, rs)
    print("RESULT model=%s nT=%d beta=%g seed=%d min_L_reached %.5f" % (model, nT, beta, seed, bL))
    if bP is not None:
        for t, p in zip(types, bP): print("   %s %.6f %.6f" % (t, p[0], p[1]))
