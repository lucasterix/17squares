"""e1_control2.py -- NEW (c14-orbit20-2), negative control, exact: the actual packings E1
(archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals) and Team B's exact
rational E1 at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json, copied to
out/e1_rational_at_V.json, sha256 80517f41...) are NOT in C14 (exactly three unsigned tilts > 1/64); so no
statement of this worker (all inside C14^c({(1,1),(2,2)})) can contain them.
tan(unsigned tilt) = min(|c|,|s|)/max(|c|,|s|); 1/64 < tan(1/64) <= (1/64)/(1 - 1/64^2) (tan x <= x/(1-x^2) for 0<x<1),
so r > (1/64)/(1-1/4096) certifies tilt > 1/64 and r <= 1/64 certifies tilt <= 1/64.
Usage (from this directory): python3 e1_control2.py"""
import json
import os
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
LO, HI = Q(1, 64), Q(1, 64) / (1 - Q(1, 4096))
for p in (os.path.join(HERE, "../../../../../archive/legacy_workspace/candidate_data.json"),
          os.path.join(HERE, "out/e1_rational_at_V.json")):
    d = json.load(open(p))
    big = small = und = 0
    for sq in d["squares"]:
        c, s = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
        r = min(c, s) / max(c, s)
        if r > HI:
            big += 1
        elif r <= LO:
            small += 1
        else:
            und += 1
    assert und == 0 and len(d["squares"]) == 17
    print(os.path.basename(p), "L =", d["L"][:14], "tilts > 1/64:", big, "tilts <= 1/64:", small)
    assert big != 3
print("E1 CONTROL2 PASS (neither E1 packing has exactly three tilts > 1/64; both lie outside C14)")
