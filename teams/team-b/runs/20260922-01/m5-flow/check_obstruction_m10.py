"""Exact obstruction (not a packing): the refined positional system used for M6-M9
(certify_refined.py / certify_shave.py: eight line budgets, midpoint gap probes, pins, chain,
J-membership, wall-coupled widths) is FEASIBLE at m = 10 tilted squares (row F1).
Hence that system alone cannot exclude m = 10; the dense fixed gap probes of certify_dense.py
are needed (and do refute this point).

Witness: pattern  P1:{r3,q1}  P2:{r2,q2}  P3:{r1,q3}  extras 4 x {q0,r3}, 3 x {q3,r0};
pair vector a = (0,0,3,0,3,0,1) (seven A squares: 3 on (q1,r2), 3 on (q2,r1), 1 on (q3,r0));
centres P1 = P1^- + 1/2500, P2 = P1 + D, P3 = P1 + 2D with D = 894857/10^6, four left extras at
x_l = w_beta^+/2 - 10^-12, three right extras at V - x_l.
Checks (Fractions): pattern survives the capacity count and pin filter; a is an admissible pair
vector; every test of certify_shave.dead_box passes on the degenerate box (exact margins
reported); certify_dense.dead_dense refutes it (the violated dense probe is reported).
Replay: python check_obstruction_m10.py  -> 'M10 OBSTRUCTION OK ...'
"""
from fractions import Fraction as F
import certify_m5 as C
import certify_m6 as E
import certify_refined as RR
import certify_shave as SH
import certify_dense as D

V = C.V
K = E.row_constants('F1')
N = C.NAMES
Jn = [['r3', 'q1'], ['r2', 'q2'], ['r1', 'q3']] + [['q0', 'r3']] * 4 + [['q3', 'r0']] * 3
Js = [set(N.index(n) for n in J) for J in Jn]
a = (0, 0, 3, 0, 3, 0, 1)
m = len(Js)
P1 = K['Pm'][0] + F(1, 2500)
Dd = F(894857, 10 ** 6)
xl = K['wb_hi'] / 2 - F(1, 10 ** 12)
xs = [P1, P1 + Dd, P1 + 2 * Dd] + [xl] * 4 + [V - xl] * 3

# 1. the pattern is a survivor of the exact capacity count (and of the pin filter)
pats, _ = SH.patterns(K, m)
key = (tuple(sorted(Js[0])), tuple(sorted(Js[1])), tuple(sorted(Js[2])),
       tuple(sorted(tuple(sorted(J)) for J in Js[3:])))
match = [p for p in pats if (p['P1'], p['P2'], p['P3'], tuple(sorted(p['extras']))) == key]
assert len(match) == 1, 'pattern not a survivor'
caps = match[0]['caps']
# 2. a is an admissible pair vector for these capacities, with 17 - m A squares
assert tuple(a) in RR.pair_avecs(caps, 17 - m)
nA = [0] * 8
for k, v in enumerate(a):
    nA[k] += v; nA[k + 1] += v

# 3. exact margins of every test at the point
bx = [(x, x) for x in xs]
marg = []
for i, J in enumerate(Js):
    for L in range(8):
        umin, umax = E.offsets(K, xs[i], xs[i], L)
        marg.append(('J', i, N[L], K['lRin'] - umin if L in J else umax - K['lRout']))
    marg.append(('wall', i, min(xs[i] - K['wd_lo'] / 2, V - K['wd_lo'] / 2 - xs[i])))
for i in range(3):
    marg.append(('pin', i, min(xs[i] - K['Pm'][i], K['Pp'][i] - xs[i])))
marg.append(('chain', 1, xs[1] - xs[0] - K['b']))
marg.append(('chain', 2, xs[2] - xs[1] - K['b']))
for L in range(8):
    marg.append(('line', N[L], V - K['H'] * nA[L] - sum(E.lb_chord(K, bx[i], L in J, L) for i, J in enumerate(Js))))
for (i1, i2) in ((0, 1), (1, 2)):
    mu = (xs[i1] + xs[i2]) / 2
    k = RR.gap_of(K, mu, mu)
    assert k is not None
    marg.append(('midprobe', k, V - K['H'] * a[k] - 2 * E.g(K['wb_hi'], (xs[i2] - xs[i1]) / 2)
                 - sum(RR.point_lb(K, bx[i], mu, mu) for i in range(m) if i not in (i1, i2))))
mn = min(v[-1] for v in marg)
assert mn > 0, [v for v in marg if v[-1] <= 0]
assert not SH.dead_box(K, bx, Js, a, nA)
# the certificates' own B&B cannot refute any box containing this point
ok, _ = SH.refute(K, Js, a, max_nodes=2000)
assert not ok

# 4. the dense probes refute it
PR = D.probes(K)
assert D.dead_dense(K, PR, bx, Js, a, nA)
worst = None
for k in range(7):
    for s in PR[k]:
        tot = K['H'] * a[k]
        for i, J in enumerate(Js):
            v = RR.point_lb(K, bx[i], s, s)
            if k in J and k + 1 in J and v < K['R']:
                v = K['R']
            tot += v
        if worst is None or tot - V > worst[0]:
            worst = (tot - V, k, s)
print('M10 OBSTRUCTION OK: refined system (no dense probes) feasible at m=10, min margin %.6f;'
      ' dense probe in gap (%s,%s) at s=%.6f exceeds V by %.6f'
      % (float(mn), N[worst[1]], N[worst[1] + 1], float(worst[2]), float(worst[0])))
print('centres:', [str(x) for x in xs])
