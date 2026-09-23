"""Exact certificate: refined eight-line system + gap probes + DENSE FIXED GAP PROBES, decided by
branch-and-bound with shaving.  Conditional on D1-D3 exactly like certify_refined.py /
certify_shave.py (same directory).  Standard library only; Fractions only.

Box tests = those of certify_shave.dead_box (identical to certify_refined.refute) PLUS, for every
gap k (0..6) and every probe point s in PROBES[k] (fixed rationals with
LINT[k][1] < s < LINT[k+1][0], i.e. strictly between L_k and L_{k+1} for EVERY phase c):
      H * a_k + sum_T lb_T(s) <= V,
      lb_T(s) = g(min(w_beta^+, 2 x_hi, 2(V - x_lo)), max(|x_hi - s|, |x_lo - s|)),
      raised to R when both L_k and L_{k+1} lie in J(T).
Soundness (Lemma 'dense probes' of M5_THEOREM.tex): the a_k A squares whose chosen pair is
(L_k, L_{k+1}) have K_H containing the closed segment between the lines, hence chords >= H at s;
a T square whose J contains both lines has K_R containing the segment, hence chord > R at s;
every T chord at s is >= the box bound (Lemmas g, radii); chords on one line are disjoint (F4).

Usage:   python certify_dense.py ROW M [CHUNK NCHUNKS]
Writes   dense_ROW_mM[_cCHUNKofN].json ; asserts every case refuted.
"""
import sys, json, time
from fractions import Fraction as F
from pathlib import Path
import certify_m5 as C
import certify_m6 as E
import certify_refined as RR
import certify_shave as SH

V = C.V
FRACS = [F(1, 32), F(1, 8), F(1, 4), F(1, 2), F(3, 4), F(7, 8), F(31, 32)]


def probes(K):
    out = []
    for k in range(7):
        lo, hi = K['LINT'][k][1], K['LINT'][k + 1][0]
        assert lo < hi
        pts = [SH.cut(lo, hi, f.numerator, f.denominator) for f in FRACS]
        assert all(lo < s < hi for s in pts)
        out.append(pts)
    return out


def dead_dense(K, PR, bx, Js, a, nA):
    if SH.dead_box(K, bx, Js, a, nA):
        return True
    for k in range(7):
        both = [(k in J and k + 1 in J) for J in Js]
        for s in PR[k]:
            tot = K['H'] * a[k]
            for i in range(len(Js)):
                v = RR.point_lb(K, bx[i], s, s)
                if both[i] and v < K['R']:
                    v = K['R']
                tot += v
                if tot > V:
                    return True
    return False


def shave(K, PR, bx, Js, a, nA, k=8, rounds=3):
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
                    if dead_dense(K, PR, tb, Js, a, nA):
                        bx[i] = (s, hi) if side == 0 else (lo, s)
                        changed = True
                    else:
                        break
        if not changed:
            break
    return bx


def refute(K, PR, Js, a, max_nodes=10 ** 6):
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
        if dead_dense(K, PR, bx, Js, a, nA):
            continue
        bx = shave(K, PR, bx, Js, a, nA)
        if bx is None or dead_dense(K, PR, bx, Js, a, nA):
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
    PR = probes(K)
    t0 = time.time()
    pats, pin_opts = SH.patterns(K, m)
    mine = [p for idx, p in enumerate(pats) if idx % nch == chunk]
    cases = []; ok_all = True; tot_nodes = 0; ncases = 0
    for p in mine:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in RR.pair_avecs(p['caps'], 17 - m):
            ok, nodes = refute(K, PR, Js, a)
            ncases += 1; tot_nodes += nodes; ok_all = ok_all and ok
            if not ok or nodes > 50:
                cases.append({'P1': [C.NAMES[j] for j in p['P1']], 'P2': [C.NAMES[j] for j in p['P2']],
                              'P3': [C.NAMES[j] for j in p['P3']],
                              'extras': [[C.NAMES[j] for j in J] for J in p['extras']],
                              'caps': p['caps'], 'a': list(a), 'refuted': ok, 'nodes': nodes})
    res = {'row': row, 'm': m, 'chunk': [chunk, nch], 'patterns_total': len(pats),
           'patterns_in_chunk': len(mine), 'cases_in_chunk': ncases,
           'probe_points': [[str(s) for s in pk] for pk in PR],
           'pinned_options': {P: [[C.NAMES[j] for j in I] for I in v] for P, v in pin_opts.items()},
           'all_refuted': ok_all, 'total_nodes': tot_nodes, 'hard_or_failed_cases': cases}
    suffix = '' if nch == 1 else '_c%dof%d' % (chunk, nch)
    Path(__file__).with_name('dense_%s_m%d%s.json' % (row, m, suffix)).write_text(
        json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(row, 'm=%d' % m, 'chunk %d/%d' % (chunk, nch), 'patterns', len(mine), '/', len(pats),
          'cases', ncases, 'all refuted:', ok_all, 'nodes', tot_nodes, 'secs', round(time.time() - t0), flush=True)
    assert ok_all
