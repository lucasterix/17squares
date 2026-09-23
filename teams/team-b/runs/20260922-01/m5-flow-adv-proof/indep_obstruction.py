"""Independent exact check of Proposition 'exact obstruction' (m = 10, row F1) of M5_THEOREM.tex,
at a SINGLE COMMON phase c (the producer's checker decouples the phase per test), and of its
refutation by a dense gap probe (Lemma 'dense gap probes').  Adversary m5-flow-adv-proof.
Stdlib only; uses only indep_rows.py (own kernel, master table) from this directory.

Stated refined system (Sec. 'refined'), checked in its genuinely-satisfied direction:
  radii(i):  x_T > w(delta)/2 (checked with the upper bound wdh), W(x) = min(w(beta), 2x, 2(V-x));
  radii(ii): L in J  -> |x-L| < l_R(w(delta))/2   (checked against the LOWER bound l_R(wdh)/2),
             L notin J -> |x-L| >= l_R(w(beta))/2  (checked against the UPPER bound l_R(wbl)/2);
  pins, chain gaps >= b;
  line budgets H n_a(L) + sum_T chord_T(L) <= V with chord_T(L) = max(g(W,u), R + eps) if L in J
     else g(W,u); g is nonincreasing in W, so the value with W_lo = min(wbl, 2x, 2(V-x)) is an
     upper bound of the smallest admissible chord;
  midpoint gap budgets H a_k + 2 g(w(beta), gap/2) + sum_others g(W, |x-mu|) <= V.
Pattern: P1 {r3,q1}, P2 {r2,q2}, P3 {r1,q3}, 4 x {q0,r3}, 3 x {q3,r0}; a = (0,0,3,0,3,0,1); the
capacity count and the pair-vector condition are rechecked with an own capacity function.
Centres: exactly those printed by check_obstruction_m10.py (check_obstruction_m10.out).
Replay: python indep_obstruction.py  -> 'INDEP OBSTRUCTION OK ...'
"""
from fractions import Fraction as F
import indep_rows as IR

V = IR.V
row = IR.T.splitlines()[0].split()
assert row[0] == 'F1'
S, b = F(row[5]), F(row[7])
H = F(1); R = V - 4 * H
(cdl, cdh), (sdl, sdh) = IR.cs_bounds(F(1, 64), 'rad')
(cbl, cbh), (sbl, sbh) = IR.cs_bounds(F('8.28'), 'deg')
wdl, wdh, wbl, wbh = cdl + sdl, cdh + sdh, cbl + sbl, cbh + sbh
_, ok, _, _, _, cm, cp = IR.check_row(IR.T.splitlines()[0])
assert all(ok.values())
Pm = [1 + (2 * k - 1) * b / 2 for k in (1, 2, 3)]
Pp = [V - 1 - (7 - 2 * k) * b / 2 for k in (1, 2, 3)]

xl = F(566793450576451567689340884127349630666030523, 10 ** 45)
xr = F(4108806549423548432310659115872650369333969477, 10 ** 45)
X = [F(288295557, 200000000), F(467266957, 200000000), F(646238357, 200000000)] + [xl] * 4 + [xr] * 3
NAMES = ['q0', 'r3', 'q1', 'r2', 'q2', 'r1', 'q3', 'r0']
Jn = [['r3', 'q1'], ['r2', 'q2'], ['r1', 'q3']] + [['q0', 'r3']] * 4 + [['q3', 'r0']] * 3
Js = [set(NAMES.index(n) for n in J) for J in Jn]
a = (0, 0, 3, 0, 3, 0, 1)
PIN_H = [{2}, {3, 4}, {5}]


def lines(c):
    q = [c + j * S for j in range(4)]
    r = [V - x for x in q]
    return [q[0], r[3], q[1], r[2], q[2], r[1], q[3], r[0]]


def g(W, u):
    if u >= F(1, 2):
        return F(0)
    return min(F(1), max(F(0), (W - 2 * u) / (W * W - 1)))


def cap(nH, nR):
    best = -1
    for n in range(8):
        tot = H * (n + nH) + R * nR
        if (tot < V) if nR > 0 else (tot <= V):
            best = n
    return best


def check_at(c):
    Ls = lines(c)
    assert all(Ls[i] < Ls[i + 1] for i in range(7))
    marg = []
    lRin_lo = IR.ell(R, wdh) / 2          # <= l_R(w(delta))/2
    lRout_hi = IR.ell(R, wbl) / 2         # >= l_R(w(beta))/2
    for i, x in enumerate(X):
        marg.append(('wall', i, x - wdh / 2))
        marg.append(('wallR', i, V - wdh / 2 - x))
        for L in range(8):
            u = abs(x - Ls[L])
            marg.append(('J', i, NAMES[L], lRin_lo - u if L in Js[i] else u - lRout_hi))
    for k in range(3):
        marg.append(('pin', k, min(X[k] - Pm[k], Pp[k] - X[k])))
    marg.append(('chain', 1, X[1] - X[0] - b)); marg.append(('chain', 2, X[2] - X[1] - b))
    nA = [0] * 8
    for k, v in enumerate(a):
        nA[k] += v; nA[k + 1] += v
    for L in range(8):
        tot = H * nA[L]
        for i, x in enumerate(X):
            Wlo = min(wbl, 2 * x, 2 * (V - x))
            v = g(Wlo, abs(x - Ls[L]))
            tot += max(v, R) if L in Js[i] else v
        marg.append(('line', NAMES[L], V - tot))      # strict slack needed when some T has L in J
    for (i1, i2) in ((0, 1), (1, 2)):
        mu = (X[i1] + X[i2]) / 2
        k = [k for k in range(7) if Ls[k] < mu < Ls[k + 1]]
        assert len(k) == 1
        k = k[0]
        tot = H * a[k] + 2 * g(wbl, (X[i2] - X[i1]) / 2)
        for i, x in enumerate(X):
            if i not in (i1, i2):
                tot += g(min(wbl, 2 * x, 2 * (V - x)), abs(x - mu))
        marg.append(('midprobe', k, V - tot))
    return min(marg, key=lambda t: t[-1])


# capacity count and pair vector with an own capacity function
caps = []
for L in range(8):
    nH = sum(1 for k in range(3) if L in PIN_H[k])
    nR = sum(1 for i, J in enumerate(Js) if L in J and not (i < 3 and L in PIN_H[i]))
    caps.append(cap(nH, nR))
loads = [(a[k - 1] if k > 0 else 0) + (a[k] if k < 7 else 0) for k in range(8)]
assert sum(a) == 17 - len(X) and all(l <= c_ for l, c_ in zip(loads, caps)), (caps, loads)
print('caps', caps, 'loads', loads)

worst = []
for c in (cm + (cp - cm) / 1000, (cm + cp) / 2, cp - (cp - cm) / 1000):
    w = check_at(c)
    assert w[-1] > 0, w
    worst.append(w)
print('stated system satisfied at three common phases; smallest slack per phase:',
      [(t[:-1], float(t[-1])) for t in worst])

# dense probe refutation (Lemma dense), lower bounds with W_hi = min(wbh, 2x, 2(V-x))
c = (cm + cp) / 2
Ls = lines(c)
best = None
for j in range(1, 400):
    s = Ls[0] + (Ls[1] - Ls[0]) * j / 400
    tot = H * a[0]
    for i, x in enumerate(X):
        v = g(min(wbh, 2 * x, 2 * (V - x)), abs(x - s))
        if 0 in Js[i] and 1 in Js[i]:
            v = max(v, R)
        tot += v
    if best is None or tot - V > best[0]:
        best = (tot - V, s)
assert best[0] > 0
print('INDEP OBSTRUCTION OK: witness solves the stated single-phase system (min slack %.6f);'
      ' dense probe in (q0,r3) at s=%.6f exceeds V by %.6f' % (float(min(t[-1] for t in worst)),
                                                              float(best[1]), float(best[0])))
