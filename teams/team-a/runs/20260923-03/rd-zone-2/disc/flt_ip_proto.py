"""HEURISTIC prototype (floats, sampled patterns): is the key-grid pinwheel IP infeasible?
Patterns of pinwheels on an n x n key grid of B; DFS 'cover first uncovered point' with a
co-coverability lower bound.  Discovery only; NOT a proof (patterns are sampled, not dominated)."""
import sys, math, time
from flt_cover_sa import contrib, h, zhalf
def patterns(T, n, dz, dt):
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
                p = tuple(contrib((u, v, t), pts))
                if max(p) == 1: P.add(p)
    return pts, list(P)
def reduce_dom(P):
    P = sorted(P, key=lambda p: -sum(p))
    keep = []
    for p in P:
        dominated = False
        for q in keep:
            if all(a <= b for a, b in zip(p, q)): dominated = True; break
        if not dominated: keep.append(p)
    return keep
def search(P, K, budget=9, limit=5e6):
    cover = [[i for i, p in enumerate(P) if p[j] == 1] for j in range(K)]
    nodes = [0]; found = [None]
    def lb(S, allowed):
        need = [j for j in range(K) if S[j] < 1]
        if not need: return 0
        need.sort(key=lambda j: S[j])
        chosen = []; tot = 0
        for j in need:
            ok = True
            for c in chosen:
                if any(allowed[i] and P[i][j] == 1 and P[i][c] == 1 for i in cover[j]): ok = False; break
            if ok: chosen.append(j); tot += 1 - S[j]
        return max(tot, max(1 - S[j] for j in need))
    def rec(S, k, allowed, chosen):
        nodes[0] += 1
        if nodes[0] > limit or found[0]: return
        need = [j for j in range(K) if S[j] < 1]
        if not need: found[0] = list(chosen); return
        if k + lb(S, allowed) > budget: return
        jstar = min(need, key=lambda j: (sum(1 for i in cover[j] if allowed[i]), S[j]))
        cands = [i for i in cover[jstar] if allowed[i]]
        allowed2 = list(allowed)
        for i in cands:
            rec([a + b for a, b in zip(S, P[i])], k + 1, allowed2, chosen + [i])
            allowed2 = list(allowed2); allowed2[i] = False
            if found[0]: return
    rec([0]*K, 0, [True]*len(P), [])
    return found[0], nodes[0]
if __name__ == '__main__':
    T = float(sys.argv[1]); n = int(sys.argv[2]); dz = float(sys.argv[3]); dt = float(sys.argv[4])
    t0 = time.time()
    pts, P = patterns(T, n, dz, dt)
    print('raw patterns', len(P), time.time() - t0, flush=True)
    P = reduce_dom(P)
    print('non-dominated', len(P), time.time() - t0, flush=True)
    res, nodes = search(P, len(pts))
    print('T', T, 'n', n, 'found' if res else 'NOT found', 'nodes', nodes, time.time() - t0)
    if res: print([P[i] for i in res][:2])
