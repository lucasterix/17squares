"""jx_e1.py -- E1 negative control for family A-JX (exact rationals).

E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact
rationals) is an actual packing at U < V.  This checks that E1 is NOT in the
fifteen-core class: the class needs at least fifteen squares with unsigned tilt
<= 1/64 rad.  Unsigned tilt of a square with frame (cos, sin): reduce the angle mod
pi/2 to [-pi/4, pi/4]; tilt <= 1/64  <=>  |tan(reduced)| <= tan(1/64).
Exact test with x = 1/64: x <= tan x <= x/(1 - x^2/2) (sin x <= x, cos x >= 1 - x^2/2).
With t = min(|s/c|, |c/s|) = |tan(reduced angle)|: t <= x certifies near-axis,
t > x/(1 - x^2/2) certifies NOT near-axis; anything in between is reported as unclear.

Replay: /opt/homebrew/bin/python3 jx_e1.py    (expected: 10 near-axis, 7 not; E1 OUTSIDE class)
"""
import json, os
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
data = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
x = Q(1, 64)
TAN_LO = x
TAN_HI = x / (1 - x * x / 2)
near, far, unclear = [], [], []
for sq in data["squares"]:
    c, s = Q(sq["cos"]), Q(sq["sin"])
    t = Q(0) if s == 0 else (abs(s / c) if abs(c) >= abs(s) else abs(c / s))
    if t <= TAN_LO:
        near.append(sq["i"])
    elif t > TAN_HI:
        far.append(sq["i"])
    else:
        unclear.append(sq["i"])
L = Q(data["L"])
V = Q(11689, 2500)
out = {"L_E1": data["L"][:20], "L_lt_V": L < V, "near_axis": near, "not_near_axis": far, "unclear": unclear,
       "in_fifteen_core_class": len(near) + len(unclear) >= 15}
json.dump(out, open(os.path.join(HERE, "e1_control.json"), "w"), indent=1)
print("E1: L < V:", L < V, "| near-axis (tilt <= 1/64):", len(near), near, "| not:", len(far), "| unclear:", unclear)
print("E1", "INSIDE" if out["in_fifteen_core_class"] else "OUTSIDE", "the fifteen-core class")
