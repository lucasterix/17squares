"""HEURISTIC (run 04): C4-symmetric pinwheel configurations for the MIXED covering relaxation:
centre zone square of tilt <= Y, two orbits of four of tilt <= X.  If f >= 1 on B (float grid),
the zone count (Theorem PC) cannot exclude the orthant (Y ; X^8) with any weight.  Discovery only;
an exact witness must be checked by ../../rdz_cover_check.py."""
import sys, math, random
sys.path.insert(0, '../../disc')
from flt_cover_sa import contrib, h, zhalf
import flt_c4 as C4
def cost(par, X, Y, pts):
    conf = C4.expand(par, True)
    R = zhalf(Y)
    t0 = par[0]; t1 = par[3]; t2 = par[6]
    if abs(t0) > Y or abs(t1) > X or abs(t2) > X: return 1e9
    if any(abs(p[0]) >= R or abs(p[1]) >= R for p in conf.values()): return 1e9
    f = [0] * len(pts)
    for p in conf.values():
        f = [a + b for a, b in zip(f, contrib(p, pts))]
    return sum(1 for v in f if v < 1)
def search(X, Y, N=40, steps=4000, seed=0, init=None):
    rnd = random.Random(seed)
    pts = [(h/2*i/(N-1), h/2*j/(N-1)) for i in range(N) for j in range(N)]
    R = zhalf(X) - 1e-3
    par = init or [Y*rnd.choice([1,-1]), rnd.uniform(-R, R), rnd.uniform(-R, R), X*rnd.choice([1,-1]), rnd.uniform(-R, R), rnd.uniform(-R, R), X*rnd.choice([1,-1])]
    cur = cost(par, X, Y, pts); best = (cur, list(par))
    for it in range(steps):
        temp = 2.0*(1 - it/steps) + 0.02
        q = list(par); i = rnd.randrange(7)
        lim = Y if i == 0 else X
        if i in (0, 3, 6):
            q[i] = -q[i] if rnd.random() < 0.3 else max(-lim, min(lim, q[i] + rnd.gauss(0, 0.5)))
        else:
            q[i] = q[i] + rnd.gauss(0, 0.02*(1 - it/steps) + 0.001)
        c = cost(q, X, Y, pts)
        if c <= cur or rnd.random() < math.exp(-(c - cur)/temp):
            par, cur = q, c
            if cur < best[0]: best = (cur, list(par))
        if cur == 0: break
    return best
if __name__ == '__main__':
    X = float(sys.argv[1]); Ys = [float(v) for v in sys.argv[2].split(',')]; seeds = int(sys.argv[3])
    for Y in Ys:
        for sd in range(seeds):
            b = search(X, Y, seed=sd)
            print(f"X={X} Y={Y} seed={sd}: cost {b[0]}", [round(v, 5) for v in b[1]], flush=True)
            if b[0] == 0:
                b2 = search(X, Y, N=90, steps=1500, seed=100+sd, init=b[1])
                print(f"   refined N=90: cost {b2[0]}", [round(v, 6) for v in b2[1]], flush=True)
                if b2[0] == 0: break
