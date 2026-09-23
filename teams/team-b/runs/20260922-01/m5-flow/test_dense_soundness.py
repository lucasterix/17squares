"""End-to-end soundness test (exact, randomized; a TEST, not a certificate) for the box tests of
certify_shave.py / certify_dense.py / certify_dense2.py (row F1).

Each trial builds an actual one-dimensional configuration: m T squares with rational
Pythagorean tilts in (delta, beta) (tan(t/2) in [0.008, 0.07238]), pinned centres P1<P2<P3
inside the pin intervals with the TRUE chain gaps (1/w_k + 1/w_{k+1})/2, extra centres anywhere
admissible, and a phase c in the window.  It then
  (1) checks the consequences of D3 used by the certificates on this instance: J(P1) >= {r3,q1},
      J(P2) >= {r2,q2}, J(P3) >= {r1,q3}; chords >= H of P1 on q1, P2 on q2,r2, P3 on r1; every
      J-set is a consecutive set of 2-4 lines containing a q- and an r-line;
  (2) chooses the largest pair vector a (greedily) for which the ACTUAL budgets hold
      (H*n_a(L) + actual T chords <= V on the eight lines, at every dense probe point and at the
      pinned midpoints), and
  (3) asserts that none of certify_shave.dead_box, certify_dense.dead_dense, certify_dense2.dead2
      refutes the
      degenerate box {actual centres} (a sound test can never refute an actual solution).
Replay: python test_dense_soundness.py   -> 'DENSE SOUNDNESS OK: N trials, M with a != 0, D3 facts OK'
"""
import random
from fractions import Fraction as F
import certify_m5 as C
import certify_m6 as E
import certify_refined as RR
import certify_shave as SH
import certify_dense as D
import certify_dense2 as D2

V = C.V
rng = random.Random(20260923)
K = E.row_constants('F1')
PR = D.probes(K)
K2, PIDX = D2.setup(K)
assert [[K2['LINT'][i][0] for i in r] for r in PIDX] == PR
S = K['S']
m_lo, m_hi = F(8, 1000), F(7238, 100000)
assert C.trig(C.ROWS[0][3], 'deg')[1][0] > 2 * m_hi / (1 + m_hi ** 2)
assert 2 * m_lo / (1 + m_lo ** 2) > C.trig('1/64', 'rad')[1][1]


def rf(lo, hi, den=10 ** 6):
    return lo + (hi - lo) * F(rng.randrange(den + 1), den)


def sq(lo=m_lo):
    t = rf(lo, m_hi)
    c = (1 - t * t) / (1 + t * t); s = 2 * t / (1 + t * t)
    return c, s, c + s


def chord(T, u):
    c, s, w = T
    u = abs(u)
    if u >= w / 2:
        return F(0)
    return min(1 / c, (w / 2 - u) / (c * s))


trials = 0; nonzero = 0; skipped = 0
while trials < 1500:
    m = rng.randrange(6, 13)
    Ts = [sq(F(65, 1000)) for _ in range(3)] + [sq() for _ in range(m - 3)]   # pinned: near beta (chain fits)
    # pinned centres with true chain gaps inside the pin intervals
    xs = [rf(K['Pm'][0], K['Pp'][0])]
    for k in (1, 2):
        lo = max(K['Pm'][k], xs[-1] + (1 / Ts[k - 1][2] + 1 / Ts[k][2]) / 2)
        if lo > K['Pp'][k]:
            break
        xs.append(rf(lo, K['Pp'][k]))
    if len(xs) < 3:
        skipped += 1
        continue
    for T in Ts[3:]:
        xs.append(rf(T[2] / 2, V - T[2] / 2))
    c = rf(K['c_lo'], K['c_hi'])
    q = [c + j * S for j in range(4)]; r = [V - t for t in q]
    Ls = [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]
    Js = []
    for T, x in zip(Ts, xs):
        half = C.ell(K['R'], T[2]) / 2
        Js.append({L for L in range(8) if abs(x - Ls[L]) < half})
    # (1) D3 consequences on this instance
    for k, P in enumerate(['P1', 'P2', 'P3']):
        assert C.PIN_R[P] <= Js[k], ('pin R', P, Js[k])
        for L in C.PIN_H[P]:
            assert chord(Ts[k], xs[k] - Ls[L]) >= K['H'], ('pin H', P, L)
    for J in Js:
        assert tuple(sorted(J)) in C.INTS, ('J not a window', J)
    # (2) actual T loads and a greedy pair vector satisfying the actual budgets
    lineT = [sum(chord(T, x - Ls[L]) for T, x in zip(Ts, xs)) for L in range(8)]
    gapT = [max(sum(chord(T, x - s) for T, x in zip(Ts, xs)) for s in PR[k]) for k in range(7)]
    mids = []
    for (i1, i2) in ((0, 1), (1, 2)):
        mu = (xs[i1] + xs[i2]) / 2
        kk = [k for k in range(7) if Ls[k] < mu < Ls[k + 1]]
        if kk:
            mids.append((kk[0], sum(chord(T, x - mu) for T, x in zip(Ts, xs))))
    if not (all(lineT[L] <= V for L in range(8)) and all(g <= V for g in gapT)
            and all(load <= V for _, load in mids)):
        skipped += 1                 # the T squares alone already violate an actual budget
        continue
    a = [0] * 7
    order = list(range(7)); rng.shuffle(order)
    for k in order:
        while True:
            a[k] += 1
            nA = [0] * 8
            for j, v in enumerate(a):
                nA[j] += v; nA[j + 1] += v
            ok = all(K['H'] * nA[L] + lineT[L] <= V for L in range(8))
            ok = ok and all(K['H'] * a[j] + gapT[j] <= V for j in range(7))
            ok = ok and all(K['H'] * a[j] + load <= V for j, load in mids)
            if not ok:
                a[k] -= 1
                break
    nA = [0] * 8
    for j, v in enumerate(a):
        nA[j] += v; nA[j + 1] += v
    if any(a):
        nonzero += 1
    # (3) the point box must survive every test
    bx = [(x, x) for x in xs]
    assert not SH.dead_box(K, bx, Js, a, nA), ('shave test refutes an actual point', m, a)
    assert not D.dead_dense(K, PR, bx, Js, a, nA), ('dense test refutes an actual point', m, a)
    assert not D2.dead2(K, K2, PIDX, bx, Js, a, nA), ('dense2 test refutes an actual point', m, a)
    trials += 1
print('DENSE SOUNDNESS OK: %d trials, %d with a != 0, D3 facts OK (skipped %d draws: chain or T-only budget)' % (trials, nonzero, skipped))
