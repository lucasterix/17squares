"""e1_control.py -- c14r2-merge negative control (own code; exact Fractions; no assert statements).

Every exclusion in this merge concerns ONLY the class C14: EXACTLY three unsigned tilts in (1/64, pi/4]
(the other fourteen <= 1/64).  E1 is an actual admissible packing at U < V and must not be excluded.
For a square with direction (c, s) the unsigned tilt t in [0, pi/4] satisfies tan t = r = min(|c|,|s|) /
max(|c|,|s|) (scale-free, so the 60-digit decimals need not be exactly unit).  With x = 1/64:
x <= tan x <= x / (1 - x^2/2) (sin x <= x, cos x >= 1 - x^2/2 > 0).  Hence r > x/(1-x^2/2) => t > 1/64
and r <= x => t <= 1/64; anything in between is reported 'undecided' (none occurs).
Inputs: archive/legacy_workspace/candidate_data.json (E1 at U, decimals read as exact rationals) and
Team B's exact rational packing at L = V (git show 49d4f23:.../lp-branch/e1_rational_at_V.json).
Usage: /opt/homebrew/bin/python3 e1_control.py   -> 'E1 CONTROL PASS' (exit 0) or FAIL (exit 1)
"""
import json
import os
import subprocess
import sys
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
for _ in range(5):
    ROOT = os.path.dirname(ROOT)
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"


def count(d):
    x = Q(1, 64)
    hi = x / (1 - x * x / 2)
    big = small = und = 0
    for sq in d["squares"]:
        c, s = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
        r = min(c, s) / max(c, s)
        if r > hi:
            big += 1
        elif r <= x:
            small += 1
        else:
            und += 1
    return len(d["squares"]), big, small, und


def main():
    a = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    b = json.loads(subprocess.run([GIT, "-C", ROOT, "show",
                                   "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                                  capture_output=True, text=True, check=True).stdout)
    ok = True
    for name, d in (("E1 at U", a), ("E1 at V (Team B, exact rational)", b)):
        n, big, small, und = count(d)
        print(f"{name}: squares {n}, tilt > 1/64: {big}, tilt <= 1/64: {small}, undecided: {und}")
        ok = ok and n == 17 and und == 0 and big != 3
    print("E1 CONTROL PASS (E1 is not in C14: it has more than three tilts > 1/64)" if ok else "E1 CONTROL FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
