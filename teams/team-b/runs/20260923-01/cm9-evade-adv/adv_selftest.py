"""Self-tests of adv_kernel (adversary cm9-evade-adv): supporting-line chords, one-sided limits,
closed-form chord profile agreement, diagonal chords (float cross-check, labelled), sign invariance.
Replay: python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_selftest.py   -> ADV SELFTEST PASS
"""
import math
import os
import random
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from adv_kernel import Sq, line_total, family_check, ichord

h = F(1, 2)
A = Sq(0, h, h)
assert line_total([A], 'V', F(0)) == 0 and line_total([A], 'V', F(1)) == 0 and line_total([A], 'V', h) == 1
assert line_total([A], 'H', F(1)) == 0 and line_total([A], 'D+', F(0)) == 0 and line_total([A], 'D+', F(1)) == 1
assert line_total([A], 'D-', F(0)) == 1 and line_total([A], 'D-', F(1)) == 0
# one-sided limits: three stacked (overlapping) axis-parallel squares, sum 3 > L = 2 only on the open strip
stack = [Sq(0, h, h), Sq(0, h, 1), Sq(0, h, F(3, 2))]
sl, where, sup = family_check(stack, 'V', F(2))
assert sl == -1 and sup == 3, (sl, where, sup)
# a limit-only excess at a shared edge: square [0,1]x[0,1] and a tilted square crossing x=1
tl = Sq(F(1, 10), F(3, 2), h)
sl2, _, _ = family_check([Sq(0, h, h), Sq(0, h, F(3, 2)), tl], 'V', F(2))
exp = 2 - max(F(2), line_total([tl], 'V', F(1)) + 2)  # left limit at x=1 includes both unit chords
assert sl2 <= exp, (sl2, exp)
# closed-form profile agreement at random offsets (exact)
rng = random.Random(1)
for _ in range(300):
    tau = F(rng.randint(1, 4000), 10000) * rng.choice((1, -1))
    q = Sq(tau, 2, 2)
    c, s = max(abs(q.c), abs(q.s)), min(abs(q.c), abs(q.s))
    d = F(rng.randint(0, 800), 1000)
    for fam, x in (('V', 2 + d), ('V', 2 - d), ('H', 2 + d)):
        ch = line_total([q], fam, x)
        if d <= (c - s) / 2:
            ex = 1 / c
        elif d < (c + s) / 2:
            ex = ((c + s) / 2 - d) / (c * s)
        else:
            ex = F(0)
        assert ch == ex, (tau, d, ch, ex)
# diagonal chords vs rotated-frame profile (FLOAT cross-check only)
for _ in range(300):
    tau = F(rng.randint(1, 4000), 10000) * rng.choice((1, -1))
    q = Sq(tau, 2, 2)
    th = 2 * math.atan(float(tau))
    for fam, sgn_axis in (('D+', 1), ('D-', -1)):
        t = abs(((th - sgn_axis * math.pi / 4) + math.pi / 4) % (math.pi / 2) - math.pi / 4)
        c, s = math.cos(t), math.sin(t)
        dd = rng.uniform(0, 0.8)
        sval = (4 if fam == 'D+' else 0) + dd * math.sqrt(2)
        sF = F(sval)
        ch = float(line_total([q], fam, sF)) * math.sqrt(2)
        d = abs(float(sF) - (4 if fam == 'D+' else 0)) / math.sqrt(2)
        if d <= (c - s) / 2:
            ex = 1 / c
        elif d < (c + s) / 2:
            ex = ((c + s) / 2 - d) / (c * s)
        else:
            ex = 0.0
        assert abs(ch - ex) < 1e-9, (tau, fam, ch, ex)
# sign invariance of all four families (exact)
for _ in range(100):
    tau = F(rng.randint(1, 4000), 10000)
    cx, cy = F(rng.randint(1000, 3000), 1000), F(rng.randint(1000, 3000), 1000)
    for fam in ('V', 'H', 'D+', 'D-'):
        s_ = F(rng.randint(-5000, 9000), 1000)
        assert line_total([Sq(tau, cx, cy, 1)], fam, s_) == line_total([Sq(tau, cx, cy, -1)], fam, s_)
print('ADV SELFTEST PASS')
