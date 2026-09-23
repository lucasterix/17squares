"""Exact certificate for the refined eight-line argument with adaptive gap probes
(Theorem M7 of M5_THEOREM.tex, conditional).  Standard library only, Fractions only.

Extends certify_m6.py (same directory) by
  * gap probes: an A square assigned to the adjacent pair (L_k, L_{k+1}) has K_H
    containing the closed segment [L_k, L_{k+1}], so at every point strictly between
    the two lines at least a_k A chords of length >= H are present.  The probe points
    are the midpoints mu12=(p2+p3)/2 and mu23=(p3+p4)/2 of adjacent pinned centres,
    used in a box only when the whole midpoint interval lies strictly inside one gap
    for every phase c in the window.  There each defining pinned square has offset
    (p_{i+1}-p_i)/2 and chord >= g(w_beta^+, offset);
  * enumeration of pair vectors a (not only line counts), which dominate every
    admissible A assignment (sub-pair reduction lowers line and gap counts);
  * pinned J-sets filtered by the pin intervals (a J-set with a line at distance
    >= lRin from every admissible centre, or omitting a line at distance < lRout from
    every admissible centre, is impossible).
Usage:  python certify_refined.py ROW M [CHUNK NCHUNKS]
Writes  refined_ROW_mM[_cCHUNKofN].json and asserts that every case is refuted.
"""
import sys, json, time
from fractions import Fraction as F
from itertools import product, combinations_with_replacement
from pathlib import Path
import certify_m5 as C
import certify_m6 as E

V = C.V


def pin_ok(K, k, I):
    lo, hi = K['Pm'][k], K['Pp'][k]
    for L in range(8):
        llo, lhi = K['LINT'][L]
        dmin = max(F(0), llo - hi, lo - lhi)
        dmax = max(abs(hi - llo), abs(lhi - lo))
        if L in I and dmin >= K['lRin']:
            return False
        if L not in I and dmax < K['lRout']:
            return False
    return True


def patterns(K, m):
    H, R = K['H'], K['R']
    pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I) and pin_ok(K, k, I)]
                for k, P in enumerate(['P1', 'P2', 'P3'])}
    out = []
    for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
        for ex in combinations_with_replacement(C.INTS, m - 3):
            caps = []
            for L in range(8):
                nH = sum(1 for P in C.PIN_H if L in C.PIN_H[P])
                nR = sum(1 for P, J in (('P1', J1), ('P2', J2), ('P3', J3)) if L in J and L not in C.PIN_H[P])
                nR += sum(1 for J in ex if L in J)
                caps.append(C.line_cap(H, R, nH, nR))
            if C.max_A(caps) >= 17 - m:
                out.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': ex, 'caps': caps})
    return out, pin_opts


def pair_avecs(caps, nA):
    out = []
    def rec(k, prev, acc, tot):
        if k == 7:
            if tot == nA and prev <= caps[7]:
                out.append(tuple(acc))
            return
        for a in range(0, caps[k] - prev + 1):
            if tot + a > nA:
                break
            rec(k + 1, a, acc + [a], tot + a)
    rec(0, 0, [], 0)
    return out


def point_lb(K, box, slo, shi):
    """lower bound of a T chord at a probe point s in [slo, shi], T centre in box."""
    xlo, xhi = box
    umax = max(abs(xhi - slo), abs(xlo - shi), abs(xhi - shi), abs(xlo - slo))
    W = min(K['wb_hi'], 2 * xhi, 2 * (V - xlo))
    return E.g(W, umax)


def gap_of(K, lo, hi):
    for k in range(7):
        if K['LINT'][k][1] < lo and hi < K['LINT'][k + 1][0]:
            return k
    return None


def refute(K, Js, a, max_nodes=5 * 10 ** 7):
    nA = [0] * 8
    for k, x in enumerate(a):
        nA[k] += x; nA[k + 1] += x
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
        dead = False
        for i, J in enumerate(Js):
            lo, hi = bx[i]
            if lo > hi:
                dead = True; break
            for L in range(8):
                umin, umax = E.offsets(K, lo, hi, L)
                if (L in J and umin >= K['lRin']) or (L not in J and umax < K['lRout']):
                    dead = True; break
            if dead:
                break
        if dead:
            continue
        if bx[1][1] - bx[0][0] < K['b'] or bx[2][1] - bx[1][0] < K['b']:
            continue
        for L in range(8):
            tot = K['H'] * nA[L]
            for i, J in enumerate(Js):
                tot += E.lb_chord(K, bx[i], L in J, L)
                if tot > V:
                    break
            if tot > V:
                dead = True; break
        if dead:
            continue
        for (i1, i2) in ((0, 1), (1, 2)):
            mlo = (bx[i1][0] + bx[i2][0]) / 2
            mhi = (bx[i1][1] + bx[i2][1]) / 2
            k = gap_of(K, mlo, mhi)
            if k is None:
                continue
            half = (bx[i2][1] - bx[i1][0]) / 2
            tot = K['H'] * a[k] + 2 * E.g(K['wb_hi'], half)
            for i in range(len(Js)):
                if i not in (i1, i2):
                    tot += point_lb(K, bx[i], mlo, mhi)
            if tot > V:
                dead = True; break
        if dead:
            continue
        i = max(range(len(bx)), key=lambda j: bx[j][1] - bx[j][0])
        lo, hi = bx[i]
        if hi - lo < F(1, 10 ** 7):
            return False, nodes
        mid = (lo + hi) / 2
        b1 = list(bx); b1[i] = (lo, mid)
        b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b2); stack.append(b1)
    return True, nodes


if __name__ == '__main__':
    row, m = sys.argv[1], int(sys.argv[2])
    chunk, nch = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    K = E.row_constants(row)
    t0 = time.time()
    pats, pin_opts = patterns(K, m)
    mine = [p for idx, p in enumerate(pats) if idx % nch == chunk]
    cases = []; ok_all = True; tot_nodes = 0
    for p in mine:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in pair_avecs(p['caps'], 17 - m):
            ok, nodes = refute(K, Js, a)
            tot_nodes += nodes; ok_all = ok_all and ok
            if not ok or nodes > 1000:
                cases.append({'P1': [C.NAMES[j] for j in p['P1']], 'P2': [C.NAMES[j] for j in p['P2']],
                              'P3': [C.NAMES[j] for j in p['P3']],
                              'extras': [[C.NAMES[j] for j in J] for J in p['extras']],
                              'caps': p['caps'], 'a': list(a), 'refuted': ok, 'nodes': nodes})
    res = {'row': row, 'm': m, 'chunk': [chunk, nch], 'patterns_total': len(pats), 'patterns_in_chunk': len(mine),
           'pinned_options': {P: [[C.NAMES[j] for j in I] for I in v] for P, v in pin_opts.items()},
           'all_refuted': ok_all, 'total_nodes': tot_nodes, 'hard_or_failed_cases': cases}
    suffix = '' if nch == 1 else '_c%dof%d' % (chunk, nch)
    Path(__file__).with_name('refined_%s_m%d%s.json' % (row, m, suffix)).write_text(json.dumps(res, indent=1) + '\n')
    print(row, 'm=%d' % m, 'chunk %d/%d' % (chunk, nch), 'patterns', len(mine), '/', len(pats),
          'all refuted:', ok_all, 'nodes', tot_nodes, 'secs', round(time.time() - t0), flush=True)
    assert ok_all
