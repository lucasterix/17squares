"""e1_class_check.py -- c14-dep-audit negative control (exact, standard library only).

Reads E1 (archive/legacy_workspace/candidate_data.json; 60-digit decimals taken as exact
rationals) and counts squares with unsigned tilt > 1/64 rad, to confirm that E1 lies
OUTSIDE the class C14 (exactly three tilts > 1/64).  It does not re-check E1's feasibility.

Tilt test: for unsigned tilt t in [0, pi/4], tan t = min(|sin|,|cos|)/max(|sin|,|cos|).
Using x <= tan x <= x + x^3/3 * (1/(1 - x^2)) for 0 < x <= 1/64 (tan series has positive
coefficients bounded by a geometric majorant), t > 1/64 is certified when
tan t > TAN_HI and t <= 1/64 is certified when tan t <= 1/64 (tan increasing).
Note: the stored (cos, sin) are 60-digit decimals, not an exact unit vector; the ratio is
used as the tangent of the recorded orientation, which is what E1's certificate defines
at that precision.  Any square whose ratio lies in the undecided band is reported.

Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-04/c14-dep-audit/e1_class_check.py
Expected last line: E1_CLASS PASS (large=7, small=10, undecided=0)
"""
import json
import os
from fractions import Fraction as Fr

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
data = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))

x = Fr(1, 64)
TAN_LO = x
TAN_HI = x + x ** 3 / 3 / (1 - x * x)

large = small = undecided = 0
for sq in data["squares"]:
    c = abs(Fr(sq["cos"]))
    s = abs(Fr(sq["sin"]))
    r = min(c, s) / max(c, s)
    if r > TAN_HI:
        large += 1
    elif r <= TAN_LO:
        small += 1
    else:
        undecided += 1
assert len(data["squares"]) == 17
ok = (large == 7 and small == 10 and undecided == 0)
print(f"E1_CLASS {'PASS' if ok else 'FAIL'} (large={large}, small={small}, undecided={undecided})")
