"""e1_control.py -- negative control (own code, exact): E1 (archive/legacy_workspace/candidate_data.json,
60-digit decimals read as exact rationals) is NOT in the class C14 (exactly three unsigned tilts > 1/64),
so no C14 / orbit-20 exclusion of this worker can contain it.  The unsigned tilt of a square with
(cos, sin) = (c, s) is min over quarter turns; tilt > 1/64 is decided exactly by comparing
min(|s|,|c|)/max(|s|,|c|) = tan(tilt) with tan(1/64) enclosed by 1/64 < tan(1/64) < 1/64 + 1/64^3/2
(tan x <= x + x^3/2 for 0<x<1/2).  Run from the repository root or pass the path."""
import json
import os
import sys
from fractions import Fraction as Q

p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../archive/legacy_workspace/candidate_data.json")
d = json.load(open(p))
lo, hi = Q(1, 64), Q(1, 64) + Q(1, 64) ** 3 / 2
big, small, unclear = 0, 0, 0
for sq in d["squares"]:
    c, s = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
    r = min(c, s) / max(c, s)             # tan of the unsigned tilt
    if r > hi:
        big += 1
    elif r <= lo:
        small += 1
    else:
        unclear += 1
print("E1: L = %s..., squares %d, tilts > 1/64: %d, tilts <= 1/64: %d, undecided: %d" % (d["L"][:12], len(d["squares"]), big, small, unclear))
assert unclear == 0 and big != 3
print("E1 CONTROL PASS (E1 has %d tilts > 1/64, so it is not in C14)" % big)
