"""Adversary's harness for the PRODUCER's box tests (a test, not a certificate; row F1 or any row).
Imports the producer's code from PRODDIR (a replay copy or a MUTATED copy, see adv_mutants.py).
Stronger than the producer's own tests in three ways:
  A. lower bounds on NON-degenerate boxes also at the 49 dense probe points (lb_chord on the
     extended LINT of certify_dense2, D2.probe_lb) and for interval probes (RR.point_lb with
     slo < shi, as used by the midpoint probes), wall-targeted;
  B. end-to-end on actual 1D configurations (as in adv_selftest part B) the producer's
     SH.dead_box, D.dead_dense, D2.dead2 must not refute the point box NOR random boxes
     containing the point, and SH/D/D2 shave() must keep the point;
  C. rows other than F1 (the producer's tests only use F1).
Usage: python adv_probe_producer.py PRODDIR [ROW] [NA] [NB] [SEED]
Prints 'HARNESS OK ...' or raises AssertionError at the first unsound evaluation.
"""
import sys, random
from fractions import Fraction as F
sys.path.insert(0, sys.argv[1])
import certify_m5 as C          # noqa: E402
import certify_m6 as E          # noqa: E402
import certify_refined as RR    # noqa: E402
import certify_shave as SH      # noqa: E402
import certify_dense as D       # noqa: E402
import certify_dense2 as D2     # noqa: E402

row = sys.argv[2] if len(sys.argv) > 2 else 'F1'
NA_ = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
NB_ = int(sys.argv[4]) if len(sys.argv) > 4 else 200
rng = random.Random(int(sys.argv[5]) if len(sys.argv) > 5 else 4242)
V = C.V
K = E.row_constants(row)
PR = D.probes(K)
K2, PIDX = D2.setup(K)
rr = [r for r in C.ROWS if r[0] == row][0]
(dcl, dch), (dsl, dsh) = C.trig(rr[1], rr[2])
(bcl, bch), (bsl, bsh) = C.trig(rr[3], 'deg')


def rf(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * F(rng.randrange(den + 1), den)


def rand_square(near_beta=False):
    while True:
        tau = rf(F(6, 100) if near_beta else F(0), F(1, 10))
        s = 2 * tau / (1 + tau * tau); c = (1 - tau * tau) / (1 + tau * tau)
        if dsh < s <= bsl:
            return c, s, c + s


def chord(T, u):
    c, s, w = T
    u = abs(u)
    if u >= w / 2:
        return F(0)
    return min(1 / c, (w / 2 - u) / (c * s))


wlo = K['wd_lo'] / 2
nA = 0
for trial in range(NA_):
    T = rand_square(); w = T[2]
    x = (w / 2 + rf(F(0), F(3, 100))) if trial % 3 == 0 else ((V - w / 2 - rf(F(0), F(3, 100))) if trial % 3 == 1 else rf(w / 2, V - w / 2))
    xlo = max(wlo, x - rf(F(0), F(1, 10))); xhi = min(V - wlo, x + rf(F(0), F(1, 10)))
    # probe points as lines (dense2 wall-aware bound) and D2.probe_lb
    idx = 8 + rng.randrange(49)
    s = K2['LINT'][idx][0]
    act = chord(T, x - s)
    lb1 = E.lb_chord(K2, (xlo, xhi), False, idx)
    lb2 = D2.probe_lb(K2, (xlo, xhi), idx)
    assert lb1 <= act and lb2 <= act, ('probe LB unsound', row, trial, [str(v) for v in (x, xlo, xhi, s, lb1, lb2, act)])
    # interval probe (midpoint style): s ranges in [slo, shi]
    slo = rf(F(1, 2), V - F(1, 2)); shi = slo + rf(F(0), F(1, 20)); sp = rf(slo, shi)
    lb3 = RR.point_lb(K, (xlo, xhi), slo, shi)
    assert lb3 <= chord(T, x - sp), ('interval probe LB unsound', row, trial)
    # lines: random phase, lb_chord with the true J flag
    cc = rf(K['c_lo'], K['c_hi'])
    q = [cc + j * K['S'] for j in range(4)]; r = [V - t for t in q]
    Ls = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]
    L = rng.randrange(8)
    inJ = abs(x - Ls[L]) < C.ell(K['R'], w) / 2
    lb4 = E.lb_chord(K, (xlo, xhi), inJ, L)
    act4 = chord(T, x - Ls[L])
    assert lb4 <= act4 or (inJ and lb4 == K['R'] and act4 > K['R']), ('line LB unsound', row, trial)
    nA += 1

S = K['S']
nB = 0; skipped = 0; boxes = 0
while nB < NB_:
    m = rng.randrange(6, 13)
    Ts = [rand_square(True) for _ in range(3)] + [rand_square() for _ in range(m - 3)]
    xs = [rf(K['Pm'][0], K['Pp'][0])]
    okc = True
    for k in (1, 2):
        lo = max(K['Pm'][k], xs[-1] + (1 / Ts[k - 1][2] + 1 / Ts[k][2]) / 2)
        if lo > K['Pp'][k]:
            okc = False; break
        xs.append(rf(lo, K['Pp'][k]))
    if not okc:
        skipped += 1; continue
    for T in Ts[3:]:
        w = T[2]; u = rng.random()
        xs.append(w / 2 + rf(F(0), F(1, 100)) if u < 0.2 else (V - w / 2 - rf(F(0), F(1, 100)) if u < 0.4 else rf(w / 2, V - w / 2)))
    c = rf(K['c_lo'], K['c_hi'])
    q = [c + j * S for j in range(4)]; r = [V - t for t in q]
    Ls = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]
    Js = [{L for L in range(8) if abs(x - Ls[L]) < C.ell(K['R'], T[2]) / 2} for T, x in zip(Ts, xs)]
    if not (all(C.PIN_R[P] <= Js[k] for k, P in enumerate(['P1', 'P2', 'P3'])) and all(tuple(sorted(J)) in C.INTS for J in Js)):
        skipped += 1; continue
    lineT = [sum(chord(T, x - Ls[L]) for T, x in zip(Ts, xs)) for L in range(8)]
    probeT = [[sum(chord(T, x - s) for T, x in zip(Ts, xs)) for s in PR[k]] for k in range(7)]
    mids = []
    for i1, i2 in ((0, 1), (1, 2)):
        mu = (xs[i1] + xs[i2]) / 2
        for k in range(7):
            if Ls[k] < mu < Ls[k + 1]:
                mids.append((k, sum(chord(T, x - mu) for T, x in zip(Ts, xs))))

    def fits(a):
        n = [0] * 8
        for k, v in enumerate(a):
            n[k] += v; n[k + 1] += v
        return (all(K['H'] * n[L] + lineT[L] <= V for L in range(8))
                and all(K['H'] * a[k] + ld <= V for k in range(7) for ld in probeT[k])
                and all(K['H'] * a[k] + ld <= V for k, ld in mids))
    if not fits([0] * 7):
        skipped += 1; continue
    a = [0] * 7
    order = list(range(7)); rng.shuffle(order)
    for k in order:
        while True:
            a[k] += 1
            if not fits(a):
                a[k] -= 1; break
    nAv = [0] * 8
    for k, v in enumerate(a):
        nAv[k] += v; nAv[k + 1] += v
    tests = (('shave', lambda bx: SH.dead_box(K, bx, Js, a, nAv)),
             ('dense', lambda bx: D.dead_dense(K, PR, bx, Js, a, nAv)),
             ('dense2', lambda bx: D2.dead2(K, K2, PIDX, bx, Js, a, nAv)))
    for nm, fn in tests:
        assert not fn([(x, x) for x in xs]), ('POINT REFUTED by producer test', nm, row, m, a)
    for _ in range(2):
        bx = [(max(wlo, x - rf(F(0), F(1, 20))), min(V - wlo, x + rf(F(0), F(1, 20)))) for x in xs]
        for k in range(3):
            bx[k] = (max(bx[k][0], K['Pm'][k]), min(bx[k][1], K['Pp'][k]))
        for nm, fn in tests:
            assert not fn(bx), ('BOX CONTAINING AN ACTUAL POINT REFUTED by producer test', nm, row, m, a)
        sb = SH.shave(K, bx, Js, a, nAv)
        assert sb is not None and all(lo <= x <= hi for (lo, hi), x in zip(sb, xs)), ('SH.shave lost point', row, m)
        sb = D2.shave(K, K2, PIDX, bx, Js, a, nAv)
        assert sb is not None and all(lo <= x <= hi for (lo, hi), x in zip(sb, xs)), ('D2.shave lost point', row, m)
        boxes += 1
    nB += 1
print('HARNESS OK (%s): %d LB checks (probe points on boxes, interval probes, lines); %d actual instances, '
      '%d random boxes x 3 tests + 2 shaves; skipped %d' % (row, nA, nB, boxes, skipped))
