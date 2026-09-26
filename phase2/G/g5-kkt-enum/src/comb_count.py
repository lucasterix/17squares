"""Exact counts of LABELED untyped candidate frameworks (k squares + 4 labelled walls) under the proven necessary
conditions of the note (VERIFIZIERT-EXAKT only after the independent re-count in comb_check.py agrees).

Object: square graph E on k labelled squares (any edge set) and for each square a wall set among the 9 sets possible
for L >= 2 (a unit square has width <= sqrt2 < 2, so it never touches two opposite walls):
  {}, {L}, {B}, {R}, {T}, {L,B}, {B,R}, {R,T}, {T,L}.
Conditions (all squares are stressed; stress = vertex stress):
  A: square graph connected                       (Prop. global (d))
  B: every square has degree >= 2 in H_W          (Prop. cut + Prop. local (a))
  C: for every square j, every other square is joined to W in H_W - j (no square cut vertex; Prop. cut)
  D: used walls closed under 'opposite' and nonempty: union in {LR, BT, LRBT}   (Prop. global (c) with one component)
  E: Euler bound for the planar graph squares + 4 walls + wall 4-cycle: |E| + #wall edges + 4 <= 3(k+4) - 6
Usage: python comb_count.py kmax
"""
import sys, json, time
import numpy as np
from numba import njit

WALLSETS = [0, 1, 2, 4, 8, 3, 6, 12, 9]   # L=1,B=2,R=4,T=8
VALID_UNION = (5, 10, 15)


def wall_tables(kmax):
    """cnt[t][e][U]: number of ordered assignments of nonempty allowed wall sets to t squares with e wall edges, union U."""
    emax = 2 * kmax
    cnt = np.zeros((kmax + 1, emax + 1, 16), np.int64)
    cnt[0, 0, 0] = 1
    for t in range(1, kmax + 1):
        for e in range(emax + 1):
            for U in range(16):
                c = cnt[t - 1, e, U]
                if c == 0:
                    continue
                for w in WALLSETS[1:]:
                    ne = e + bin(w).count('1')
                    cnt[t, ne, U | w] += c
    return cnt


@njit(cache=True)
def popcount(x):
    c = 0
    while x:
        x &= x - 1
        c += 1
    return c


@njit(cache=True)
def connected_mask(adj, k, mask):
    """is the vertex set 'mask' (bitmask over k vertices) connected in the graph adj (bitmask rows)?"""
    if mask == 0:
        return True
    start = 0
    while not (mask >> start) & 1:
        start += 1
    seen = 1 << start
    frontier = seen
    while frontier:
        nf = 0
        m = frontier
        while m:
            v = 0
            while not (m >> v) & 1:
                v += 1
            m &= ~(1 << v)
            nf |= adj[v] & mask
        nf &= ~seen
        seen |= nf
        frontier = nf
    return seen == mask


@njit(cache=True)
def run_k(k, pairs_i, pairs_j, tabAll, tabD, tabE, tabDE):
    """tabX[t, budget] = number of wall assignments on a fixed support of size t passing X, with the Euler budget
    'budget' = max #wall edges (tabAll/tabD ignore the budget: column 0 used)."""
    npairs = pairs_i.shape[0]
    full = (1 << k) - 1
    # results: index by condition set bits (A=1,B=2,C=4,D=8,E=16) -> count
    res = np.zeros(32, np.int64)
    adj = np.zeros(k + 1, np.int64)
    for em in range(1 << npairs):
        for v in range(k + 1):
            adj[v] = 0
        ne = 0
        for p in range(npairs):
            if (em >> p) & 1:
                a = pairs_i[p]; b = pairs_j[p]
                adj[a] |= 1 << b
                adj[b] |= 1 << a
                ne += 1
        condA = connected_mask(adj, k, full)
        budget = 3 * k + 2 - ne   # max number of wall edges allowed by Euler
        for T in range(1 << k):
            t = popcount(T)
            # condition B: deg_E(i) + [i in T] >= 2
            condB = True
            for i in range(k):
                d = popcount(adj[i]) + ((T >> i) & 1)
                if d < 2:
                    condB = False
                    break
            # condition C: no square cut vertex in H_W (W = vertex k adjacent to T)
            condC = True
            if T != 0:
                adjW = adj.copy()
                adjW[k] = T
                for i in range(k):
                    if (T >> i) & 1:
                        adjW[i] |= 1 << k
                allm = full | (1 << k)
                for j in range(k):
                    rest = allm & ~(1 << j)
                    # component structure of H_W - j restricted to vertices that exist
                    if not connected_mask(adjW, k + 1, rest):
                        condC = False
                        break
            else:
                condC = (k == 1)   # no wall at all: every square is separated from W
            # wall-assignment counts on support T
            nall = tabAll[t, 0]
            nD = tabD[t, 0]
            if budget < 0:
                nE = 0
                nDE = 0
            else:
                bb = budget if budget < tabE.shape[1] else tabE.shape[1] - 1
                nE = tabE[t, bb]
                nDE = tabDE[t, bb]
            for S in range(32):
                if (S & 1) and not condA:
                    continue
                if (S & 2) and not condB:
                    continue
                if (S & 4) and not condC:
                    continue
                if (S & 8) and (S & 16):
                    res[S] += nDE
                elif S & 8:
                    res[S] += nD
                elif S & 16:
                    res[S] += nE
                else:
                    res[S] += nall
    return res


def main():
    kmax = int(sys.argv[1])
    cnt = wall_tables(kmax)
    emax = cnt.shape[1] - 1
    out = {}
    for k in range(1, kmax + 1):
        t0 = time.process_time()
        tabAll = np.zeros((k + 1, 1), np.int64)
        tabD = np.zeros((k + 1, 1), np.int64)
        tabE = np.zeros((k + 1, emax + 1), np.int64)
        tabDE = np.zeros((k + 1, emax + 1), np.int64)
        for t in range(k + 1):
            tabAll[t, 0] = cnt[t].sum()
            tabD[t, 0] = sum(cnt[t, :, U].sum() for U in VALID_UNION)
            for b in range(emax + 1):
                tabE[t, b] = cnt[t, :b + 1, :].sum()
                tabDE[t, b] = sum(cnt[t, :b + 1, U].sum() for U in VALID_UNION)
        pi = np.array([i for i in range(k) for j in range(i + 1, k)], np.int64)
        pj = np.array([j for i in range(k) for j in range(i + 1, k)], np.int64)
        res = run_k(k, pi, pj, tabAll, tabD, tabE, tabDE)
        names = {}
        for S in range(32):
            nm = ''.join(c for b, c in zip((1, 2, 4, 8, 16), 'ABCDE') if S & b) or 'none'
            names[nm] = int(res[S])
        out[k] = dict(counts=names, cpu=time.process_time() - t0)
        print(k, 'none', names['none'], 'A', names['A'], 'AB', names['AB'], 'ABC', names['ABC'], 'ABCD', names['ABCD'],
              'ABCDE', names['ABCDE'], 'cpu %.1f' % out[k]['cpu'], flush=True)
    json.dump(out, open('../out/comb_counts.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
