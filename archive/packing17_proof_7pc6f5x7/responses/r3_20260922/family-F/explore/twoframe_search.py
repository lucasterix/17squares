"""DISCOVERY ONLY (float, no claims).  Penalty descent for N squares of two exact tilts
(A: tilt 0, T: tilt beta) in [0,L]^2 under one of three pair models:
  exact   : true SAT condition (A-A 2 axes, T-T 2 axes, A-T 4 axes, thresholds = sum of half-widths)
  twoframe: A-A exact, T-T exact, A-T = axis-box disjunction AND beta-box disjunction with (1+b)/2
  box     : FC1 single-frame axis-box relaxation (A-A 1, T-T b, A-T (1+b)/2)
Usage: python3 twoframe_search.py MODEL nT beta_deg L restarts iters seed
Prints best residual; residual < 1e-14 => candidate for exact verification (separately)."""
import math, random, sys

def run(model, nT, beta_deg, L, restarts, iters, seed, verbose=True):
    rng = random.Random(seed)
    N = 17; nA = N - nT
    beta = math.radians(beta_deg); c, s = math.cos(beta), math.sin(beta)
    w = c + s; b = 1.0 / w
    types = ['A'] * nA + ['T'] * nT
    ex, ey, n, np_ = (1.0, 0.0), (0.0, 1.0), (c, s), (-s, c)
    # pair constraint lists: list of "clauses"; each clause is a disjunction over (axis, threshold)
    def clauses(ti, tj):
        if ti == 'A' and tj == 'A':
            if model == 'box': return [[(ex, 1.0), (ey, 1.0)]]
            return [[(ex, 1.0), (ey, 1.0)]]
        if ti == 'T' and tj == 'T':
            if model == 'box': return [[(ex, b), (ey, b)]]
            return [[(n, 1.0), (np_, 1.0)]]
        # mixed
        if model == 'exact':
            h = (1.0 + w) / 2
            return [[(ex, h), (ey, h), (n, h), (np_, h)]]
        if model == 'twoframe':
            h = (1.0 + b) / 2
            return [[(ex, h), (ey, h)], [(n, h), (np_, h)]]
        if model == 'box':
            h = (1.0 + b) / 2
            return [[(ex, h), (ey, h)]]
    CL = {}
    for i in range(N):
        for j in range(i + 1, N):
            CL[(i, j)] = clauses(types[i], types[j])
    half = {'A': 0.5, 'T': w / 2}
    best = (1e9, None)
    for r in range(restarts):
        P = [[rng.uniform(half[types[i]], L - half[types[i]]), rng.uniform(half[types[i]], L - half[types[i]])] for i in range(N)]
        step = 0.05
        pen = 1e9
        for it in range(iters):
            g = [[0.0, 0.0] for _ in range(N)]; pen = 0.0
            for i in range(N):
                h = half[types[i]]
                for k in range(2):
                    v = P[i][k]
                    if v < h: d = h - v; pen += d * d; g[i][k] -= 2 * d
                    elif v > L - h: d = v - (L - h); pen += d * d; g[i][k] += 2 * d
            for (i, j), cls in CL.items():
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
                        sg = 1.0 if pr >= 0 else -1.0
                        # d(viol^2)/d(dx) = -2 viol * sg * u
                        g[j][0] -= 2 * viol * sg * u[0]; g[j][1] -= 2 * viol * sg * u[1]
                        g[i][0] += 2 * viol * sg * u[0]; g[i][1] += 2 * viol * sg * u[1]
            if pen < 1e-16: break
            for i in range(N):
                P[i][0] -= step * g[i][0]; P[i][1] -= step * g[i][1]
            if it % 400 == 399:
                step *= 0.85
                if rng.random() < 0.3:
                    k = rng.randrange(N); P[k][0] += rng.gauss(0, 0.3); P[k][1] += rng.gauss(0, 0.3)
        if pen < best[0]: best = (pen, [p[:] for p in P])
        if pen < 1e-16: break
    return best, types

if __name__ == "__main__":
    model = sys.argv[1]; nT = int(sys.argv[2]); beta = float(sys.argv[3]); L = float(sys.argv[4])
    rs = int(sys.argv[5]); it = int(sys.argv[6]); seed = int(sys.argv[7])
    (pen, P), types = run(model, nT, beta, L, rs, it, seed)
    print("model=%s nT=%d beta=%g L=%g seed=%d residual %.3e" % (model, nT, beta, L, seed, pen))
    if P is not None and pen < 1e-6:
        for t, p in zip(types, P): print("   %s %.6f %.6f" % (t, p[0], p[1]))
