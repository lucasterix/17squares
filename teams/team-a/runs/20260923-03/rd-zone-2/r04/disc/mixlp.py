"""HEURISTIC (run 04): design a D4 band weight for a MIXED profile objective by column generation.
Groups g = (T_g, c_g): maximise sum_g c_g * min_{squares of unsigned tilt <= T_g} I_W(Q).
Example: zone profile (y, x^8): groups (y, 1), (x, 8); exclusion needs objective > 8.
Discovery only; certificates are the evidence."""
import sys, json, math, random
sys.path.insert(0, '../../disc')
import flt_wopt2 as W2

def simplex_max(c, A, b, iters=100000, eps=1e-11):
    """max c.x s.t. A x <= b, x >= 0, b >= 0 (dense tableau; Dantzig's rule, Bland's rule after
    degenerate stalls).  Returns (value, x); raises if the iteration limit is hit."""
    m = len(A); n = len(c)
    T = [list(A[i]) + [1.0 if k == i else 0.0 for k in range(m)] + [b[i]] for i in range(m)]
    obj = [-ci for ci in c] + [0.0] * m + [0.0]
    basis = [n + i for i in range(m)]
    stall = 0
    for it in range(iters):
        if stall < 50:
            e = min(range(n + m), key=lambda j: obj[j])
            if obj[e] >= -eps: break
        else:
            e = next((j for j in range(n + m) if obj[j] < -eps), None)
            if e is None: break
        best = None
        for r in range(m):
            a = T[r][e]
            if a > eps:
                ratio = max(0.0, T[r][-1]) / a
                if best is None or ratio < best[0] - 1e-14 or (abs(ratio - best[0]) <= 1e-14 and basis[r] < basis[best[1]]):
                    best = (ratio, r)
        if best is None: raise RuntimeError('unbounded')
        stall = stall + 1 if best[0] <= 1e-14 else 0
        r = best[1]; piv = T[r][e]; T[r] = [v / piv for v in T[r]]
        for rr in range(m):
            if rr != r and T[rr][e] != 0:
                f = T[rr][e]; row = T[r]; T[rr] = [a - f * bb for a, bb in zip(T[rr], row)]
        f = obj[e]; row = T[r]; obj = [a - f * bb for a, bb in zip(obj, row)]
        basis[r] = e
    else:
        raise RuntimeError('iteration limit')
    x = [0.0] * n
    for r, bb in enumerate(basis):
        if bb < n: x[bb] = T[r][-1]
    return obj[-1], x

def optimise(m, s, groups, rounds=40, verbose=True):
    g, keys, idx, no, sizes = W2.setup(m, s)
    o = g.d + g.h / 2; rnd = random.Random(1)
    cols = [[] for _ in groups]
    for gi, (Tg, cg) in enumerate(groups):
        for _ in range(30):
            t = Tg * rnd.choice([1.0, 1.0, 0.8, 0.6]); cx = o + rnd.random() * g.s / 2; cy = o + rnd.random() * g.s / 2
            cols[gi].append(W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
    G = len(groups)
    for r in range(rounds):
        # variables: p_0..p_{no-1}, m_0..m_{G-1};  max sum c_g m_g ; m_g - P.p <= 0 ; sum p <= 1
        c = [0.0] * no + [cg for (_, cg) in groups]
        A = []; b = []
        for gi in range(G):
            for P in cols[gi]:
                A.append([-v for v in P] + [1.0 if k == gi else 0.0 for k in range(G)]); b.append(0.0)
        A.append([1.0] * no + [0.0] * G); b.append(1.0)
        val, x = simplex_max(c, A, b)
        p = x[:no]; mg = x[no:]
        gaps = []
        for gi, (Tg, cg) in enumerate(groups):
            br = W2.best_responses(g, idx, no, sizes, p, Tg)
            gaps.append(mg[gi] - br[0][0])
            for v0, t, cx, cy in br: cols[gi].append(W2.payoff_vec(g, idx, no, sizes, t, cx, cy))
        truev = sum(cg * (mg[gi] - max(0.0, gaps[gi])) for gi, (_, cg) in enumerate(groups))
        if verbose: print(f"  round {r}: LP {val:.5f} m={[round(v,5) for v in mg]} gaps={[round(v,5) for v in gaps]} true~{truev:.5f}", flush=True)
        if max(gaps) < 2e-4: break
    xw = [p[k] / sizes[k] for k in range(no)]
    return {'m': m, 's': s, 'groups': groups, 'keys': [list(k) for k in keys], 'x': xw, 'lp_value': val, 'm_g': mg, 'true_value': truev}

if __name__ == '__main__':
    m = int(sys.argv[1]); s = eval(sys.argv[2]); groups = json.loads(sys.argv[3]); out = sys.argv[4]
    r = optimise(m, s, groups)
    print(f"m={m} groups={groups}: LP {r['lp_value']:.5f} true~{r['true_value']:.5f} m_g={r['m_g']}", flush=True)
    json.dump(r, open(out, 'w'))
