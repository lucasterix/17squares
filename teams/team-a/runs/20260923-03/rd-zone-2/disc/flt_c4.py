"""HEURISTIC: C4-symmetric pinwheel configurations (centre pinwheel + two orbits of four) for the
covering relaxation (PW), optionally with pairwise disjointness of the actual zone squares.
Orbit 1 -> corner cells (1,1),(3,1),(3,3),(1,3); orbit 2 -> edge cells (2,1),(3,2),(2,3),(1,2);
offsets rotate by 90 deg with the cells.  f is checked on a fine grid of the quadrant [0,h/2]^2."""
import sys, math, random, json
from fractions import Fraction as Fr
from flt_cover_sa import contrib, h, s, d, zhalf
import flt_cover_disj as DJ
def rot(z, k):
    x, y = z
    for _ in range(k): x, y = -y, x
    return (x, y)
def expand(par, centre=True):
    t0, a1, b1, t1, a2, b2, t2 = par
    conf = {}
    if centre: conf[(2, 2)] = (0.0, 0.0, t0)
    corners = [(1, 1), (3, 1), (3, 3), (1, 3)]; edges = [(2, 1), (3, 2), (2, 3), (1, 2)]
    for k in range(4):
        z = rot((a1, b1), k); conf[corners[k]] = (z[0], z[1], t1)
        z = rot((a2, b2), k); conf[edges[k]] = (z[0], z[1], t2)
    return conf
def cost(par, T, pts, disj, centre):
    conf = expand(par, centre)
    R = zhalf(T)
    if any(abs(p[0]) >= R or abs(p[1]) >= R or abs(p[2]) > T for p in conf.values()): return 1e9
    f = [0]*len(pts)
    for p in conf.values():
        c = contrib(p, pts)
        f = [a + b for a, b in zip(f, c)]
    bad = sum(1 for x in f if x < 1)
    ov = 0
    if disj:
        full = [conf.get(cell) for cell in DJ.CELLS]
        ov = DJ.n_over(full)
    return bad + 100*ov
def search(T, disj, centre, N=40, steps=4000, seed=0, init=None):
    rnd = random.Random(seed)
    pts = [(h/2*i/(N-1), h/2*j/(N-1)) for i in range(N) for j in range(N)]
    R = zhalf(T) - 1e-3
    par = init or [T*rnd.choice([1,-1]), rnd.uniform(-R, R), rnd.uniform(-R, R), T*rnd.choice([1,-1]), rnd.uniform(-R, R), rnd.uniform(-R, R), T*rnd.choice([1,-1])]
    cur = cost(par, T, pts, disj, centre); best = (cur, list(par))
    for it in range(steps):
        temp = 2.0*(1 - it/steps) + 0.02
        q = list(par); i = rnd.randrange(7)
        if i in (0, 3, 6):
            q[i] = -q[i] if rnd.random() < 0.3 else max(-T, min(T, q[i] + rnd.gauss(0, 0.5)))
        else:
            q[i] = q[i] + rnd.gauss(0, 0.02*(1 - it/steps) + 0.001)
        c = cost(q, T, pts, disj, centre)
        if c <= cur or rnd.random() < math.exp(-(c - cur)/temp):
            par, cur = q, c
            if cur < best[0]: best = (cur, list(par))
        if cur == 0: break
    return best
SEED0 = 0
if __name__ == "__main__":
    T = float(sys.argv[1]); disj = sys.argv[2] == "disj"; centre = sys.argv[3] == "centre"; seeds = int(sys.argv[4]); SEED0 = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    for sd in range(seeds):
        b = search(T, disj, centre, seed=sd + SEED0)
        print(f"T={T} disj={disj} centre={centre} seed={sd}: cost {b[0]}", [round(x, 5) for x in b[1]], flush=True)
        if b[0] == 0:
            b2 = search(T, disj, centre, N=90, steps=1500, seed=100+sd, init=b[1])
            print(f"   refined N=90: cost {b2[0]}", [round(x, 6) for x in b2[1]], flush=True)
            if b2[0] == 0: break
