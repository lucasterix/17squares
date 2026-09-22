"""Resolver xaudit-b-dtl-f1: exact checks behind the resolution of remark P4.

Replay (from the worktree root, Python 3.14 stdlib, never -O):
  /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/check_p4.py

Parts
  A. The witness W* (Team B witness_E1class_L465.json, copied by the auditor; blob ed60a98)
     satisfies R1, R2 (all four directions, continuum), R3 and Rbox at L = 93/20.  Own kernel.
  B. Fold-invariance: R1, R2, R3 depend only on centres and folds.  Exact spot check on all
     128 sign variants of W* (R1 and R2; R3 is set-identical by construction).
  C. W1 is needed: exact comparison of fold(theta*) with E1's folds (60-digit data read as
     exact rationals).  A downward-closed FC1-type domain contains E1's tilt vector but no
     fold-permutation variant of theta*.
  D. W2 is needed: the chain hypothesis 2+a+2b>V of RP3/RP4/MP6/MP7 is false for every
     parameter choice admissible on a domain containing theta* or E1's tilt vector; FC1 as
     written gives at most 2+3/w(fold_max) < 93/20 there.
  E. Kernel controls: actual packings pass R1-R3 (Team B's exact rational E1 packing at L=V);
     perturbed configurations are rejected by R1, R2, R3 individually (E9 fails R2 only).
  F. Repair of W1 (new): the robust witness W' (Team B's centres, tilts within 1e-9 rad of E1's)
     satisfies R1-R3 at 93/20, and so does its inflation by 1+kappa, kappa = 5e-6.
     Lemma I (inflation): |delta| <= kappa implies R_{phi+delta}Q0 subset (1+kappa)R_phi Q0,
       since a point of R_delta Q0 has |x|,|y| <= (cos delta + |sin delta|)/2 <= (1+kappa)/2.
     Lemma F (fold invariance): R1, R2 (directions 0/45/90/135 deg), R3 depend only on centres
       and folds (Q(-t) = mirror of Q(t); the mirror permutes DIRS up to central symmetry and
       the quarter-turn symmetry of Q; the octagon Q(t) cap Q(-t) is symmetric in t <-> -t).
     Hence for every theta with |fold theta_i - fold theta'_i| <= kappa: Q_i(theta~) and
     O_i(theta~) lie in the inflated square / octagon (theta~ has the same folds as theta and
     |theta~_i - theta'_i| <= kappa), so R1, R2, R3 are inherited from the inflated check;
     in particular E1's own tilt vector (fold distance <= 1e-9) admits R_perp at 93/20.
Floats are printed as labels only; every decision is an exact Fraction comparison.
"""
import itertools
import json
import os
import sys
import time
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rperp_exact as K  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
INP = os.path.join(ROOT, 'teams/team-a/runs/20260923-01/xaudit-b-dtl/inputs')
V = F(11689, 2500)
RESULTS = {}
FAIL = []


def expect(name, cond):
    RESULTS[name] = bool(cond)
    if not cond:
        FAIL.append(name)
    print(('PASS ' if cond else 'FAIL ') + name)


def part_A():
    L, sq = K.load(os.path.join(INP, 'witness_E1class_L465.json'))
    expect('A0 witness L == 93/20', L == F(93, 20))
    expect('A0 witness has 17 squares with cos^2+sin^2 = 1',
           len(sq) == 17 and all(c * c + s * s == 1 for (_, _, c, s) in sq))
    ok1, m1 = K.check_R1(L, sq)
    print('   R1 min wall clearance = %.6e' % float(m1))
    expect('A1 R1 at 93/20', ok1)
    t = time.time()
    ok2, g2, n2 = K.check_R2(L, sq)
    print('   R2 max G (S>0) = %.6e over %d one-sided limits (%.1fs)' % (g2, n2, time.time() - t))
    expect('A2 R2 (4 directions, continuum) at 93/20', ok2)
    ok2a, g2a, _ = K.check_R2(L, sq, dirs=[(1, 0), (0, 1)])
    expect('A2ax R2 on axis lines at 93/20', ok2a)
    ok3, m3, bad3 = K.check_R3(sq)
    print('   R3 min best octagon separation = %.6e, bad pairs %s' % (m3, bad3))
    expect('A3 R3 octagon cores interior-disjoint', ok3)
    okb, mb = K.check_Rbox(sq)
    print('   Rbox min box separation = %.6e' % float(mb))
    expect('A4 Rbox centred boxes interior-disjoint (implied by R3; checked directly)', okb)
    okp, badp = K.check_packing(sq)
    print('   actual packing? %s; overlapping pairs at stored signs: %d (e.g. %s)' % (okp, len(badp), badp[:3]))
    expect('A5 witness at stored signs is NOT an admissible packing', not okp)
    RESULTS['A_L'] = str(L)
    return L, sq


def part_B(L, sq):
    tilted = [i for i, (_, _, c, s) in enumerate(sq) if s != 0]
    expect('B0 exactly 7 tilted squares (128 sign variants)', len(tilted) == 7)
    oct0 = [K.octagon_poly(*q) for q in sq]
    allok = True
    npack = 0
    t = time.time()
    for signs in itertools.product([1, -1], repeat=len(tilted)):
        var = list(sq)
        for i, e in zip(tilted, signs):
            x, y, c, s = var[i]
            var[i] = (x, y, c, e * s)
        ok1, _ = K.check_R1(L, var)
        ok2, _, _ = K.check_R2(L, var)
        same_oct = all(set(K.octagon_poly(*var[i])) == set(oct0[i]) for i in tilted)
        okp, _ = K.check_packing(var)
        npack += okp
        allok = allok and ok1 and ok2 and same_oct
    print('   128 variants checked in %.1fs; packings among them: %d' % (time.time() - t, npack))
    expect('B1 all 128 sign variants satisfy R1, R2 and have identical octagons (R3)', allok)
    expect('B2 none of the 128 sign variants is an admissible packing', npack == 0)


def part_C(sq):
    E = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    e1 = [(F(q['cos']), F(q['sin'])) for q in E['squares']]
    resid = max(abs(c * c + s * s - 1) for c, s in e1)
    print('   E1 60-digit data: max |cos^2+sin^2-1| = %.3e' % float(resid))
    fw = sorted((K.sin_fold(c, s) for (_, _, c, s) in sq), reverse=True)
    fe = sorted((K.sin_fold(c, s) for c, s in e1), reverse=True)
    maxw, maxe = fw[0], fe[0]
    gap = maxw - maxe
    print('   sin fold_max(theta*) = %s = %.10f ; sin fold_max(E1) = %.10f ; difference %.3e'
          % (maxw, float(maxw), float(maxe), float(gap)))
    expect('C1 fold_max(theta*) > fold_max(E1) with margin > 1e-6 (>> 60-digit data error)',
           gap > F(1, 10**6) and resid < F(1, 10**50))
    # count of tilts strictly above fold_max(E1) in theta* (all six 39.8075-deg squares)
    nabove = sum(1 for f in fw if f > maxe)
    print('   theta* squares with fold > fold_max(E1): %d' % nabove)
    expect('C2 six squares of theta* exceed fold_max(E1)', nabove == 6)
    # index-matched: which theta* folds exceed E1's
    idx = [(i, float(K.sin_fold(sq[i][2], sq[i][3]) - K.sin_fold(*e1[i]))) for i in range(17)]
    RESULTS['C_index_matched_sinfold_diff'] = {str(i): '%.3e' % d for i, d in idx if d != 0}
    # sorted comparison: theta* is not dominated by E1 under any matching of indices
    expect('C3 no permutation of theta* folds is componentwise <= E1 folds (largest fold already exceeds)',
           maxw > maxe)


def part_D(sq):
    # w(fold) = cos fold + sin fold = |c| + |s|; box side 1/w
    ws = [abs(c) + abs(s) for (_, _, c, s) in sq]
    wmax = max(ws)
    bmax_allowed = 1 / wmax  # b <= 1/w(beta) <= 1/w(fold_max) for any beta >= fold_max
    # a <= 1/w(delta) <= 1: then 2 + a + 2b <= 3 + 2/wmax
    top = 3 + 2 * bmax_allowed
    print('   w(fold_max theta*) = %.8f, 3 + 2/w = %.6f vs V = %.6f' % (float(wmax), float(top), float(V)))
    expect('D1 2+a+2b <= 3+2/w(fold_max) < V for every admissible (a,b) on a domain containing theta*',
           top < V)
    fc1 = 2 + 3 * bmax_allowed
    print('   FC1 as written on such a domain: 2+3/w(beta) <= 2+3/w(fold_max) = %.6f < 93/20' % float(fc1))
    expect('D2 FC1 explicit bound on any domain containing theta* is < 93/20', fc1 < F(93, 20))
    # the same for E1's own tilt vector (60-digit data as exact rationals)
    E = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    we = max(abs(F(q['cos'])) + abs(F(q['sin'])) for q in E['squares'])
    print('   E1: w(fold_max) = %.8f, 3 + 2/w = %.6f, 2 + 3/w = %.6f' % (float(we), float(3 + 2 / we), float(2 + 3 / we)))
    expect('D3 for a domain containing E1\'s tilt vector: 3+2/w(fold_max) < V and 2+3/w(fold_max) < 93/20',
           3 + 2 / we < V and 2 + 3 / we < F(93, 20))


def part_E():
    L, sq = K.load(os.path.join(INP, 'e1_rational_at_V.json'))
    expect('E0 control packing: cos^2+sin^2 = 1 exactly', all(c * c + s * s == 1 for (_, _, c, s) in sq))
    okp, bad = K.check_packing(sq)
    expect('E1 control is an actual admissible packing (interiors disjoint)', okp)
    ok1, m1 = K.check_R1(L, sq)
    expect('E2 control satisfies R1 (L = V)', ok1 and L == V)
    ok2, g2, _ = K.check_R2(L, sq)
    print('   control R2 max G = %.3e' % g2)
    expect('E3 control satisfies R2 (4 directions)', ok2)
    ok3, _, _ = K.check_R3(sq)
    expect('E4 control satisfies R3', ok3)
    okb, _ = K.check_Rbox(sq)
    expect('E5 control satisfies Rbox', okb)
    # negative controls on the witness
    Lw, sw = K.load(os.path.join(INP, 'witness_E1class_L465.json'))
    ok1n, _ = K.check_R1(Lw - F(1, 1000), sw)
    expect('E6 negative: witness at L = 93/20 - 1/1000 fails R1', not ok1n)
    s2 = list(sw)
    x0, y0, c0, s0 = s2[0]
    x8, y8, _, _ = s2[8]
    s2[0] = ((x0 + x8) / 2, (y0 + y8) / 2, c0, s0)
    ok3n, _, bad3 = K.check_R3(s2)
    expect('E7 negative: square 0 moved halfway to square 8 fails R3', not ok3n)
    dup = [(F(1, 2), F(1, 2), F(1), F(0)), (F(1, 2), F(1, 2), F(3, 5), F(4, 5))]
    ok2n, _, _ = K.check_R2(F(3, 2), dup)
    expect('E8 negative: two concentric squares in [0,3/2]^2 fail R2', not ok2n)
    # R2-only negative control: the robust witness W' with every square inflated to side
    # 1 + 1/10^5 keeps R1 and R3 but violates R2 (so the R2 routine is exercised on its own).
    Lr, sr = robust_witness()
    big = [(x, y, c, s, 1 + F(1, 10**5)) for (x, y, c, s) in sr]
    r1, _ = K.check_R1(Lr, big)
    r3, _, _ = K.check_R3(big)
    r2, g, _ = K.check_R2(Lr, big)
    print('   R2-only control (W\' inflated by 1e-5): R1 %s, R3 %s, R2 %s (max G %.3e)' % (r1, r3, r2, g))
    expect('E9 negative: W\' inflated by 1e-5 passes R1 and R3 but fails R2', r1 and r3 and not r2)


def pyth(t):
    """(cos, sin) of the angle 2*atan(t): exact rational point on the unit circle."""
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


T6 = F(46838146, 10**8)       # six squares: tan(theta/2), E1's value is ~0.4683814595
T7 = F(330948675, 10**9)      # square 7:    tan(theta/2), E1's value is ~0.3309486747
KAPPA = F(1, 200000)          # neighbourhood radius (radians) certified by inflation
SIX = [0, 3, 4, 5, 8, 13]


def robust_witness():
    """W' = Team B's witness centres (unchanged) with tilts theta' close to E1's."""
    L, sq = K.load(os.path.join(INP, 'witness_E1class_L465.json'))
    c6, s6 = pyth(T6)
    c7, s7 = pyth(T7)
    out = []
    for i, (x, y, c, s) in enumerate(sq):
        if i in SIX:
            out.append((x, y, c6, s6))
        elif i == 7:
            out.append((x, y, c7, s7))
        else:
            assert c == 1 and s == 0
            out.append((x, y, c, s))
    return L, out


def part_F():
    L, sq = robust_witness()
    expect('F0 W\' tilts are exact unit vectors; zero-tilt squares unchanged',
           all(c * c + s * s == 1 for (_, _, c, s) in sq))
    # (i) the uninflated configuration
    ok1, m1 = K.check_R1(L, sq)
    ok2, g2, _ = K.check_R2(L, sq)
    ok3, m3, _ = K.check_R3(sq)
    print('   W\' at 93/20: R1 %s (%.3e)  R2 %s (max G %.3e)  R3 %s (%.3e)' % (ok1, float(m1), ok2, g2, ok3, m3))
    expect('F1 W\' satisfies R1, R2 (4 directions), R3 at L = 93/20', ok1 and ok2 and ok3)
    # (ii) inflation certificate: every square replaced by the concentric copy of side 1+kappa
    inf = [(x, y, c, s, 1 + KAPPA) for (x, y, c, s) in sq]
    t = time.time()
    i1, n1 = K.check_R1(L, inf)
    i2, h2, _ = K.check_R2(L, inf)
    i3, n3, _ = K.check_R3(inf)
    print('   inflated (side 1+%s): R1 %s (%.3e)  R2 %s (max G %.3e)  R3 %s (%.3e)  [%.1fs]'
          % (KAPPA, i1, float(n1), i2, h2, i3, n3, time.time() - t))
    expect('F2 inflated W\' (side 1+kappa, kappa = 5e-6) satisfies R1, R2, R3 at L = 93/20', i1 and i2 and i3)
    # (iii) E1's tilt vector lies in the certified fold-neighbourhood
    E = json.load(open(os.path.join(ROOT, 'archive/legacy_workspace/candidate_data.json')))
    e1 = [(F(q['cos']), F(q['sin'])) for q in E['squares']]
    zeros_exact = all(e1[i] == (F(1), F(0)) for i in range(17) if i not in SIX and i != 7)
    expect('F3 E1\'s ten remaining squares have (cos, sin) = (1, 0) exactly in the data', zeros_exact)
    t0 = F(E['t0'])
    c6e = (1 - t0 * t0) / (1 + t0 * t0)
    same_six = all(abs(e1[i][0] - c6e) < F(1, 10**58) for i in SIX)
    expect('F4 E1\'s six squares all have tan(theta/2) = t0 (data agrees to < 1e-58)', same_six)
    c7e, s7e = e1[7]
    t7e = s7e / (1 + c7e)
    # |theta' - theta_E1| = 2|atan t' - atan t_E1| <= 2|t' - t_E1| (atan is 1-Lipschitz);
    # folds differ by at most the signed difference.
    d6 = 2 * abs(T6 - t0)
    d7 = 2 * abs(T7 - t7e)
    dmax = max(d6, d7)
    print('   fold distance E1 -> theta\': six squares <= %.3e rad, square 7 <= %.3e rad, kappa = %.1e'
          % (float(d6), float(d7), float(KAPPA)))
    expect('F5 max_i |fold(E1_i) - fold(theta\'_i)| <= 2e-9 < kappa (margin covers any data error < 1e-10)',
           dmax <= F(2, 10**9) and dmax + F(1, 10**10) < KAPPA)
    # (iv) informational: no sign variant of the deflated squares is a packing
    tilted = SIX + [7]
    npk = 0
    for signs in itertools.product([1, -1], repeat=7):
        var = list(sq)
        for i, e in zip(tilted, signs):
            x, y, c, s = var[i]
            var[i] = (x, y, c, e * s)
        defl = [(x, y, c, s, 1 - KAPPA) for (x, y, c, s) in var]
        okp, _ = K.check_packing(defl)
        npk += okp
    expect('F6 for all 128 sign variants the deflated squares (side 1-kappa) overlap: no tilt vector '
           'in the neighbourhood makes W\' an actual packing', npk == 0)
    with open(os.path.join(HERE, 'robust_witness_E1tilts_L465.json'), 'w') as fh:
        json.dump({'L': str(L), 'kappa': str(KAPPA), 'T6': str(T6), 'T7': str(T7),
                   'provenance': 'centres copied from Team B witness_E1class_L465.json (blob ed60a98); '
                                 'tilts: six squares 2*atan(T6), square 7 2*atan(T7), others 0',
                   'squares': [{'x': str(x), 'y': str(y), 'cos': str(c), 'sin': str(s)} for (x, y, c, s) in sq]},
                  fh, indent=1)
    RESULTS['F_kappa'] = str(KAPPA)
    RESULTS['F_fold_distance_E1'] = '%.3e' % float(dmax)


if __name__ == '__main__':
    t0 = time.time()
    L, sq = part_A()
    part_B(L, sq)
    part_C(sq)
    part_D(sq)
    part_E()
    part_F()
    out = os.path.join(HERE, 'check_p4_output.json')
    with open(out, 'w') as fh:
        json.dump(RESULTS, fh, indent=1, sort_keys=True)
    print('total %.1fs' % (time.time() - t0))
    print('CHECK-P4: ' + ('ALL EXPECTATIONS MET' if not FAIL else 'FAILURES: %s' % FAIL))
