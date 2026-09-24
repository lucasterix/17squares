"""HEURISTIC (run 04): mixed-objective D4 weight design, robust version.
max_p sum_g c_g min_{q in g} P_q.p  equals the plain game over PRODUCT columns
(q_1, ..., q_G) with payoff sum_g c_g P_{q_g}; solved with the (nondegenerate) packing LP of
../../disc/flt_lp.py.  Oracle: mixlp2.br (full-quadrant grid; n = 16 early, 24 later, 36 final).
Discovery only; certificates are the evidence."""
import sys, json, math, random, itertools
sys.path.insert(0, '../../disc')
import flt_wopt2 as W2
from flt_lp import simplex_max_packing
from mixlp2 import br

def optimise(m, s, groups, rounds=60, verbose=True):
    g, keys, idx, no, sizes = W2.setup(m, s)
    o = g.d + g.h / 2; rnd = random.Random(1)
    cols = [[] for _ in groups]
    for gi, (Tg, cg) in enumerate(groups):
        for _ in range(12):
            t = Tg * rnd.choice([1.0, 1.0, 0.8, 0.6]); cx = o + rnd.random() * g.s / 2; cy = o + rnd.random() * g.s / 2
            cols[gi].append(W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
    G = len(groups); stage = 0; hist = []
    for r in range(rounds):
        prods = []
        for combo in itertools.product(*[range(len(c)) for c in cols]):
            v = [0.0] * no
            for gi, qi in enumerate(combo):
                cg = groups[gi][1]; P = cols[gi][qi]
                for k in range(no): v[k] += cg * P[k]
            prods.append(v)
        opt, z, y = simplex_max_packing(prods)
        val = 1.0 / opt; p = [yy * val for yy in y]
        mg = [min(W2.val(p, P) for P in cols[gi]) for gi in range(G)]
        n = (16, 24, 36)[stage]
        truem = []
        for gi, (Tg, cg) in enumerate(groups):
            bb = br(g, idx, no, sizes, p, Tg, n=n, keep=6)
            truem.append(min(mg[gi], bb[0][0]))
            for v0, t, cx, cy in bb[:4]: cols[gi].append(W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
        truev = sum(groups[gi][1] * truem[gi] for gi in range(G))
        gap = val - truev
        hist.append((val, truev, p))
        if verbose: print(f"  round {r} (n={n}): LP {val:.5f} m={[round(v,5) for v in mg]} true m={[round(v,5) for v in truem]} true~{truev:.5f} ncols={[len(c) for c in cols]}", flush=True)
        if gap < 1.5e-3:
            if stage == 2: break
            stage += 1
    best = max(hist, key=lambda h: h[1])
    p = best[2]
    xw = [p[k] / sizes[k] for k in range(no)]
    return {'m': m, 's': s, 'groups': groups, 'keys': [list(k) for k in keys], 'x': xw, 'lp_value': best[0], 'true_value': best[1], 'm_g': truem}

if __name__ == '__main__':
    m = int(sys.argv[1]); s = eval(sys.argv[2]); groups = json.loads(sys.argv[3]); out = sys.argv[4]
    r = optimise(m, s, groups)
    print(f"m={m} groups={groups}: LP {r['lp_value']:.5f} best true~{r['true_value']:.5f}", flush=True)
    json.dump(r, open(out, 'w'))
