"""HEURISTIC: pinwheel covering WITH pairwise disjointness of the actual zone squares.
Cell (k,l), k,l in {1,2,3}; centre = (k s + d/2 + u, l s + d/2 + v); tilt t; or absent.
Cost = #grid points with f < 1  +  PEN * #overlapping pairs.  Discovery only."""
import math, random, sys
from flt_cover_sa import contrib, h, s, d, zhalf
CELLS = [(k, l) for k in (1, 2, 3) for l in (1, 2, 3)]
def sq_overlap(c1, t1, c2, t2):
    """True iff the open unit squares overlap (float SAT)."""
    dx = c2[0] - c1[0]; dy = c2[1] - c1[1]
    if dx*dx + dy*dy >= 2.0: return False
    for t in (t1, t2):
        tr = math.radians(t)
        for (nx, ny) in ((math.cos(tr), math.sin(tr)), (-math.sin(tr), math.cos(tr))):
            r = 0.0
            for tt in (t1, t2):
                q = math.radians(tt)
                r += (abs(nx*math.cos(q) + ny*math.sin(q)) + abs(-nx*math.sin(q) + ny*math.cos(q))) / 2
            if abs(dx*nx + dy*ny) >= r - 1e-12: return False
    return True
def centre(i, p): k, l = CELLS[i]; return (k*s + d/2 + p[0], l*s + d/2 + p[1])
def n_over(conf):
    n = 0
    for i in range(9):
        if conf[i] is None: continue
        for j in range(i+1, 9):
            if conf[j] is None: continue
            if sq_overlap(centre(i, conf[i]), conf[i][2], centre(j, conf[j]), conf[j][2]): n += 1
    return n
def run(T, N=36, steps=30000, seed=0, PEN=40):
    rnd = random.Random(seed); R = zhalf(T); cl = lambda x: max(-R, min(R, x))
    pts = [(-h/2 + h*i/(N-1), -h/2 + h*j/(N-1)) for i in range(N) for j in range(N)]
    conf = []
    for (k, l) in CELLS:
        conf.append((cl((k-2)*0.05 + rnd.gauss(0, 0.03)), cl((l-2)*0.05 + rnd.gauss(0, 0.03)), T*rnd.choice([1, -1])))
    Z = [0]*len(pts)
    C = [contrib(p, pts) if p else Z for p in conf]
    f = [sum(C[i][j] for i in range(9)) for j in range(len(pts))]
    ov = n_over(conf)
    cost = lambda f, ov: sum(1 for x in f if x < 1) + PEN*ov
    cur = cost(f, ov); best = (cur, list(conf), ov)
    for it in range(steps):
        temp = 3.0*(1 - it/steps) + 0.02
        i = rnd.randrange(9); p = conf[i]; r = rnd.random()
        if p is None:
            np_ = (cl(rnd.gauss(0, 0.08)), cl(rnd.gauss(0, 0.08)), T*rnd.choice([1, -1])) if r < 0.5 else None
        elif r < 0.65:
            sc = 0.03*(1 - it/steps) + 0.002
            np_ = (cl(p[0] + rnd.gauss(0, sc)), cl(p[1] + rnd.gauss(0, sc)), p[2])
        elif r < 0.75: np_ = (p[0], p[1], -p[2])
        elif r < 0.87: np_ = (p[0], p[1], max(-T, min(T, p[2] + rnd.gauss(0, 1.0))))
        elif r < 0.95: np_ = (cl(rnd.uniform(-R, R)), cl(rnd.uniform(-R, R)), T*rnd.choice([1, -1]))
        else: np_ = None
        nc = contrib(np_, pts) if np_ else Z
        nf = [f[j] - C[i][j] + nc[j] for j in range(len(pts))]
        old = conf[i]; conf[i] = np_; nov = n_over(conf); conf[i] = old
        ncost = cost(nf, nov)
        if ncost <= cur or rnd.random() < math.exp(-(ncost - cur)/temp):
            conf[i] = np_; C[i] = nc; f = nf; cur = ncost; ov = nov
            if cur < best[0]: best = (cur, list(conf), ov)
        if cur == 0: break
    return best
if __name__ == '__main__':
    T = float(sys.argv[1]); seeds = int(sys.argv[2]); steps = int(sys.argv[3])
    for sd in range(seeds):
        b = run(T, steps=steps, seed=sd)
        print(f"T={T} seed={sd}: best cost {b[0]} overlaps {b[2]}", [None if p is None else (round(p[0],4), round(p[1],4), round(p[2],3)) for p in b[1]] if b[0] < 3 else '', flush=True)
