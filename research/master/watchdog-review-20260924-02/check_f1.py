"""Check F1 against the actual pinned producer function, not a reimplementation.

The repaired bound below is a master proposal for the stated Tilt domain;
tests are sanity checks. Its analytic justification is in REPORT.md.
"""
from fractions import Fraction as F
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Do not disable assertions")
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "inputs"))
import fd_core as C


def proposed_bound(a, b):
    assert C.MMIN <= a.m0 <= a.m1 <= C.MMAX < 1
    assert C.MMIN <= b.m0 <= b.m1 <= C.MMAX < 1
    assert a.sg in (-1, 1) and b.sg in (-1, 1)
    cs, ss = [], []
    for x in (a.m0, a.m1):
        for y in (b.m0, b.m1):
            cs.append(C.cm(x)*C.cm(y) + a.sg*b.sg*C.am(x)*C.am(y))
            ss.append(a.sg*C.am(x)*C.cm(y) - b.sg*C.cm(x)*C.am(y))
    if min(cs) <= 0 <= max(cs) or min(ss) <= 0 <= max(ss):
        return F(1)
    return min(abs(c)+abs(s) for c, s in zip(cs, ss))


a = C.Tilt(F(41, 100), C.MMAX, 1)
b = C.Tilt(F(41, 100), C.MMAX, -1)
m = F(828427, 2000000)
assert a.m0 < m < a.m1 and m*m+2*m < 1
assert C.am(m) > C.EPS  # sin(t) <= t, hence true tilt > 1/64
c, s = C.cm(m), C.am(m)
actual = abs(c*c-s*s) + abs(2*s*c)
old = C.phi_rel_low(a, b)
assert actual < old
assert proposed_bound(a, b) == 1 <= actual
print("PINNED PRODUCER F1 CONFIRMED")
print("m =", m)
print("old bound =", old)
print("actual support sum =", actual)
print("positive excess =", old-actual)
print("proposed bound =", proposed_bound(a, b))

# Finite controls, NOT a proof of the proposed bound.
count = 0
intervals = [(C.MMIN, F(1, 10)), (F(1, 10), F(3, 10)),
             (F(41, 100), C.MMAX), (C.MMIN, C.MMAX), (m, m)]
for lo, hi in intervals:
    for low, high in intervals:
        for sa in (-1, 1):
            for sb in (-1, 1):
                ta, tb = C.Tilt(lo, hi, sa), C.Tilt(low, high, sb)
                bound = proposed_bound(ta, tb)
                for i in range(9):
                    for j in range(9):
                        x, y = lo+(hi-lo)*F(i, 8), low+(high-low)*F(j, 8)
                        co = C.cm(x)*C.cm(y)+sa*sb*C.am(x)*C.am(y)
                        si = sa*C.am(x)*C.cm(y)-sb*C.cm(x)*C.am(y)
                        assert bound <= abs(co)+abs(si)
                        count += 1
print("PROPOSED BOUND SANITY CHECKS PASS", count)
print("No tree replay or repaired producer release is asserted by this script.")
