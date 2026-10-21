"""HEURISTIC (run 04): mixed-objective D4 weight design (as mixlp.py) with a STRONGER best-response
oracle: full-quadrant grid n x n (n = 24 by default) at tilts T, 0.9T, 0.75T, 0.5T plus the special
symmetric points on a fine tilt list, and local descents from the 8 best points; a final
verification scan at n = 36.  Discovery only."""
import sys, json, math, random
sys.path.insert(0, '../../disc')
import flt_wopt2 as W2
from mixlp import simplex_max

def br(g, idx, no, sizes, p, T, n=24, keep=8, tl=None):
    o = g.d + g.h / 2; cands = []
    tl = tl or sorted(set([T, 0.9 * T, 0.75 * T, 0.5 * T]))
    for t in tl:
        for i in range(n + 1):
            for j in range(n + 1):
                cx = o + g.s / 2 * i / n; cy = o + g.s / 2 * j / n
                cands.append((W2.val(p, W2.payoff_vec(g, idx, no, sizes, t, cx, cy)), t, cx, cy))
    for k in range(1, 21):
        t = T * k / 20
        for (cx, cy) in ((o, o), (o + g.s / 2, o + g.s / 2), (o + g.s / 2, o), (o, o + g.s / 2)):
            cands.append((W2.val(p, W2.payoff_vec(g, idx, no, sizes, t, cx, cy)), t, cx, cy))
    cands.sort(); out = []
    for v0, t, cx, cy in cands[:keep]:
        step = g.s / n / 2; tstep = T / 16
        while step > 1e-5:
            imp = False
            for dx, dy, dt in ((step, 0, 0), (-step, 0, 0), (0, step, 0), (0, -step, 0), (step, step, 0), (-step, -step, 0),
                               (step, -step, 0), (-step, step, 0), (0, 0, tstep), (0, 0, -tstep)):
                nt = min(T, max(0.0, t + dt))
                v = W2.val(p, W2.payoff_vec(g, idx, no, sizes, nt, cx + dx, cy + dy))
                if v < v0 - 1e-13: v0, cx, cy, t, imp = v, cx + dx, cy + dy, nt, True
            if not imp: step /= 2; tstep /= 2
        out.append((v0, t, cx, cy))
    out.sort(); return out

def optimise(m, s, groups, rounds=60, verbose=True):
    g, keys, idx, no, sizes = W2.setup(m, s)
    o = g.d + g.h / 2; rnd = random.Random(1)
    cols = [[] for _ in groups]
    for gi, (Tg, cg) in enumerate(groups):
        for _ in range(30):
            t = Tg * rnd.choice([1.0, 1.0, 0.8, 0.6]); cx = o + rnd.random() * g.s / 2; cy = o + rnd.random() * g.s / 2
            cols[gi].append(W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
    G = len(groups); final = False
    for r in range(rounds):
        c = [0.0] * no + [cg for (_, cg) in groups]
        A = []; b = []
        for gi in range(G):
            for P in cols[gi]:
                A.append([-v for v in P] + [1.0 if k == gi else 0.0 for k in range(G)]); b.append(0.0)
        A.append([1.0] * no + [0.0] * G); b.append(1.0)
        val, x = simplex_max(c, A, b)
        p = x[:no]; mg = x[no:]
        gaps = []; truem = []
        for gi, (Tg, cg) in enumerate(groups):
            bb = br(g, idx, no, sizes, p, Tg, n=(36 if final else 24))
            gaps.append(mg[gi] - bb[0][0]); truem.append(min(mg[gi], bb[0][0]))
            for v0, t, cx, cy in bb: cols[gi].append(W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
        truev = sum(cg * truem[gi] for gi, (_, cg) in enumerate(groups))
        if verbose: print(f"  round {r}{' (final scan)' if final else ''}: LP {val:.5f} m={[round(v,5) for v in mg]} true m={[round(v,5) for v in truem]} true~{truev:.5f}", flush=True)
        if max(gaps) < 3e-4:
            if final: break
            final = True
        else:
            final = False
    xw = [p[k] / sizes[k] for k in range(no)]
    return {'m': m, 's': s, 'groups': groups, 'keys': [list(k) for k in keys], 'x': xw, 'lp_value': val, 'm_g': mg, 'true_m': truem, 'true_value': truev}

if __name__ == '__main__':
    m = int(sys.argv[1]); s = eval(sys.argv[2]); groups = json.loads(sys.argv[3]); out = sys.argv[4]
    r = optimise(m, s, groups)
    print(f"m={m} groups={groups}: LP {r['lp_value']:.5f} true~{r['true_value']:.5f} true m={r['true_m']}", flush=True)
    json.dump(r, open(out, 'w'))
