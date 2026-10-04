"""Exact certificate: refined eight-line system + midpoint gap probes + dense fixed gap probes
with WALL-AWARE probe lower bounds, decided by branch-and-bound with shaving.
Conditional on D1-D3 exactly like certify_refined.py / certify_shave.py / certify_dense.py.
Standard library only; Fractions only.  (certify_dense.py is kept unchanged: it certifies m=10.)

Difference to certify_dense.py: at a dense probe point s the lower bound of a T chord over a box
is max(point_lb, lb_chord at the degenerate 'line' [s,s]), where lb_chord is the function of
certify_m6.py used for the eight lines (monotone wall pieces W(x)=2x, 2(V-x), Lemma radii(iii)).
Both are valid lower bounds; the second avoids pairing the largest width with the largest
offset near a wall.

Usage:   python certify_dense2.py ROW M [CHUNK NCHUNKS]
Writes   dense2_ROW_mM[_cCHUNKofN].json ; asserts every case refuted.
"""
import sys, json, time
from fractions import Fraction as F
from pathlib import Path
import certify_m5 as C
import certify_m6 as E
import certify_refined as RR
import certify_shave as SH
import certify_dense as D

V = C.V


def setup(K):
    """probe points (as in certify_dense.probes) and a copy of K whose LINT list is extended by
    the degenerate intervals [s,s]; returns (K2, PIDX) with PIDX[k] = indices of gap k probes."""
    PR = D.probes(K)
    K2 = dict(K)
    K2['LINT'] = list(K['LINT'])
    PIDX = []
    for k in range(7):
        row = []
        for s in PR[k]:
            K2['LINT'].append((s, s)); row.append(len(K2['LINT']) - 1)
        PIDX.append(row)
    return K2, PIDX


def probe_lb(K2, box, idx):
    s = K2['LINT'][idx][0]
    return max(RR.point_lb(K2, box, s, s), E.lb_chord(K2, box, False, idx))


def dead2(K, K2, PIDX, bx, Js, a, nA):
    if SH.dead_box(K, bx, Js, a, nA):
        return True
    for k in range(7):
        both = [(k in J and k + 1 in J) for J in Js]
        for idx in PIDX[k]:
            tot = K['H'] * a[k]
            for i in range(len(Js)):
                v = probe_lb(K2, bx[i], idx)
                if both[i] and v < K['R']:
                    v = K['R']
                tot += v
                if tot > V:
                    return True
    return False


def shave(K, K2, PIDX, bx, Js, a, nA, k=8, rounds=3):
    bx = list(bx)
    for _ in range(rounds):
        changed = False
        for i in range(len(bx)):
            for side in (0, 1):
                for _rep in range(k):
                    lo, hi = bx[i]
                    if lo > hi:
                        return None
                    if hi - lo < F(1, 10 ** 9):
                        break
                    s = SH.cut(lo, hi, 1, k) if side == 0 else SH.cut(lo, hi, k - 1, k)
                    tb = list(bx)
                    tb[i] = (lo, s) if side == 0 else (s, hi)
                    if dead2(K, K2, PIDX, tb, Js, a, nA):
                        bx[i] = (s, hi) if side == 0 else (lo, s)
                        changed = True
                    else:
                        break
        if not changed:
            break
    return bx


def refute(K, K2, PIDX, Js, a, max_nodes=10 ** 6):
    nA = [0] * 8
    for kk, x in enumerate(a):
        nA[kk] += x; nA[kk + 1] += x
    boxes = []
    for i, J in enumerate(Js):
        lo, hi = K['wd_lo'] / 2, V - K['wd_lo'] / 2
        if i < 3:
            lo, hi = max(lo, K['Pm'][i]), min(hi, K['Pp'][i])
        for L in J:
            lo = max(lo, K['LINT'][L][0] - K['lRin'])
            hi = min(hi, K['LINT'][L][1] + K['lRin'])
        boxes.append((lo, hi))
    stack = [boxes]; nodes = 0
    while stack:
        bx = stack.pop(); nodes += 1
        if nodes > max_nodes:
            return False, nodes
        if dead2(K, K2, PIDX, bx, Js, a, nA):
            continue
        bx = shave(K, K2, PIDX, bx, Js, a, nA)
        if bx is None or dead2(K, K2, PIDX, bx, Js, a, nA):
            continue
        i = max(range(len(bx)), key=lambda j: bx[j][1] - bx[j][0])
        lo, hi = bx[i]
        if hi - lo < F(1, 10 ** 7):
            return False, nodes
        mid = SH.cut(lo, hi, 1, 2)
        b1 = list(bx); b1[i] = (lo, mid)
        b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b2); stack.append(b1)
    return True, nodes


if __name__ == '__main__':
    row, m = sys.argv[1], int(sys.argv[2])
    chunk, nch = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    K = E.row_constants(row)
    K2, PIDX = setup(K)
    t0 = time.time()
    pats, pin_opts = SH.patterns(K, m)
    mine = [p for idx, p in enumerate(pats) if idx % nch == chunk]
    cases = []; ok_all = True; tot_nodes = 0; ncases = 0
    for p in mine:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in RR.pair_avecs(p['caps'], 17 - m):
            ok, nodes = refute(K, K2, PIDX, Js, a)
            ncases += 1; tot_nodes += nodes; ok_all = ok_all and ok
            if not ok or nodes > 50:
                cases.append({'P1': [C.NAMES[j] for j in p['P1']], 'P2': [C.NAMES[j] for j in p['P2']],
                              'P3': [C.NAMES[j] for j in p['P3']],
                              'extras': [[C.NAMES[j] for j in J] for J in p['extras']],
                              'caps': p['caps'], 'a': list(a), 'refuted': ok, 'nodes': nodes})
    res = {'row': row, 'm': m, 'chunk': [chunk, nch], 'patterns_total': len(pats),
           'patterns_in_chunk': len(mine), 'cases_in_chunk': ncases,
           'probe_points': [[str(K2['LINT'][i][0]) for i in row_] for row_ in PIDX],
           'pinned_options': {P: [[C.NAMES[j] for j in I] for I in v] for P, v in pin_opts.items()},
           'all_refuted': ok_all, 'total_nodes': tot_nodes, 'hard_or_failed_cases': cases}
    suffix = '' if nch == 1 else '_c%dof%d' % (chunk, nch)
    Path(__file__).with_name('dense2_%s_m%d%s.json' % (row, m, suffix)).write_text(
        json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(row, 'm=%d' % m, 'chunk %d/%d' % (chunk, nch), 'patterns', len(mine), '/', len(pats),
          'cases', ncases, 'all refuted:', ok_all, 'nodes', tot_nodes, 'secs', round(time.time() - t0), flush=True)
    assert ok_all
