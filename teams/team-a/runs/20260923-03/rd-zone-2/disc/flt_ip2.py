"""HEURISTIC prototype v2 (floats, sampled patterns, bitset dominance) for the key-grid pinwheel IP.
Pattern = (P1 mask: points with +1, M mask: points with -1).  q dominates p iff q.P1 >= p.P1 and
q.M <= p.M (as sets).  DFS: cover the most constrained deficient point.  Discovery only."""
import sys, math, time, pickle
from flt_cover_sa import contrib, h, zhalf
def sample(T, n, dz, dt):
    R = zhalf(T)
    pts = [(-h/2 + h*i/(n-1), -h/2 + h*j/(n-1)) for i in range(n) for j in range(n)]
    P = set()
    nz = int(2*R/dz) + 1; nt = int(2*T/dt) + 1
    for a in range(nz):
        u = -R + 2*R*a/(nz-1)
        for b in range(nz):
            v = -R + 2*R*b/(nz-1)
            for c in range(nt):
                t = -T + 2*T*c/(nt-1)
                p = contrib((u, v, t), pts)
                P1 = 0; M = 0
                for j, x in enumerate(p):
                    if x == 1: P1 |= 1 << j
                    elif x == -1: M |= 1 << j
                if P1: P.add((P1, M))
    return pts, list(P)
def dominance(P, K):
    # group by P1: keep minimal M sets
    grp = {}
    for P1, M in P: grp.setdefault(P1, []).append(M)
    cand = []
    for P1, Ms in grp.items():
        Ms = sorted(set(Ms), key=lambda m: bin(m).count('1'))
        keep = []
        for m in Ms:
            if not any((k & ~m) == 0 for k in keep): keep.append(m)
        cand += [(P1, m) for m in keep]
    # across groups: p dominated if exists q with q.P1 superset (strict) and q.M subset
    idx = [[] for _ in range(K)]
    for i, (P1, M) in enumerate(cand):
        for j in range(K):
            if P1 >> j & 1: idx[j].append(i)
    out = []
    for i, (P1, M) in enumerate(cand):
        js = [j for j in range(K) if P1 >> j & 1]
        jr = min(js, key=lambda j: len(idx[j]))
        dom = False
        for k in idx[jr]:
            if k == i: continue
            Q1, QM = cand[k]
            if (P1 & ~Q1) == 0 and (QM & ~M) == 0 and (Q1 != P1 or QM != M): dom = True; break
        if not dom: out.append((P1, M))
    return out
def search(P, K, budget=9, limit=2e7, tlimit=1200):
    t0 = time.time()
    cov = [[i for i, (P1, M) in enumerate(P) if P1 >> j & 1] for j in range(K)]
    vec = [[(1 if P1 >> j & 1 else (-1 if M >> j & 1 else 0)) for j in range(K)] for (P1, M) in P]
    nodes = [0]; found = [None]; aborted = [False]
    def lb(S, allowed):
        need = sorted([j for j in range(K) if S[j] < 1], key=lambda j: S[j])
        chosen = []; tot = 0
        for j in need:
            if all(not any(allowed[i] and vec[i][c] == 1 for i in cov[j]) for c in chosen):
                chosen.append(j); tot += 1 - S[j]
        return tot
    def rec(S, k, allowed, chosen):
        nodes[0] += 1
        if nodes[0] > limit or time.time() - t0 > tlimit: aborted[0] = True; return
        need = [j for j in range(K) if S[j] < 1]
        if not need: found[0] = list(chosen); return
        if k + lb(S, allowed) > budget: return
        jstar = min(need, key=lambda j: (sum(1 for i in cov[j] if allowed[i]), S[j]))
        cands = [i for i in cov[jstar] if allowed[i]]
        al = list(allowed)
        for i in cands:
            rec([a + b for a, b in zip(S, vec[i])], k + 1, al, chosen + [i])
            if found[0] or aborted[0]: return
            al = list(al); al[i] = False
    rec([0]*K, 0, [True]*len(P), [])
    return found[0], nodes[0], aborted[0]
if __name__ == '__main__':
    T = float(sys.argv[1]); n = int(sys.argv[2]); dz = float(sys.argv[3]); dt = float(sys.argv[4])
    t0 = time.time()
    pts, P = sample(T, n, dz, dt)
    print('raw', len(P), round(time.time()-t0,1), flush=True)
    P = dominance(P, len(pts))
    print('non-dominated', len(P), round(time.time()-t0,1), flush=True)
    pickle.dump((T, n, dz, dt, pts, P), open(f'ip2_T{T}_n{n}.pkl', 'wb'))
    res, nodes, ab = search(P, len(pts))
    print('T', T, 'n', n, 'FOUND' if res else ('ABORTED' if ab else 'INFEASIBLE(sampled)'), 'nodes', nodes, round(time.time()-t0,1), flush=True)
