"""Exact certificate for the refined eight-line system with gap probes (Section 'refined' of
M5_THEOREM.tex), decided by branch-and-bound WITH SHAVING.  Conditional on D1-D3 exactly like
certify_refined.py.  Standard library only; every decision is a fractions.Fraction comparison.

The box tests are exactly those of certify_refined.refute (same directory):
  J-membership (lRin / lRout), pins and chain (b), line budgets H*n_a(L) + sum_T lb_chord <= V,
  gap probes at the midpoints of adjacent pinned centres.
New: shaving.  For a box B and a coordinate i, the slice B_i^- = B with x_i restricted to
[lo_i, s] (resp. B_i^+ with x_i in [s, hi_i]) is tested with the same box tests; if the slice
is refuted, no solution has x_i in [lo_i, s) (every test is a valid necessary condition on every
sub-box), so lo_i is raised to s.  Cut points s are arbitrary rationals strictly inside the
interval (rounded to a 2^-40 grid only to keep denominators small; soundness does not depend
on this choice).  After shaving, the box is bisected as before.
Pattern enumeration: identical to certify_refined.patterns (pinned J filtered by the pin
intervals, extras = unordered multisets of consecutive 2-4 line sets containing a q and an r),
generated with a monotone pruning (adding an extra never raises a capacity).

Usage:   python certify_shave.py ROW M [CHUNK NCHUNKS]
Writes   shave_ROW_mM[_cCHUNKofN].json ; asserts every case refuted.
"""
import sys, json, time
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import certify_m5 as C
import certify_m6 as E
import certify_refined as RR

V = C.V
GRID = 2 ** 40


def cut(lo, hi, num, den):
    """a rational strictly between lo and hi, near lo + (hi-lo)*num/den."""
    x = lo + (hi - lo) * num / den
    y = F(x.numerator * GRID // x.denominator, GRID)
    return y if lo < y < hi else x


def dead_box(K, bx, Js, a, nA):
    """True iff the box is refuted by one of the tests of certify_refined.refute."""
    for i, J in enumerate(Js):
        lo, hi = bx[i]
        if lo > hi:
            return True
        for L in range(8):
            umin, umax = E.offsets(K, lo, hi, L)
            if (L in J and umin >= K['lRin']) or (L not in J and umax < K['lRout']):
                return True
    if bx[1][1] - bx[0][0] < K['b'] or bx[2][1] - bx[1][0] < K['b']:
        return True
    for L in range(8):
        tot = K['H'] * nA[L]
        for i, J in enumerate(Js):
            tot += E.lb_chord(K, bx[i], L in J, L)
            if tot > V:
                return True
    for (i1, i2) in ((0, 1), (1, 2)):
        mlo = (bx[i1][0] + bx[i2][0]) / 2
        mhi = (bx[i1][1] + bx[i2][1]) / 2
        k = RR.gap_of(K, mlo, mhi)
        if k is None:
            continue
        half = (bx[i2][1] - bx[i1][0]) / 2
        tot = K['H'] * a[k] + 2 * E.g(K['wb_hi'], half)
        for i in range(len(Js)):
            if i not in (i1, i2):
                tot += RR.point_lb(K, bx[i], mlo, mhi)
        if tot > V:
            return True
    return False


def shave(K, bx, Js, a, nA, k=8, rounds=3):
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
                    s = cut(lo, hi, 1, k) if side == 0 else cut(lo, hi, k - 1, k)
                    tb = list(bx)
                    tb[i] = (lo, s) if side == 0 else (s, hi)
                    if dead_box(K, tb, Js, a, nA):
                        bx[i] = (s, hi) if side == 0 else (lo, s)
                        changed = True
                    else:
                        break
        if not changed:
            break
    return bx


def refute(K, Js, a, max_nodes=10 ** 6):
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
        if dead_box(K, bx, Js, a, nA):
            continue
        bx = shave(K, bx, Js, a, nA)
        if bx is None or dead_box(K, bx, Js, a, nA):
            continue
        i = max(range(len(bx)), key=lambda j: bx[j][1] - bx[j][0])
        lo, hi = bx[i]
        if hi - lo < F(1, 10 ** 7):
            return False, nodes
        mid = cut(lo, hi, 1, 2)
        b1 = list(bx); b1[i] = (lo, mid)
        b2 = list(bx); b2[i] = (mid, hi)
        stack.append(b2); stack.append(b1)
    return True, nodes


def patterns(K, m):
    """Same set as certify_refined.patterns(K, m) (extras as sorted tuples of C.INTS)."""
    H, R = K['H'], K['R']
    nAtot = 17 - m
    pin_opts = {P: [I for I in C.INTS if C.PIN_R[P] <= set(I) and RR.pin_ok(K, k, I)]
                for k, P in enumerate(['P1', 'P2', 'P3'])}
    nH = [sum(1 for P in C.PIN_H if L in C.PIN_H[P]) for L in range(8)]
    memo = {}
    def caps_of(nR):
        key = tuple(nR)
        if key not in memo:
            memo[key] = [C.line_cap(H, R, nH[L], nR[L]) for L in range(8)]
        return memo[key]
    out = []
    def rec(start, ex, nR, J1, J2, J3):
        caps = caps_of(nR)
        if C.max_A(caps) < nAtot:          # capacities only decrease when extras are added
            return
        if len(ex) == m - 3:
            out.append({'P1': J1, 'P2': J2, 'P3': J3, 'extras': tuple(ex), 'caps': caps})
            return
        for k in range(start, len(C.INTS)):
            n2 = list(nR)
            for L in C.INTS[k]:
                n2[L] += 1
            rec(k, ex + [C.INTS[k]], n2, J1, J2, J3)
    for J1, J2, J3 in product(pin_opts['P1'], pin_opts['P2'], pin_opts['P3']):
        nR = [0] * 8
        for P, J in (('P1', J1), ('P2', J2), ('P3', J3)):
            for L in J:
                if L not in C.PIN_H[P]:
                    nR[L] += 1
        rec(0, [], nR, J1, J2, J3)
    return out, pin_opts


if __name__ == '__main__':
    row, m = sys.argv[1], int(sys.argv[2])
    chunk, nch = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    K = E.row_constants(row)
    t0 = time.time()
    pats, pin_opts = patterns(K, m)
    mine = [p for idx, p in enumerate(pats) if idx % nch == chunk]
    cases = []; ok_all = True; tot_nodes = 0; ncases = 0
    for p in mine:
        Js = [set(p['P1']), set(p['P2']), set(p['P3'])] + [set(J) for J in p['extras']]
        for a in RR.pair_avecs(p['caps'], 17 - m):
            ok, nodes = refute(K, Js, a)
            ncases += 1; tot_nodes += nodes; ok_all = ok_all and ok
            if not ok or nodes > 50:
                cases.append({'P1': [C.NAMES[j] for j in p['P1']], 'P2': [C.NAMES[j] for j in p['P2']],
                              'P3': [C.NAMES[j] for j in p['P3']],
                              'extras': [[C.NAMES[j] for j in J] for J in p['extras']],
                              'caps': p['caps'], 'a': list(a), 'refuted': ok, 'nodes': nodes})
    res = {'row': row, 'm': m, 'chunk': [chunk, nch], 'patterns_total': len(pats),
           'patterns_in_chunk': len(mine), 'cases_in_chunk': ncases,
           'pinned_options': {P: [[C.NAMES[j] for j in I] for I in v] for P, v in pin_opts.items()},
           'all_refuted': ok_all, 'total_nodes': tot_nodes, 'hard_or_failed_cases': cases}
    suffix = '' if nch == 1 else '_c%dof%d' % (chunk, nch)
    Path(__file__).with_name('shave_%s_m%d%s.json' % (row, m, suffix)).write_text(
        json.dumps(res, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(row, 'm=%d' % m, 'chunk %d/%d' % (chunk, nch), 'patterns', len(mine), '/', len(pats),
          'cases', ncases, 'all refuted:', ok_all, 'nodes', tot_nodes, 'secs', round(time.time() - t0), flush=True)
    assert ok_all
