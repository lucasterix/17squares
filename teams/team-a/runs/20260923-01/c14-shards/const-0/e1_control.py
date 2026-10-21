"""e1_control.py -- mandatory negative control (exact Fractions): E1
(archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals)
has 7 unsigned tilts > 1/64 and 10 <= 1/64, so it is outside C14 (exactly three tilts > 1/64)
and no exclusion of this shard applies to it.  sin t = min(|cos|,|sin|) for the unsigned tilt
t in [0,pi/4]; t >= sin t gives '> 1/64' when min > 1/64, and sin t < 1/64 - (1/64)^3/6
<= sin(1/64) gives '< 1/64'.  Run from the repository root."""
import json
from fractions import Fraction as Q
d = json.load(open("archive/legacy_workspace/candidate_data.json"))
lo, hi = Q(1, 64) - Q(1, 64) ** 3 / 6, Q(1, 64)
big = sum(1 for sq in d["squares"] if min(abs(Q(sq["cos"])), abs(Q(sq["sin"]))) > hi)
small = sum(1 for sq in d["squares"] if min(abs(Q(sq["cos"])), abs(Q(sq["sin"]))) < lo)
assert big + small == 17 and big == 7
print("E1: tilts > 1/64:", big, "; tilts < 1/64:", small, "-> outside C14; E1 CONTROL PASS")
