"""Negative control of the adversary's OWN box refuter on a known relaxation witness.
The producer's m = 10 witness (check_obstruction_m10.out; verified in adv_obs10.py) is an actual
point of the NON-dense F1 system with minimum slack 0.000400.  Hence adv_box must NOT refute its
case with dense=False (point box alive, shave keeps the point, refute() does not return True),
and it must refute the point and the whole case with dense=True (as in results/F1_m10_full.json).
Exact Fractions throughout.  Usage: python adv_obs10_box.py
"""
import re
from fractions import Fraction as F
import adv_kernel as AK
import adv_box as AB

R = AB.Row('F1')
N = AK.NAMES
Jn = [['r3', 'q1'], ['r2', 'q2'], ['r1', 'q3']] + [['q0', 'r3']] * 4 + [['q3', 'r0']] * 3
Js = [tuple(sorted(N.index(n) for n in J)) for J in Jn]
a = (0, 0, 3, 0, 3, 0, 1)
txt = (AK.PRODUCER / 'check_obstruction_m10.out').read_text(encoding='utf-8')
xs = [F(s) for s in re.findall(r"'(\d+/\d+)'", txt)]
assert len(xs) == 10
pt = [(x, x) for x in xs]

C0 = AB.Case(R, Js, a, False)
r_pt = C0.dead(pt)
init = C0.propagate(C0.init_box())
in_init = all(lo <= x <= hi for (lo, hi), x in zip(init, xs))
sb = C0.shave(init)
kept = sb is not None and all(lo <= x <= hi for (lo, hi), x in zip(sb, xs))
res0 = C0.refute(max_nodes=400)
print('non-dense: point box dead=%s ; point in initial box %s ; shave keeps point %s ; refute() -> %s after %d nodes'
      % (r_pt, in_init, kept, res0[0], res0[1]))
C1 = AB.Case(R, Js, a, True)
r1 = C1.dead(pt)
res1 = C1.refute(max_nodes=400)
print('dense: point box dead=%s ; refute() -> %s after %d nodes, reasons %s' % (r1, res1[0], res1[1], res1[2]))
ok = r_pt is None and in_init and kept and res0[0] is not True and r1 is not None and res1[0] is True
print('OBS10 BOX CONTROL', 'OK' if ok else 'FAILED')
assert ok
