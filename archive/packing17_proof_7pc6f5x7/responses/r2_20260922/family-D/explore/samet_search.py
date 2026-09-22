"""DISCOVERY ONLY (floating point). Heuristic search: can N unit squares, ALL with the
same tilt t, be packed in [0,L]^2?  Penalty descent with random restarts.
Prints best residual; residual 0 => candidate packing (to be re-verified exactly elsewhere)."""
import math, random, sys

def run(N, t_deg, L, restarts=40, iters=4000, seed=1):
    rng = random.Random(seed)
    t = math.radians(t_deg); c, s = math.cos(t), math.sin(t)
    w = c + s
    axes = [(c, s), (-s, c)]          # both squares same tilt -> 2 distinct normals
    h = 1.0                            # sum of half-widths along own normal
    best = None
    for r in range(restarts):
        P = [[rng.uniform(w/2, L - w/2), rng.uniform(w/2, L - w/2)] for _ in range(N)]
        step = 0.05
        for it in range(iters):
            g = [[0.0, 0.0] for _ in range(N)]
            pen = 0.0
            for i in range(N):
                x, y = P[i]
                for k, v in ((0, x), (1, y)):
                    if v < w/2: pen += (w/2 - v)**2; g[i][k] += -2*(w/2 - v)
                    if v > L - w/2: pen += (v - L + w/2)**2; g[i][k] += 2*(v - L + w/2)
            for i in range(N):
                for j in range(i+1, N):
                    dx = P[j][0]-P[i][0]; dy = P[j][1]-P[i][1]
                    # penetration = min over axes of (h - |n.d|); overlap iff > 0 for all axes
                    bestax = None; bestval = None
                    for (nx, ny) in axes:
                        pr = nx*dx + ny*dy
                        val = h - abs(pr)
                        if bestval is None or val < bestval:
                            bestval = val; bestax = (nx, ny, 1 if pr >= 0 else -1)
                    if bestval > 0:
                        pen += bestval**2
                        nx, ny, sg = bestax
                        # d(bestval)/d(dx) = -sg*nx ; d/d(dy) = -sg*ny
                        gx = 2*bestval*(-sg*nx); gy = 2*bestval*(-sg*ny)
                        g[j][0] += gx; g[j][1] += gy; g[i][0] -= gx; g[i][1] -= gy
            if pen < 1e-14:
                break
            for i in range(N):
                P[i][0] -= step*g[i][0]; P[i][1] -= step*g[i][1]
            if it % 500 == 499: step *= 0.7
        if best is None or pen < best[0]:
            best = (pen, [p[:] for p in P])
        if pen < 1e-14:
            break
    return best

if __name__ == "__main__":
    N = int(sys.argv[1]); t = float(sys.argv[2]); L = float(sys.argv[3])
    rs = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    b = run(N, t, L, restarts=rs)
    print("N=%d t=%g L=%g  best residual %.3e" % (N, t, L, b[0]))
    if b[0] < 1e-12:
        for p in b[1]: print("  %.5f %.5f" % (p[0], p[1]))
