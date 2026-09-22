"""DISCOVERY ONLY (float). N axis-parallel unit squares inside a square container of side L
rotated by phi (equivalent to N squares of common tilt phi in [0,L]^2).
Penalty descent + restarts. Reports min residual; residual ~0 => candidate to verify exactly."""
import math, random, sys

def solve(N, phi_deg, L, restarts, iters, seed):
    rng = random.Random(seed)
    phi = math.radians(phi_deg); c, s = math.cos(phi), math.sin(phi)
    # container: |n1.z - k1| <= L/2, |n2.z - k2| <= L/2 with centre at (cx,cy)
    cx = cy = 0.0
    n1 = (c, s); n2 = (-s, c)
    half = L/2
    def corners(x, y):
        return ((x-0.5, y-0.5), (x+0.5, y-0.5), (x-0.5, y+0.5), (x+0.5, y+0.5))
    best = (1e9, None)
    for r in range(restarts):
        # init: random inside inscribed square, plus a few structured starts
        R = L/(c+s)/2 - 0.5
        P = [[rng.uniform(-R, R), rng.uniform(-R, R)] for _ in range(N)]
        step = 0.02
        for it in range(iters):
            g = [[0.0, 0.0] for _ in range(N)]; pen = 0.0
            for i in range(N):
                x, y = P[i]
                for (px, py) in corners(x, y):
                    for (nx, ny) in (n1, n2):
                        pr = nx*px + ny*py
                        if pr > half:
                            v = pr - half; pen += v*v; g[i][0] += 2*v*nx; g[i][1] += 2*v*ny
                        elif pr < -half:
                            v = -half - pr; pen += v*v; g[i][0] -= 2*v*nx; g[i][1] -= 2*v*ny
            for i in range(N):
                for j in range(i+1, N):
                    dx = P[j][0]-P[i][0]; dy = P[j][1]-P[i][1]
                    ox = 1 - abs(dx); oy = 1 - abs(dy)
                    if ox > 0 and oy > 0:
                        if ox < oy:
                            pen += ox*ox; sg = 1 if dx >= 0 else -1
                            g[j][0] += -2*ox*sg; g[i][0] += 2*ox*sg
                        else:
                            pen += oy*oy; sg = 1 if dy >= 0 else -1
                            g[j][1] += -2*oy*sg; g[i][1] += 2*oy*sg
            if pen < 1e-16: break
            for i in range(N):
                P[i][0] -= step*g[i][0]; P[i][1] -= step*g[i][1]
            if it % 300 == 299:
                step *= 0.8
                # occasional shake of the worst square
                if rng.random() < 0.3:
                    k = rng.randrange(N); P[k][0] += rng.gauss(0, 0.2); P[k][1] += rng.gauss(0, 0.2)
        if pen < best[0]: best = (pen, [p[:] for p in P])
        if pen < 1e-16: break
    return best

if __name__ == "__main__":
    N = int(sys.argv[1]); phi = float(sys.argv[2]); L = float(sys.argv[3])
    rs = int(sys.argv[4]); it = int(sys.argv[5]); seed = int(sys.argv[6])
    b = solve(N, phi, L, rs, it, seed)
    print("N=%d phi=%g L=%g seed=%d residual %.3e" % (N, phi, L, seed, b[0]))
    if b[0] < 1e-12:
        for p in b[1]: print("   %.6f %.6f" % (p[0], p[1]))
