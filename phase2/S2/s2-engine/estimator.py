"""
Tree-size estimators for the S2 cell tree (FLOAT pilot).

Stored-tree mode (validation): the exact tree from engine.dfs(store=True) is given by the
parent array (DFS order).  Because the engine is deterministic (node evaluation depends only on
the path; branching uses FBBT boxes, not the LP vertex), a dive on the stored tree is
distributed exactly like a live engine dive; this is checked by live-vs-stored dive replay
in validate.py (identical d_k sequences).

Knuth (1975): one dive from the root, at depth k the node has d_k children (feasible children),
choose one uniformly; estimate X = 1 + d_1 + d_1 d_2 + ... ; E[X] = #nodes.
The N-dive estimate is the mean of N independent X.

Chen (1992) heuristic (stratified) sampling, SS: types = (depth, bucket) where the bucket is
the number of children (a cheap 'LP-slack' proxy available at every node); one representative
per type per level, weights accumulate; unbiased; repeated N/(avg depth) probes are averaged.
"""
import numpy as np
from numba import njit


def build_children(parents):
    n = len(parents)
    par = np.asarray(parents, dtype=np.int64)
    deg = np.zeros(n, dtype=np.int64)
    for v in range(1, n):
        deg[par[v]] += 1
    ptr = np.zeros(n + 1, dtype=np.int64)
    ptr[1:] = np.cumsum(deg)
    fill = ptr[:-1].copy()
    ch = np.zeros(max(n - 1, 1), dtype=np.int64)
    for v in range(1, n):
        p = par[v]
        ch[fill[p]] = v
        fill[p] += 1
    return deg, ptr, ch


@njit(cache=True)
def _knuth_many(deg, ptr, ch, N, seed):
    np.random.seed(seed)
    out = np.empty(N)
    for t in range(N):
        v = 0
        est = 1.0
        prod = 1.0
        while deg[v] > 0:
            d = deg[v]
            prod *= d
            est += prod
            v = ch[ptr[v] + np.random.randint(d)]
        out[t] = est
    return out


def batch_seeds(seed, R):
    """well-mixed 31-bit seeds for R repeats (SeedSequence), replacing 'seed + 7919 r': with small
    consecutive-offset integer seeds the numba MT19937 streams of T3b gave 10/10 batches with the same
    sign on one synthetic tree (combined z = -3.5, p ~ 1e-3); see RESULT.md (T3b resolution)."""
    st = np.random.SeedSequence(int(seed)).generate_state(R, dtype=np.uint32)
    return [int(v) & 0x7FFFFFFF for v in st]


def knuth_estimates(deg, ptr, ch, N, R, seed=12345):
    """R independent N-dive Knuth estimates (each = mean of N single-dive values)."""
    res = np.empty(R)
    for r, sd in enumerate(batch_seeds(seed, R)):
        x = _knuth_many(deg, ptr, ch, N, sd)
        res[r] = x.mean()
    return res


def knuth_estimates_diag(deg, ptr, ch, N, R, seed=12345):
    """as knuth_estimates, plus the per-repeat SAMPLE relative variance of the single-dive values
    (var/mean^2; the wave-1 regime diagnostic) and the largest single-dive share max(X)/sum(X)."""
    res = np.empty(R); rv = np.empty(R); sh = np.empty(R)
    for r, sd in enumerate(batch_seeds(seed, R)):
        x = _knuth_many(deg, ptr, ch, N, sd)
        m = x.mean()
        res[r] = m
        rv[r] = x.var(ddof=1) / (m * m)
        sh[r] = x.max() / x.sum()
    return res, rv, sh


def exact_moments(deg, ptr, ch):
    """exact E[X] (= tree size) and E[X^2] of ONE Knuth dive, bottom-up (children have larger ids
    than parents in DFS order):  X_v = 1 + d_v X_c (c uniform among the d_v children), so
    E[X_v] = 1 + sum_c E[X_c],  E[X_v^2] = 1 + 2 sum_c E[X_c] + d_v sum_c E[X_c^2]."""
    n = len(deg)
    m1 = np.ones(n)
    m2 = np.ones(n)
    for v in range(n - 1, -1, -1):
        d = deg[v]
        if d == 0:
            continue
        cs = ch[ptr[v]:ptr[v] + d]
        s1 = m1[cs].sum()
        s2 = m2[cs].sum()
        m1[v] = 1.0 + s1
        m2[v] = 1.0 + 2.0 * s1 + d * s2
    return m1[0], m2[0]


@njit(cache=True)
def _ss_probe(deg, ptr, ch, depth_type, seed):
    """Chen's heuristic sampling, one probe.  type(v) = (depth, depth_type[v]).
    frontier holds one representative per type with weight w; estimate = sum of weights."""
    np.random.seed(seed)
    reps = np.array([0], dtype=np.int64)
    wts = np.array([1.0])
    total = 1.0
    maxtype = 64
    nexp = 0
    while reps.shape[0] > 0:
        nexp += reps.shape[0]
        # expand all representatives
        nr_v = np.empty(maxtype * 4, dtype=np.int64)
        nr_w = np.zeros(maxtype * 4)
        used = np.zeros(maxtype * 4, dtype=np.int64)
        for a in range(reps.shape[0]):
            v = reps[a]
            w = wts[a]
            for k in range(ptr[v], ptr[v] + deg[v]):
                c = ch[k]
                t = depth_type[c]
                if t >= maxtype * 4:
                    t = maxtype * 4 - 1
                total += w
                # merge into type t: reservoir with weights
                nw = nr_w[t] + w
                if used[t] == 0:
                    used[t] = 1
                    nr_v[t] = c
                    nr_w[t] = w
                else:
                    if np.random.random() < w / nw:
                        nr_v[t] = c
                    nr_w[t] = nw
        cnt = 0
        for t in range(maxtype * 4):
            if used[t]:
                cnt += 1
        reps = np.empty(cnt, dtype=np.int64)
        wts = np.empty(cnt)
        q = 0
        for t in range(maxtype * 4):
            if used[t]:
                reps[q] = nr_v[t]
                wts[q] = nr_w[t]
                q += 1
    return total, nexp


def ss_estimates(deg, ptr, ch, typ, probes, R, seed=777):
    res = np.empty(R)
    for r, sd in enumerate(batch_seeds(seed, R)):
        s = 0.0
        for k in range(probes):
            s += _ss_probe(deg, ptr, ch, typ, (sd + 100003 * k) & 0x7FFFFFFF)[0]
        res[r] = s / probes
    return res


def ss_cost(deg, ptr, ch, typ, probes=50, seed=31):
    """mean number of expanded nodes per SS probe (cost unit comparable to one node on a dive)"""
    return float(np.mean([_ss_probe(deg, ptr, ch, typ, sd)[1] for sd in batch_seeds(seed, probes)]))


def ratio_stats(est, exact):
    q = np.asarray(est) / exact
    return dict(mean=float(q.mean()), median=float(np.median(q)), q10=float(np.quantile(q, 0.1)),
                q90=float(np.quantile(q, 0.9)), min=float(q.min()), max=float(q.max()), R=len(q))
