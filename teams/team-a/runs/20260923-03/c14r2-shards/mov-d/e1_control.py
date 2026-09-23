"""e1_control.py (mov-d shard, own code, exact Fractions): negative control.
The shard's exclusions concern only packings with EXACTLY three unsigned tilts in (1/64, pi/4]
(class C14, moving-hole patterns si 4 and 136).  Count exactly the squares of E1 with tilt > 1/64:
  - E1 at U: archive/legacy_workspace/candidate_data.json (60-digit decimals read as rationals;
    rounding 1e-59 is far below the margins printed);
  - E1 at V: git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json.
With r = min(|cos|,|sin|)/max(|cos|,|sin|) = tan(t), t in [0,pi/4]:
  r <= 1/64 implies t <= 1/64 (tan x >= x);  r > (1/64)/(1-(1/64)^2/2) implies t > 1/64
  (tan x <= x/(1-x^2/2) since sin x <= x and cos x >= 1-x^2/2 > 0).
Prints E1 CONTROL PASS if both packings are decided and neither has exactly 3 tilts > 1/64."""
import json, os, subprocess
from fractions import Fraction as Q
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
X = Q(1, 64); HI = X / (1 - X * X / 2)
def tally(sq):
    big = small = und = 0
    for s in sq:
        c, n = abs(Q(s["cos"])), abs(Q(s["sin"]))
        r = min(c, n) / max(c, n)
        if r > HI: big += 1
        elif r <= X: small += 1
        else: und += 1
    return big, small, und
u = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))
v = json.loads(subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "-C", ROOT, "show",
    "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"], capture_output=True, text=True, check=True).stdout)
ok = True
for name, d in (("E1 at U", u), ("E1 at V (49d4f23)", v)):
    b, s, x = tally(d["squares"])
    print(f"{name}: {len(d['squares'])} squares; tilt > 1/64: {b}; tilt <= 1/64: {s}; undecided: {x}")
    ok = ok and len(d["squares"]) == 17 and x == 0 and b != 3
print("E1 CONTROL PASS" if ok else "E1 CONTROL FAIL")
