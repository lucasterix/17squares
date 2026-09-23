"""e1_control.py -- resolver adversary-rks1-f0 (own code, exact).  Negative control.

E1 (archive/legacy_workspace/candidate_data.json; 60-digit decimals read as exact rationals) is an
actual packing at L ~ 4.67553 < V.  This resolution excludes NOTHING (it only proves that certain
pair jobs cannot be completed), so E1 cannot be contradicted.  For completeness: E1 is not in C14,
because more than three of its unsigned tilts exceed 1/64.  The unsigned tilt of a square with
rational (cos, sin) data is decided without floats: tilt > 1/64 iff the frame is farther than 1/64
from every axis direction, i.e. min(|sin th|, |cos th|) > sin(1/64); we use
sin(1/64) <= 1/64 and the check min(|cos|,|sin|) > 1/64 (which implies tilt > 1/64 up to the
decimal data error, bounded by the 60-digit precision).
Usage: python3 e1_control.py archive/legacy_workspace/candidate_data.json
"""
import json
import sys
from fractions import Fraction as Q

V = Q(11689, 2500)
D = json.load(open(sys.argv[1]))
L = Q(D["L"])
assert L < V, "E1 L must be < V"
big = 0
for sq in D["squares"]:
    c, s_ = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
    if min(c, s_) > Q(1, 64) + Q(1, 10 ** 50):
        big += 1
print("E1 L < V:", L < V, "| squares:", len(D["squares"]), "| tilts > 1/64 (certified by min(|cos|,|sin|) > 1/64):", big)
assert big > 3, "E1 would be in C14"
print("E1 CONTROL PASS (E1 not in C14; nothing here excludes it)")
