"""HEURISTIC float LP tools (dense simplex, Bland's rule).  Discovery only."""
def simplex_max_packing(P, iters=100000, eps=1e-12):
    """max sum_q z_q  s.t.  sum_q P[q][o] z_q <= 1 (o = 0..no-1),  z >= 0;  all P >= 0.
    Returns (opt, z list, y list) with y the optimal dual (covering) prices."""
    nq = len(P); no = len(P[0])
    # tableau rows: constraints o; columns: z_0..z_{nq-1}, slack_0..slack_{no-1}, rhs
    nc = nq + no
    T = [[P[q][o] for q in range(nq)] + [1.0 if k == o else 0.0 for k in range(no)] + [1.0] for o in range(no)]
    obj = [-1.0] * nq + [0.0] * no + [0.0]
    basis = [nq + o for o in range(no)]
    for it in range(iters):
        # entering: most negative reduced cost (Dantzig), fall back to Bland on ties
        e = min(range(nc), key=lambda j: obj[j])
        if obj[e] >= -eps: break
        best = None
        for r in range(no):
            a = T[r][e]
            if a > eps:
                ratio = T[r][-1] / a
                if best is None or ratio < best[0] - 1e-15 or (abs(ratio - best[0]) <= 1e-15 and basis[r] < basis[best[1]]):
                    best = (ratio, r)
        if best is None: raise RuntimeError('unbounded')
        r = best[1]; piv = T[r][e]
        T[r] = [v / piv for v in T[r]]
        for rr in range(no):
            if rr != r and T[rr][e] != 0:
                f = T[rr][e]; row = T[r]
                T[rr] = [a - f * b for a, b in zip(T[rr], row)]
        if obj[e] != 0:
            f = obj[e]; row = T[r]
            obj = [a - f * b for a, b in zip(obj, row)]
        basis[r] = e
    z = [0.0] * nq
    for r, b in enumerate(basis):
        if b < nq: z[b] = T[r][-1]
    y = [obj[nq + o] for o in range(no)]
    return obj[-1], z, y
