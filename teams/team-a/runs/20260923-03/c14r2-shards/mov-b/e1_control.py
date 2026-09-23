"""e1_control.py -- shard mov-b negative control (own code, exact Fractions).
The exclusions of this shard concern only C14^m: EXACTLY three unsigned tilts in (1/64, pi/4].
Counts squares of E1 with tilt > 1/64 exactly.  For direction (c, s) the unsigned tilt t in
[0, pi/4] has tan t = r = min(|c|,|s|)/max(|c|,|s|).  For x = 1/64: tan x >= x and
tan x <= x/(1 - x^2/2) (sin x <= x, cos x >= 1 - x^2/2).  So r > x/(1-x^2/2) => t > x and
r <= x => t <= x.  Inputs: archive/legacy_workspace/candidate_data.json (E1 at U, 60-digit
decimals read as exact rationals) and Team B's exact rational packing at L = V
(git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json).
Run from anywhere: /opt/homebrew/bin/python3 e1_control.py   -> E1 CONTROL PASS"""
import json, os, subprocess
from fractions import Fraction as Q
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
X = Q(1, 64); HI = X / (1 - X * X / 2)
a = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
b = json.loads(subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "-C", ROOT, "show",
                               "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                              capture_output=True, text=True, check=True).stdout)
ok = True
for name, d in (("E1 at U", a), ("E1 at V (Team B)", b)):
    big = und = 0
    for sq in d["squares"]:
        c, s = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
        r = min(c, s) / max(c, s)
        big += r > HI
        und += (X < r <= HI)
    print(name, "squares", len(d["squares"]), "tilt>1/64:", big, "undecided:", und)
    ok &= len(d["squares"]) == 17 and und == 0 and big != 3
print("E1 CONTROL PASS" if ok else "E1 CONTROL FAIL")
