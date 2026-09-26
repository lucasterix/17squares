"""FLOAT validation on the 194 n=17 basins: random vertex stresses are connected (Prop global(d)), have no square cut
vertex in H_W (Prop cut), satisfy m <= 3s+1 with independent rows (Prop vertex) and the stress budget (Prop budget)."""
import json, math
import numpy as np
import frame
d = json.load(open('../data/basins_all.json'))
rng = np.random.default_rng(7)
bad = dict(conn=0, cut=0, indep=0, count=0, budget=0, vw=0)
tot = 0
for b in d:
    P = np.array(b['sq']); L = b['L']; n = len(P)
    rows, A = frame.build(P, L, 1e-7)
    e = frame.e_full(n)
    sels = frame.selections(rows)
    cols = np.arange(len(rows))
    if sels:
        vvrows = set(q for _, pcs in sels for pc in pcs for q in pc)
        base = [q for q in cols if q not in vvrows]
        import itertools
        for cmb in itertools.product(*[range(len(pcs)) for _, pcs in sels]):
            cc = list(base)
            for (key, pcs), ch in zip(sels, cmb):
                cc += pcs[ch]
            if frame.lp_feas(A, e, np.array(sorted(cc)))[0]:
                cols = np.array(sorted(cc)); break
    for rep in range(3):
        lam = frame.vertex_stress(A, e, cols, rng)
        if lam is None:
            continue
        tot += 1
        S = np.where(lam > 1e-10)[0]
        sq = sorted(set(i for q in S for i in rows[q]['sq']))
        adj = {i: set() for i in sq}
        hw = {i: set() for i in sq}; hw['W'] = set()
        for q in S:
            r = rows[q]
            if r['kind'] == 'pair':
                a, c = r['sq']; adj[a].add(c); adj[c].add(a); hw[a].add(c); hw[c].add(a)
            else:
                i = r['sq'][0]; hw[i].add('W'); hw['W'].add(i)
        if len(frame.components(sq, adj)) != 1:
            bad['conn'] += 1
        aps = frame.articulation_points(list(hw.keys()), hw)
        if any(a != 'W' for a in aps):
            bad['cut'] += 1
        cv = sq + [n + i for i in sq] + [2 * n + i for i in sq] + [3 * n]
        if np.linalg.matrix_rank(A[np.ix_(cv, S)], tol=1e-9) != len(S):
            bad['indep'] += 1
        if len(S) > 3 * len(sq) + 1:
            bad['count'] += 1
        sp = sum(lam[q] for q in S if rows[q]['kind'] == 'pair')
        if not (2 * (L - math.sqrt(2)) / (1 + math.sqrt(2)) - 1e-9 <= sp <= L - 1 + 1e-9):
            bad['budget'] += 1
        dk = frame.cc.dil_weights(P, L, rows)
        err = abs(lam[S] @ dk[S] - L)
        bad['vw_max'] = max(bad.get('vw_max', 0.0), float(err))
        if err > 1e-8:
            bad['vw'] += 1
            bad['vw_lam_max'] = float(lam.max())
print('vertex stresses tested', tot, 'violations', bad)
