"""w_contain.py -- resolver's exact configuration W' refuting the CONTAINMENT variant of family C's
CONJECTURED C2.  W' = the producer's C2 near-miss with Q2's centre moved to
(2337793218/10^9, 2337793218/10^9) (i.e. by (-6895, -6669)/10^9), same tilt m2 = 414211459/10^9,
sigma = -1; Q1 axis-parallel at (s+1/2, s+1/2); r = 1, kappa == 1.  (The shift was found by a small
HEURISTIC scan; everything asserted below is exact Fraction arithmetic.)
Replay: /opt/homebrew/bin/python3 w_contain.py   (expected last line: RESOLVER W' CHECK OK)"""
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc2 import S, D, frame  # noqa: E402
import c2check as C  # noqa: E402

Q2w = ((Fr(2337793218, 10 ** 9), Fr(2337793218, 10 ** 9)), frame(C.m2, -1))
res, FmD, tmax, tsum, big, bad, eta_lo = C.main(Q2=Q2w, label="W' (containment variant)")
assert all(res[k][0] for k in res)                 # both fat intervals meet C_1, both axes
assert all(res[k][2] == 0 for k in res)            # both fat intervals inside [s, 2s+d], both axes
assert FmD > 0                                     # F > D
assert 0 < tmax and 0 < tsum and max(tmax, tsum) < Fr(82202, 10 ** 9) < 2 * eta_lo
print("W' overlap of Q2's fat interval with C_1:", float(res[(2, 0)][1]), float(res[(2, 1)][1]))
print("RESOLVER W' CHECK OK")
