"""e1_control.py -- shard mov-a negative control (own code, exact Fractions).
The shard's exclusions concern only C14^m: packings with EXACTLY three unsigned tilts in
(1/64, pi/4]. Count, exactly, the squares with tilt > 1/64 in
  (a) E1 at U: archive/legacy_workspace/candidate_data.json (decimals read as exact rationals);
  (b) Team B's exact rational packing at L = V (git show 49d4f23:.../e1_rational_at_V.json).
For direction (c, s): tan t = r := min(|c|,|s|)/max(|c|,|s|), t in [0, pi/4]. With x = 1/64,
tan x >= x and tan x <= x/(1 - x^2/2) (sin x <= x, cos x >= 1 - x^2/2). So r > x/(1-x^2/2)
implies t > 1/64 and r <= x implies t <= 1/64. Prints E1 CONTROL PASS if every square is
decided and neither packing has exactly three tilts > 1/64."""
import json, os, subprocess
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, *[".."] * 6))
X = Q(1, 64); HI = X / (1 - X * X / 2)
def big(squares):
    n = 0
    for sq in squares:
        c, s = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
        r = min(c, s) / max(c, s)
        assert r > HI or r <= X, "undecided tilt"
        n += r > HI
    return n
a = json.load(open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")))["squares"]
b = json.loads(subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "-C", ROOT, "show",
    "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"], capture_output=True, text=True, check=True).stdout)
sb = b["squares"] if isinstance(b, dict) and "squares" in b else b
na, nb = big(a), big(sb)
print("E1 at U: squares", len(a), "tilts > 1/64:", na)
print("E1 rational at V: squares", len(sb), "tilts > 1/64:", nb)
assert len(a) == 17 and len(sb) == 17 and na != 3 and nb != 3
print("E1 CONTROL PASS")
