"""Task 4: independent exact check of the producer's m = 10 obstruction (Proposition obs10).
No producer code imported.  The witness centres are read from the producer's printed output
(check_obstruction_m10.out) and ALSO rebuilt from the tex recipe with this kernel's w_beta^+.
Checks: (1) the pattern survives the (independent) capacity count + pin filter and a is an
admissible pair vector; (2) every non-dense test of the system holds at the point, with the
exact minimum slack; (3) the dense probes are violated, maximum excess and where; (4) the same
for the geometric universe (is the pattern geometrically possible?).
Usage: python adv_obs10.py
"""
import re
from fractions import Fraction as F
import adv_kernel as AK
import adv_patterns as AP
import adv_box as AB

V = AK.V
R = AB.Row('F1')
K = R.K
N = AK.NAMES
Jn = [['r3', 'q1'], ['r2', 'q2'], ['r1', 'q3']] + [['q0', 'r3']] * 4 + [['q3', 'r0']] * 3
Js = [tuple(sorted(N.index(n) for n in J)) for J in Jn]
a = (0, 0, 3, 0, 3, 0, 1)
m = len(Js)

txt = (AK.PRODUCER / 'check_obstruction_m10.out').read_text(encoding='utf-8')
xs_prod = [F(s) for s in re.findall(r"'(\d+/\d+)'", txt)]
assert len(xs_prod) == 10
P1 = K['Pm'][0] + F(1, 2500)
D = F(894857, 10 ** 6)
xl = K['wb_hi'] / 2 - F(1, 10 ** 12)
xs_own = [P1, P1 + D, P1 + 2 * D] + [xl] * 4 + [V - xl] * 3
print('producer centres == tex recipe for the pinned squares:', xs_prod[:3] == xs_own[:3],
      '; extras differ from own-kernel recipe by %.2e' % float(abs(xs_prod[3] - xs_own[3])))

for tag, mode in (('len4', 'len4'), ('geo', 'geo')):
    res = AP.enumerate_cases(K, m, use_pin=True, keep=False, mode=mode)
    key = (Js[0], Js[1], Js[2], tuple(sorted(Js[3:])))
    mk = {(k[0], k[1], k[2], tuple(sorted(k[3]))): v for k, v in res['patterns'].items()}
    caps = mk.get(key)
    print('[%s universe] pattern survives: %s caps %s ; a admissible: %s' %
          (tag, caps is not None, caps, caps is not None and a in AP.pair_vectors(list(caps), 17 - m)))

for tag, xs in (('producer centres', xs_prod), ('own-kernel recipe', xs_own)):
    sl = AB.point_violations(R, Js, a, False, xs)
    mn = min(sl, key=lambda t: t[-1])
    print('[%s] non-dense system: %d tests, all hold: %s, min slack %.6f at %s' %
          (tag, len(sl), all((t[-1] > 0 if t[0] in ('Jin',) else t[-1] >= 0) for t in sl), float(mn[-1]), mn[:-1]))
    sd = AB.point_violations(R, Js, a, True, xs)
    pr = [t for t in sd if t[0] == 'probe']
    worst = min(pr, key=lambda t: t[-1])
    k = (worst[1] - 8) // 7; j = (worst[1] - 8) % 7
    print('[%s] dense probes: %d violated of %d; worst excess %.6f in gap (%s,%s) at s=%.6f (exact %s)' %
          (tag, sum(1 for t in pr if t[-1] < 0), len(pr), float(-worst[-1]), N[k], N[k + 1],
           float(R.PROBES[k][j]), -worst[-1]))
