"""DISCOVERY ONLY (floats): refined system + DENSE FIXED GAP PROBES, decided by B&B with shaving.
In gap k (strictly between L_k and L_{k+1} for every phase c) at a fixed point s:
   H*a_k + sum_T lb_T(s) <= V,   lb_T(s) = max(g(W, max offset), R if {L_k, L_{k+1}} <= J(T)).
Sound: the a_k A squares on the pair have K_H containing the segment; a T whose J contains both
lines has K_R containing the segment (windows are intervals).
usage: python refined_dense_float.py M [chunk nchunks] [fractions...]"""
import sys, time
import refined_m6_float as RF
import refined_gap_float as G
import refined_shave_float as RS

V = RF.V
FRACS = [1 / 32, 1 / 8, 1 / 4, 1 / 2, 3 / 4, 7 / 8, 31 / 32]
PROBES = []
for k in range(7):
    lo, hi = RF.LINT[k][1], RF.LINT[k + 1][0]
    PROBES.append([lo + (hi - lo) * f for f in FRACS])

_base_dead = RS.dead_box


def dead_box(bx, Js, a, nA):
    if _base_dead(bx, Js, a, nA):
        return True
    for k in range(7):
        both = [(k in J and k + 1 in J) for J in Js]
        for s in PROBES[k]:
            tot = RF.H * a[k]
            for i in range(len(Js)):
                v = G.point_lb(bx[i], s, s)
                if both[i] and v < RF.R:
                    v = RF.R
                tot += v
            if tot > V:
                return True
    return False


RS.dead_box = dead_box      # decide() and shave() use the extended test

if __name__ == '__main__':
    m = int(sys.argv[1])
    chunk, nch = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    pats = RS.patterns(m)
    t0 = time.time(); stats = {}; tot_nodes = 0; maxn = 0
    for idx, p in enumerate(pats):
        if idx % nch != chunk:
            continue
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in G.pair_avecs(p['caps'], 17 - m):
            res, bx, nodes = RS.decide(Js, a)
            tot_nodes += nodes; maxn = max(maxn, nodes)
            stats[res] = stats.get(res, 0) + 1
            if res != 'INFEASIBLE':
                print(res, idx, [[RS.C.NAMES[j] for j in J] for J in Js], a, nodes,
                      ['%.5f' % ((l + h) / 2) for l, h in bx], flush=True)
    print('dense m', m, 'patterns', len(pats), 'chunk', chunk, nch, stats, 'nodes', tot_nodes, 'max', maxn,
          'secs', round(time.time() - t0), flush=True)
