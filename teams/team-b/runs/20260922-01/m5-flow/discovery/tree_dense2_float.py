"""DISCOVERY ONLY (floats): pattern TREE search with feasibility pruning for the dense2 system.
For fixed m (nA = 17-m A squares), extras are added one at a time (nondecreasing type index).
A partial pattern (pinned + k extras) is pruned when, for EVERY pair vector a admissible for its
capacities (a superset of those admissible for any completion, since capacities only decrease),
the partial refined system (with the same nA A squares) is refuted: adding tilted squares only
adds chords, so every completion is refuted too.
usage: python tree_dense2_float.py M [chunk nchunks] [max_nodes]"""
import sys, time
from itertools import product
from fractions import Fraction as F
import refined_m6_float as RF
import refined_gap_float as G
import refined_dense2_float as D2
RS = D2.RS
C = RS.C


def run(m, chunk=0, nch=1, mx=3000):
    nAtot = 17 - m
    Hf = F(RF.row['H']); Rf = C.V - 4 * Hf
    def pin_ok(k, I):
        lo, hi = RF.Pm[k], RF.Pp[k]
        for L in range(8):
            llo, lhi = RF.LINT[L]
            dmin = max(0, llo - hi, lo - lhi); dmax = max(abs(hi - llo), abs(lhi - lo))
            if L in I and dmin >= RF.lRin: return False
            if L not in I and dmax < RF.lRout: return False
        return True
    pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I) and pin_ok(k, I)] for k, P in enumerate(['P1', 'P2', 'P3'])}
    nH = [sum(1 for P in C.PIN_H if L in C.PIN_H[P]) for L in range(8)]
    stats = {'nodes': 0, 'decide_calls': 0, 'pruned_cap': 0, 'pruned_feas': 0, 'leaf_survivors': 0}
    survivors = []
    def alive(Js, caps, leaf):
        for a in G.pair_avecs(caps, nAtot):
            stats['decide_calls'] += 1
            res, bx, nodes = RS.decide(Js, a, max_nodes=mx if leaf else 8)
            if res != 'INFEASIBLE':
                return (res, a, bx)
        return None
    def rec(start, ex, nR, pinJs):
        stats['nodes'] += 1
        caps = [C.line_cap(Hf, Rf, nH[L], nR[L]) for L in range(8)]
        if C.max_A(caps) < nAtot:
            stats['pruned_cap'] += 1
            return
        Js = [set(J) for J in pinJs] + [set(J) for J in ex]
        w = alive(Js, caps, len(ex) == m - 3)
        if w is None:
            stats['pruned_feas'] += 1
            return
        if len(ex) == m - 3:
            stats['leaf_survivors'] += 1
            survivors.append((pinJs, ex, w))
            print('SURVIVOR', [[C.NAMES[j] for j in J] for J in pinJs], [[C.NAMES[j] for j in J] for J in ex],
                  w[0], w[1], ['%.6f' % ((l + h) / 2) for l, h in w[2]], flush=True)
            return
        for k in range(start, len(C.INTS)):
            n2 = list(nR)
            for L in C.INTS[k]:
                n2[L] += 1
            rec(k, ex + [C.INTS[k]], n2, pinJs)
    top = list(product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']))
    tops = [(p, e) for p in top for e in range(len(C.INTS))]   # split work on (pins, first extra)
    for idx, (pj, e0) in enumerate(tops):
        if idx % nch != chunk:
            continue
        nR = [0] * 8
        for P, J in zip(('P1', 'P2', 'P3'), pj):
            for L in J:
                if L not in C.PIN_H[P]:
                    nR[L] += 1
        # root (no extras) handled only once, by the chunk owning e0 == 0
        if m == 3:
            rec(0, [], nR, pj); continue
        n2 = list(nR)
        for L in C.INTS[e0]:
            n2[L] += 1
        rec(e0, [C.INTS[e0]], n2, pj)
    return stats, survivors


if __name__ == '__main__':
    m = int(sys.argv[1])
    chunk, nch = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    mx = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
    t0 = time.time()
    stats, surv = run(m, chunk, nch, mx)
    print('tree m', m, 'chunk', chunk, nch, stats, 'secs', round(time.time() - t0), flush=True)
