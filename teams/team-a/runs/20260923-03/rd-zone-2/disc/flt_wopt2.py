"""HEURISTIC: optimise a D4 orbit weight to maximise min_{|t|<=T, all centres} I_W (plain game),
by column generation with an exact-in-floats LP (flt_lp).  Discovery only."""
import sys, json, math, random
from flt_lib import *
from flt_lp import simplex_max_packing

def setup(m, s):
    g = Grid(s=s, m=m); keys, idx = orbits(m); no = len(keys)
    sizes = [0.0] * no
    for c, o in idx.items(): sizes[o] += 1.0 / (m * m)
    return g, keys, idx, no, sizes

def payoff_vec(g, idx, no, sizes, t, cx, cy):
    v = orbit_vec(g, idx, no, t, cx, cy)
    return [v[o] / sizes[o] for o in range(no)]

def val(p, P): return sum(a * b for a, b in zip(p, P))

def best_responses(g, idx, no, sizes, p, T, ngrid=12, nt=4, keep=6):
    o = g.d + g.h / 2
    cands = []
    tl = sorted(set([T] + [T * k / nt for k in range(1, nt)]))
    for t in tl:
        for i in range(ngrid + 1):
            for j in range(ngrid + 1):
                cx = o + (g.s / 2) * i / ngrid; cy = o + (g.s / 2) * j / ngrid
                cands.append((val(p, payoff_vec(g, idx, no, sizes, t, cx, cy)), t, cx, cy))
    # special symmetric points (band centre, gap centre, edge midpoints) on a fine tilt list
    for k in range(1, 41):
        t = T * k / 40
        for (cx, cy) in ((o, o), (o + g.s / 2, o + g.s / 2), (o + g.s / 2, o), (o, o + g.s / 2)):
            cands.append((val(p, payoff_vec(g, idx, no, sizes, t, cx, cy)), t, cx, cy))
    cands.sort()
    out = []
    for v0, t, cx, cy in cands[:keep]:
        step = g.s / ngrid / 2; tstep = T / nt / 2
        while step > 1e-5:
            imp = False
            for dx, dy, dt in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (step, step, 0), (-step, -step, 0),
                               (step, -step, 0), (-step, step, 0), (0, 0, tstep), (0, 0, -tstep)):
                nt_ = min(T, max(0.0, t + dt))
                v = val(p, payoff_vec(g, idx, no, sizes, nt_, cx + dx, cy + dy))
                if v < v0 - 1e-13: v0, cx, cy, t, imp = v, cx + dx, cy + dy, nt_, True
            if not imp: step /= 2; tstep /= 2
        out.append((v0, t, cx, cy))
    out.sort()
    return out

def optimise(m, s, T, rounds=30, init_cols=None, verbose=True):
    g, keys, idx, no, sizes = setup(m, s)
    cols = []; meta = []
    o = g.d + g.h / 2
    rnd = random.Random(0)
    for _ in range(40):
        t = T * rnd.choice([1.0, 1.0, 0.8, 0.6]); cx = o + rnd.random() * g.s / 2; cy = o + rnd.random() * g.s / 2
        cols.append(payoff_vec(g, idx, no, sizes, t, cx, cy)); meta.append((t, cx, cy))
    p = [sizes[k] for k in range(no)]   # uniform
    hist = []
    for r in range(rounds):
        opt, z, y = simplex_max_packing(cols)
        v = 1.0 / opt; p = [yy * v for yy in y]
        br = best_responses(g, idx, no, sizes, p, T)
        hist.append((v, br[0][0]))
        if verbose: print(f"  round {r}: LP value {v:.5f}, best response {br[0][0]:.5f} at t={br[0][1]:.3f}", flush=True)
        for v0, t, cx, cy in br:
            cols.append(payoff_vec(g, idx, no, sizes, t, cx, cy)); meta.append((t, cx, cy))
        if v - br[0][0] < 2e-4:
            # verification scan on a fine grid (quadrant incl. boundary) x tilts; add worst columns
            o = g.d + g.h / 2; scan = []
            for t in [T * k / 8 for k in range(4, 9)]:
                for i in range(33):
                    for j in range(33):
                        cx = o + (g.s / 2) * i / 32; cy = o + (g.s / 2) * j / 32
                        scan.append((val(p, payoff_vec(g, idx, no, sizes, t, cx, cy)), t, cx, cy))
            scan.sort()
            if verbose: print(f"  scan min {scan[0][0]:.5f} vs LP {v:.5f}", flush=True)
            if scan[0][0] >= v - 5e-4: break
            for v0, t, cx, cy in scan[:20]:
                cols.append(payoff_vec(g, idx, no, sizes, t, cx, cy)); meta.append((t, cx, cy))
            continue
    x = [p[k] / sizes[k] for k in range(no)]
    return {'m': m, 's': s, 'T': T, 'keys': [list(k) for k in keys], 'x': x, 'lp_value': v, 'br_value': br[0][0],
            'support': [(meta[q], z[q] / opt) for q in range(len(z)) if z[q] > 1e-9]}

if __name__ == '__main__':
    m = int(sys.argv[1]); s = eval(sys.argv[2]); Ts = [float(v) for v in sys.argv[3].split(',')]
    out = sys.argv[4]
    res = []
    for T in Ts:
        r = optimise(m, s, T)
        print(f"m={m} s={s:.5f} T={T}: LP {r['lp_value']:.5f} true-ish min {r['br_value']:.5f}", flush=True)
        res.append(r)
    json.dump(res, open(out, 'w'))
