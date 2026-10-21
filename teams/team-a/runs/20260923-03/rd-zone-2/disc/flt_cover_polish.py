"""HEURISTIC: polish a pinwheel configuration on a fine grid (SA with small moves)."""
import sys, math, random
from flt_cover_sa import contrib, h, zhalf
def polish(pws, T, N=100, steps=4000, seed=0, scale=0.004, verbose=False):
    rnd = random.Random(seed); R = zhalf(T); cl = lambda x: max(-R, min(R, x))
    pts = [(-h/2 + h*i/(N-1), -h/2 + h*j/(N-1)) for i in range(N) for j in range(N)]
    k = len(pws); pws = list(pws)
    C = [contrib(p, pts) for p in pws]
    f = [sum(C[i][j] for i in range(k)) for j in range(len(pts))]
    cost = lambda f: sum(1 for x in f if x < 1)
    cur = cost(f); best = (cur, list(pws))
    for it in range(steps):
        temp = 2.0*(1 - it/steps) + 0.01
        i = rnd.randrange(k); u, v, t = pws[i]
        r = rnd.random()
        if r < 0.8: np_ = (cl(u + rnd.gauss(0, scale)), cl(v + rnd.gauss(0, scale)), t)
        else: np_ = (u, v, max(-T, min(T, t + rnd.gauss(0, 0.3))))
        nc = contrib(np_, pts); nf = [f[j] - C[i][j] + nc[j] for j in range(len(pts))]
        ncost = cost(nf)
        if ncost <= cur or rnd.random() < math.exp(-(ncost - cur)/temp):
            pws[i] = np_; C[i] = nc; f = nf; cur = ncost
            if cur < best[0]: best = (cur, list(pws))
        if cur == 0: break
    return best
if __name__ == '__main__':
    pws = eval(sys.argv[1]); T = float(sys.argv[2]); N = int(sys.argv[3]); steps = int(sys.argv[4])
    b = polish(pws, T, N, steps)
    print('polished bad', b[0], [(round(u,5), round(v,5), round(t,4)) for u,v,t in b[1]])
