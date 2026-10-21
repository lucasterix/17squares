"""HEURISTIC: for a weight (LP result), max W-deficit over squares that MISS a given phase p* (corner or
centre of Pi), versus the overall max deficit.  Discovery only."""
import sys, json, math, random
from flt_lib import *
import flt_wopt2 as W2
def restricted_min(g, idx, no, sizes, p, T, pstar, trials=300, seed=1):
    rnd = random.Random(seed); best = (9, None)
    s = g.s
    for _ in range(trials):
        t = rnd.uniform(0.5*T, T) * rnd.choice([1, -1]); tr = math.radians(t)
        eps = s*(math.cos(abs(tr)) + math.sin(abs(tr))) - 1
        if eps <= 0: continue
        al = rnd.uniform(-eps/2, eps/2); be = rnd.uniform(-eps/2, eps/2)
        def centre(t, al, be):
            tr = math.radians(t); c = math.cos(tr); sn = math.sin(tr)
            return (pstar[0] + s/2 + al*c - be*sn + s, pstar[1] + s/2 + al*sn + be*c + s)
        cx, cy = centre(t, al, be)
        v = W2.val(p, W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
        st = eps/8; tt = 0.3
        while st > 1e-5:
            imp = False
            for da, db, dt in ((st,0,0),(-st,0,0),(0,st,0),(0,-st,0),(0,0,tt),(0,0,-tt)):
                nt = t + dt
                if abs(nt) > T: continue
                ntr = math.radians(abs(nt)); ne = s*(math.cos(ntr)+math.sin(ntr)) - 1
                na, nb = al + da, be + db
                if abs(na) > ne/2 or abs(nb) > ne/2: continue
                cx2, cy2 = centre(nt, na, nb)
                nv = W2.val(p, W2.payoff_vec(g, idx, no, sizes, nt, cx2, cy2))
                if nv < v: v, al, be, t, imp = nv, na, nb, nt, True
            if not imp: st /= 2; tt /= 2
        if v < best[0]: best = (v, (t, al, be))
    return best
if __name__ == '__main__':
    fn, i = sys.argv[1], int(sys.argv[2])
    R = json.load(open(fn))[i]; m = R['m']; T = R['T']
    g, keys, idx, no, sizes = W2.setup(m, 3937/4000)
    p = [R['x'][k]*sizes[k] for k in range(no)]
    br = W2.best_responses(g, idx, no, sizes, p, T)
    print('T', T, 'overall min I_W', round(br[0][0], 5), '-> M_max', round(1 - br[0][0], 5))
    d, s = g.d, g.s; mid = (d + s)/2
    for name, ps in (('corner', (d, d)), ('centre', (mid, mid)), ('edge-mid', (mid, d))):
        b = restricted_min(g, idx, no, sizes, p, T, ps)
        print(name, 'restricted min I_W', round(b[0], 5), '-> deficit', round(1 - b[0], 5), b[1])
