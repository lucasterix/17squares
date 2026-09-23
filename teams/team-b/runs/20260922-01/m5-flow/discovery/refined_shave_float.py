"""DISCOVERY ONLY (floats): the refined system of certify_refined.py (line budgets, gap probes,
pins, chain, J-membership, wall-coupled widths; phase decoupled via LINT) decided by
branch-and-bound WITH SHAVING: a slice [lo, lo+w/k] of one coordinate is removed when the box
restricted to that slice is refuted by the same box tests (sound: no point of the slice survives).
usage: python refined_shave_float.py M [logonly|all] [chunk nchunks]"""
import sys, time
from itertools import product, combinations_with_replacement
from fractions import Fraction as F
import refined_m6_float as RF
import refined_gap_float as G
import certify_m5 as C

V = RF.V


def dead_box(bx, Js, a, nA):
    for i, J in enumerate(Js):
        lo, hi = bx[i]
        if lo > hi:
            return True
        for L in range(8):
            umin, umax = RF.offset_range(lo, hi, L)
            if (L in J and umin >= RF.lRin) or (L not in J and umax < RF.lRout):
                return True
    if bx[1][1] - bx[0][0] < RF.b or bx[2][1] - bx[1][0] < RF.b:
        return True
    for L in range(8):
        tot = RF.H * nA[L]
        for i, J in enumerate(Js):
            tot += RF.lb_chord(bx[i], J, L)[0]
        if tot > V:
            return True
    for (i1, i2) in ((0, 1), (1, 2)):
        mlo = (bx[i1][0] + bx[i2][0]) / 2; mhi = (bx[i1][1] + bx[i2][1]) / 2
        k = G.gap_of(mlo, mhi)
        if k is None:
            continue
        half = (bx[i2][1] - bx[i1][0]) / 2
        tot = RF.H * a[k] + 2 * RF.g(RF.wb, half)
        for i in range(len(Js)):
            if i not in (i1, i2):
                tot += G.point_lb(bx[i], mlo, mhi)
        if tot > V:
            return True
    return False


def shave(bx, Js, a, nA, k=8, rounds=3):
    bx = list(bx)
    for _ in range(rounds):
        changed = False
        for i in range(len(bx)):
            for side in (0, 1):
                for _rep in range(k):
                    lo, hi = bx[i]
                    if lo > hi:
                        return None
                    wdt = hi - lo
                    if wdt < 1e-9:
                        break
                    sl = (lo, lo + wdt / k) if side == 0 else (hi - wdt / k, hi)
                    tb = list(bx); tb[i] = sl
                    if dead_box(tb, Js, a, nA):
                        bx[i] = (sl[1], hi) if side == 0 else (lo, sl[0])
                        changed = True
                    else:
                        break
        if not changed:
            break
    return bx


def decide(Js, a, max_nodes=200000, eps=1e-6):
    nA = [0] * 8
    for kk, x in enumerate(a):
        nA[kk] += x; nA[kk + 1] += x
    boxes = []
    for i, J in enumerate(Js):
        lo, hi = RF.wd / 2, V - RF.wd / 2
        if i < 3:
            lo, hi = max(lo, RF.Pm[i]), min(hi, RF.Pp[i])
        for L in J:
            lo = max(lo, RF.LINT[L][0] - RF.lRin); hi = min(hi, RF.LINT[L][1] + RF.lRin)
        boxes.append((lo, hi))
    stack = [boxes]; nodes = 0
    while stack:
        bx = stack.pop(); nodes += 1
        if nodes > max_nodes:
            return 'UNDECIDED', bx, nodes
        if dead_box(bx, Js, a, nA):
            continue
        bx = shave(bx, Js, a, nA)
        if bx is None or dead_box(bx, Js, a, nA):
            continue
        widths = [hi - lo for lo, hi in bx]
        i = max(range(len(bx)), key=lambda j: widths[j])
        if widths[i] < eps:
            return 'FEASIBLE_BOX', bx, nodes
        lo, hi = bx[i]; mid = (lo + hi) / 2
        b1 = list(bx); b1[i] = (lo, mid); b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b2); stack.append(b1)
    return 'INFEASIBLE', None, nodes


def patterns(m):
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
    pats = []
    nH = [sum(1 for P in C.PIN_H if L in C.PIN_H[P]) for L in range(8)]
    capmemo = {}
    def caps_of(nR):
        key = tuple(nR)
        if key not in capmemo:
            capmemo[key] = [C.line_cap(Hf, Rf, nH[L], nR[L]) for L in range(8)]
        return capmemo[key]
    def rec(start, ex, nR, J1, J2, J3):
        caps = caps_of(nR)
        if C.max_A(caps) < nAtot:        # adding extras only lowers capacities
            return
        if len(ex) == m - 3:
            pats.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': tuple(ex), 'caps': caps})
            return
        for k in range(start, len(C.INTS)):
            J = C.INTS[k]
            n2 = list(nR)
            for L in J:
                n2[L] += 1
            rec(k, ex + [J], n2, J1, J2, J3)
    for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
        nR = [0] * 8
        for P, J in (('P1', J1), ('P2', J2), ('P3', J3)):
            for L in J:
                if L not in C.PIN_H[P]:
                    nR[L] += 1
        rec(0, [], nR, J1, J2, J3)
    return pats


def log_keys():
    import ast
    only = set()
    for line in open('refined_gap_m8.log').read().splitlines()[3:]:
        parts = ast.literal_eval('[' + line.split(' [(')[0].replace('] [', '], [') + ']')
        key = tuple(tuple(C.NAMES.index(n) for n in P) for P in parts[:3]) + \
            (tuple(sorted(tuple(C.NAMES.index(n) for n in J) for J in parts[3])),)
        only.add(key)
    return only


if __name__ == '__main__':
    m = int(sys.argv[1]); mode = sys.argv[2] if len(sys.argv) > 2 else 'logonly'
    chunk, nch = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    pats = patterns(m)
    only = log_keys() if mode == 'logonly' else None
    t0 = time.time(); stats = {}; tot_nodes = 0; maxn = 0
    for idx, p in enumerate(pats):
        if idx % nch != chunk:
            continue
        key = (p['P1'], p['P2'], p['P3'], tuple(sorted(p['extras'])))
        if only is not None and key not in only:
            continue
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in G.pair_avecs(p['caps'], 17 - m):
            res, bx, nodes = decide(Js, a)
            tot_nodes += nodes; maxn = max(maxn, nodes)
            stats[res] = stats.get(res, 0) + 1
            if res != 'INFEASIBLE':
                print(res, idx, [[C.NAMES[j] for j in J] for J in Js], a, nodes,
                      ['%.5f-%.5f' % t for t in bx], flush=True)
    print('m', m, mode, 'chunk', chunk, nch, stats, 'nodes', tot_nodes, 'max', maxn,
          'secs', round(time.time() - t0), flush=True)
