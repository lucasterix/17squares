"""HEURISTIC float search: can k pinwheels (zone squares) with tilts in [-T,T] achieve
f(q) = sum_i (1 - n_{t_i}(q - z_i)) >= 1 on a grid of the band cell B = [-h/2,h/2]^2 ?
Simulated annealing on the number of grid points with f < 1.  Discovery only."""
import math, random, sys
V = 11689/2500; s = 3937/4000; d = V - 4*s; h = s - d
LAT = [((i+0.5)*s, (j+0.5)*s) for i in (-2,-1,0,1) for j in (-2,-1,0,1)]
def zhalf(T):
    t = math.radians(T); w = math.cos(t) + math.sin(t); l = w - s*(w*w-1)
    return (s + h - l)/2
def contrib(pw, pts):
    u, v, t = pw; tr = math.radians(t); c = math.cos(tr); sn = math.sin(tr)
    out = []
    for (qx, qy) in pts:
        yx = qx - u; yy = qy - v; cnt = 0
        for (Px, Py) in LAT:
            a = yx - Px; b = yy - Py
            if abs(a) > 0.71 or abs(b) > 0.71: continue
            if abs(a*c + b*sn) < 0.5 and abs(-a*sn + b*c) < 0.5: cnt += 1
        out.append(1 - cnt)
    return out
def run(k, T, N=36, steps=20000, seed=0, mixed=True, verbose=False):
    rnd = random.Random(seed)
    pts = [(-h/2 + h*i/(N-1), -h/2 + h*j/(N-1)) for i in range(N) for j in range(N)]
    R = zhalf(T)
    cl = lambda x: max(-R, min(R, x))
    pws = [(rnd.uniform(-R, R), rnd.uniform(-R, R), T*(rnd.choice([1, -1]) if mixed else 1)) for _ in range(k)]
    C = [contrib(p, pts) for p in pws]
    f = [sum(C[i][j] for i in range(k)) for j in range(len(pts))]
    def cost(f): return sum(1 for x in f if x < 1) + 0.001*sum(1 - x for x in f if x < 1)
    cur = cost(f); best = (cur, list(pws))
    for it in range(steps):
        temp = 3.0 * (1 - it/steps) + 0.01
        i = rnd.randrange(k); u, v, t = pws[i]
        r = rnd.random()
        if r < 0.7:
            sc = 0.03 * (1 - it/steps) + 0.002
            np_ = (cl(u + rnd.gauss(0, sc)), cl(v + rnd.gauss(0, sc)), t)
        elif r < 0.8:
            np_ = (u, v, -t if mixed else t)
        elif r < 0.9:
            np_ = (u, v, max(-T, min(T, t + rnd.gauss(0, 1.0))))
        else:
            np_ = (rnd.uniform(-R, R), rnd.uniform(-R, R), T*(rnd.choice([1, -1]) if mixed else 1))
        nc = contrib(np_, pts)
        nf = [f[j] - C[i][j] + nc[j] for j in range(len(pts))]
        ncost = cost(nf)
        if ncost <= cur or rnd.random() < math.exp(-(ncost - cur)/temp):
            pws[i] = np_; C[i] = nc; f = nf; cur = ncost
            if cur < best[0]: best = (cur, list(pws))
        if cur == 0: break
    return best
if __name__ == '__main__':
    k = int(sys.argv[1]); T = float(sys.argv[2]); seeds = int(sys.argv[3]); steps = int(sys.argv[4])
    res = []
    for sd in range(seeds):
        b = run(k, T, steps=steps, seed=sd)
        res.append(b[0])
        print(f"k={k} T={T} seed={sd}: best #bad grid points {b[0]:.3f}", [(round(u,4), round(v,4), round(t,3)) for u,v,t in b[1]] if b[0] < 1 else '', flush=True)
