"""e1_control.py -- mandatory negative control.  E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals
read as exact rationals) is an actual packing at L = U < V.  Exact check that E1 is NOT in the class C14 (it has more
than three unsigned tilts above 1/64), so neither Theorem SI20FD nor any certificate here concerns it.
Tilt test: with (c, s) = (cos, sin) of the recorded angle (exact decimals, |c^2+s^2-1| tiny), the unsigned tilt
t = min over k of |theta - k pi/2|; we decide t > 1/64 by min(|s|, |c|) > sin(1/64)*(1+1e-9) + tolerance, using
sin(1/64) <= 1/64.  Prints 'E1 CONTROL PASS'."""
import json, os, sys
from fractions import Fraction as F
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "..")
path = os.path.join(root, "archive", "legacy_workspace", "candidate_data.json")
d = json.load(open(path))
L = F(d["L"]); V = F(11689, 2500)
assert L < V
big = 0
for sq in d["squares"]:
    c, s = F(sq["cos"]), F(sq["sin"])
    assert abs(c * c + s * s - 1) < F(1, 10 ** 50)
    # distance of the orientation to the nearest axis: min(|s|,|c|) = sin(t) for t in [0, pi/4]
    m = min(abs(c), abs(s))
    if m > F(1, 64) + F(1, 10 ** 40):      # sin t > 1/64 >= sin(1/64)  =>  t > 1/64
        big += 1
print("E1: L = %.12f < V; squares with unsigned tilt > 1/64: %d (C14 requires exactly 3)" % (float(L), big))
assert big > 3      # at least big tilts exceed 1/64, so E1 is not in C14
print("E1 CONTROL PASS")
