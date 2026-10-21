"""HEURISTIC: LP game over D4 phase measures = densities on m x m cells  PLUS atoms at the corners,
edge midpoints and centre of Pi (three extra D4 orbits).  Payoff of a square = E_nu N_p(Q).
Discovery only."""
import sys, json, math, random
from flt_lib import *
from flt_lp import simplex_max_packing
import flt_wopt2 as W2
def atom_orbits(g):
    d, s = g.d, g.s; mid = (d + s) / 2
    return [[(d, d), (s, d), (d, s), (s, s)], [(mid, d), (mid, s), (d, mid), (s, mid)], [(mid, mid)]]
def Np(t, cx, cy, p, s):
    tr = math.radians(t); c = math.cos(tr); sn = math.sin(tr); n = 0
    i0 = math.floor((cx - 0.8 - p[0]) / s); j0 = math.floor((cy - 0.8 - p[1]) / s)
    for i in range(i0, i0 + 3):
        for j in range(j0, j0 + 3):
            a = p[0] + i*s - cx; b = p[1] + j*s - cy
            if abs(a*c + b*sn) < 0.5 and abs(-a*sn + b*c) < 0.5: n += 1
    return n
def payoff(g, idx, no, sizes, AO, t, cx, cy):
    v = W2.payoff_vec(g, idx, no, sizes, t, cx, cy)
    for orb in AO:
        v.append(sum(Np(t, cx, cy, p, g.s) for p in orb) / len(orb))
    return v
def best_responses(g, idx, no, sizes, AO, p, T, ngrid=14, nt=4, keep=6):
    o = g.d + g.h/2; cands = []
    tl = sorted(set([T] + [T*k/nt for k in range(1, nt)]))
    for t in tl:
        for i in range(ngrid):
            for j in range(ngrid):
                cx = o + (g.s/2)*(i+0.5)/ngrid; cy = o + (g.s/2)*(j+0.5)/ngrid
                cands.append((W2.val(p, payoff(g, idx, no, sizes, AO, t, cx, cy)), t, cx, cy))
    cands.sort(); out = []
    for v0, t, cx, cy in cands[:keep]:
        step = g.s/ngrid/2; tstep = T/nt/2
        while step > 1e-5:
            imp = False
            for dx, dy, dt in ((step,0,0),(-step,0,0),(0,step,0),(0,-step,0),(step,step,0),(-step,-step,0),(step,-step,0),(-step,step,0),(0,0,tstep),(0,0,-tstep)):
                nt_ = min(T, max(0.0, t + dt))
                v = W2.val(p, payoff(g, idx, no, sizes, AO, nt_, cx+dx, cy+dy))
                if v < v0 - 1e-13: v0, cx, cy, t, imp = v, cx+dx, cy+dy, nt_, True
            if not imp: step /= 2; tstep /= 2
        out.append((v0, t, cx, cy))
    out.sort(); return out
def optimise(m, T, rounds=14):
    g, keys, idx, no, sizes = W2.setup(m, 3937/4000)
    AO = atom_orbits(g); na = len(AO)
    rnd = random.Random(0); o = g.d + g.h/2
    cols = []
    for _ in range(40):
        t = T*rnd.choice([1.0, 1.0, 0.8, 0.6]); cx = o + rnd.random()*g.s/2; cy = o + rnd.random()*g.s/2
        cols.append(payoff(g, idx, no, sizes, AO, t, cx, cy))
    for r in range(rounds):
        opt, z, y = simplex_max_packing(cols)
        v = 1.0/opt; p = [yy*v for yy in y]
        br = best_responses(g, idx, no, sizes, AO, p, T)
        print(f"  round {r}: LP {v:.5f} br {br[0][0]:.5f} t={br[0][1]:.3f}; atom masses {[round(x,3) for x in p[no:]]}", flush=True)
        for v0, t, cx, cy in br: cols.append(payoff(g, idx, no, sizes, AO, t, cx, cy))
        if v - br[0][0] < 2e-4: break
    return {'m': m, 'T': T, 'keys': [list(k) for k in keys], 'p': p, 'lp': v, 'br': br[0][0]}
if __name__ == '__main__':
    m = int(sys.argv[1]); Ts = [float(x) for x in sys.argv[2].split(',')]; out = sys.argv[3]
    res = []
    for T in Ts:
        r = optimise(m, T); print(f"m={m} T={T}: LP {r['lp']:.5f} br {r['br']:.5f}", flush=True); res.append(r)
    json.dump(res, open(out, 'w'))
