"""HEURISTIC: polish a pinwheel configuration with a safety margin (enlarged B) and write a rational
witness JSON for the exact checker rdz_cover_check.py.  Discovery only; the JSON is then checked exactly."""
import sys, math, random, json
from fractions import Fraction as Fr
import flt_cover_sa as M
from flt_cover_sa import contrib, h, zhalf
def polish(pws, T, N, steps, pad, seed, cells=None, disj=False, scale=0.003):
    rnd = random.Random(seed); R = zhalf(T) - 0.002; cl = lambda x: max(-R, min(R, x))
    L = h/2 + pad
    pts = [(-L + 2*L*i/(N-1), -L + 2*L*j/(N-1)) for i in range(N) for j in range(N)]
    k = len(pws); pws = list(pws)
    C = [contrib(p, pts) for p in pws]
    f = [sum(C[i][j] for i in range(k)) for j in range(len(pts))]
    if disj:
        import flt_cover_disj as DJ
        def nov(pp):
            conf = [None]*9
            for c, p in zip(cells, pp): conf[DJ.CELLS.index(tuple(c))] = p
            return DJ.n_over(conf)
    else:
        nov = lambda pp: 0
    cost = lambda f, pp: sum(1 for x in f if x < 1) + 50*nov(pp)
    cur = cost(f, pws); best = (cur, list(pws))
    for it in range(steps):
        temp = 1.0*(1 - it/steps) + 0.01
        i = rnd.randrange(k); u, v, t = pws[i]
        if rnd.random() < 0.8: np_ = (cl(u + rnd.gauss(0, scale)), cl(v + rnd.gauss(0, scale)), t)
        else: np_ = (u, v, max(-T + 0.01, min(T - 0.01, t + rnd.gauss(0, 0.2))))
        nc = contrib(np_, pts); nf = [f[j] - C[i][j] + nc[j] for j in range(len(pts))]
        old = pws[i]; pws[i] = np_; ncost = cost(nf, pws); pws[i] = old
        if ncost <= cur or rnd.random() < math.exp(-(ncost - cur)/temp):
            pws[i] = np_; C[i] = nc; f = nf; cur = ncost
            if cur < best[0]: best = (cur, list(pws))
        if cur == 0: break
    return best
def rationalise(pws, den=100000):
    out = []
    for u, v, t in pws:
        tau = math.tan(math.radians(t)/2)
        out.append((Fr(round(u*den), den), Fr(round(v*den), den), Fr(round(tau*den), den)))
    return out
if __name__ == '__main__':
    pws = eval(sys.argv[1]); T = float(sys.argv[2]); out = sys.argv[3]
    cells = eval(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != 'None' else None
    disj = cells is not None
    b = (1, pws)
    for (N, pad, steps) in ((80, 0.002, 3000), (140, 0.003, 3000), (200, 0.003, 2000)):
        b = polish(b[1], T, N, steps, pad, seed=N, cells=cells, disj=disj)
        print('N', N, 'pad', pad, 'bad', b[0], flush=True)
    rp = rationalise(b[1])
    J = {'T_deg': str(Fr(T).limit_denominator(1000)), 'provenance': 'float SA discovery (flt_cover_sa / flt_cover_disj) + margin polish (flt_make_witness), rationalised to 1e-5',
         'pinwheels': [{'cell': (list(cells[i]) if cells else None), 'u': str(u), 'v': str(v), 'tau': str(tau)} for i, (u, v, tau) in enumerate(rp)]}
    json.dump(J, open(out, 'w'), indent=1)
    print('wrote', out)
