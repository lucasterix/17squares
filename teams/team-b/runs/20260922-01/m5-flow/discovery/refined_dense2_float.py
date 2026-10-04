"""DISCOVERY ONLY (floats): dense fixed gap probes with WALL-AWARE probe lower bounds
(the probe point is treated as a degenerate 'line' in the lb_chord machinery, so the monotone
wall pieces W(x)=2x / 2(V-x) are used instead of the decoupled bound g(W_max, u_max)).
usage: python refined_dense2_float.py M chunk nchunks [max_nodes]"""
import sys, time
import refined_m6_float as RF
import refined_gap_float as G
import refined_shave_float as RS

V = RF.V
FRACS = [1 / 32, 1 / 8, 1 / 4, 1 / 2, 3 / 4, 7 / 8, 31 / 32]
PIDX = []
for k in range(7):
    lo, hi = RF.LINT[k][1], RF.LINT[k + 1][0]
    row = []
    for f in FRACS:
        s = lo + (hi - lo) * f
        RF.LINT.append((s, s)); row.append(len(RF.LINT) - 1)
    PIDX.append(row)

_base_dead = RS.dead_box


def dead_box(bx, Js, a, nA):
    if _base_dead(bx, Js, a, nA):
        return True
    for k in range(7):
        both = [(k in J and k + 1 in J) for J in Js]
        for idx in PIDX[k]:
            tot = RF.H * a[k]
            for i, J in enumerate(Js):
                v = RF.lb_chord(bx[i], (), idx)[0]
                if both[i] and v < RF.R:
                    v = RF.R
                tot += v
            if tot > V:
                return True
    return False


RS.dead_box = dead_box

if __name__ == '__main__':
    m, chunk, nch = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    mx = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
    pats = RS.patterns(m)
    t0 = time.time(); stats = {}; tot_nodes = 0; maxn = 0
    for idx, p in enumerate(pats):
        if idx % nch != chunk:
            continue
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in G.pair_avecs(p['caps'], 17 - m):
            res, bx, nodes = RS.decide(Js, a, max_nodes=mx)
            tot_nodes += nodes; maxn = max(maxn, nodes)
            stats[res] = stats.get(res, 0) + 1
            if res != 'INFEASIBLE':
                print(res, idx, [[RS.C.NAMES[j] for j in J] for J in Js], a, nodes,
                      ['%.6f' % ((l + h) / 2) for l, h in bx], ['%.2g' % (h - l) for l, h in bx], flush=True)
    print('dense2 m', m, 'patterns', len(pats), 'chunk', chunk, nch, stats, 'nodes', tot_nodes, 'max', maxn,
          'secs', round(time.time() - t0), flush=True)
