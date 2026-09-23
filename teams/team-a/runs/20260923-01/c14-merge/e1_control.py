"""e1_control.py -- c14-merge negative control (own code, exact Fractions).

The merged C14 exclusion only concerns packings with EXACTLY three unsigned tilts in
(1/64, pi/4].  This script counts, exactly, the squares of E1 with tilt > 1/64:
  * E1 at U: archive/legacy_workspace/candidate_data.json (60-digit decimals read as
    exact rationals; these are approximations of the algebraic packing, the margins
    below are many orders larger than the 1e-59 rounding);
  * Team B's exact rational admissible packing at L = V:
    git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json
Test without pi: for a square with direction (c, s), the unsigned tilt t in [0, pi/4]
satisfies tan t = r := min(|c|,|s|)/max(|c|,|s|).  With x = 1/64:
  tan x >= x                       (0 <= x < pi/2), and
  tan x <= x / (1 - x^2/2)         (sin x <= x, cos x >= 1 - x^2/2 > 0).
So r > x/(1-x^2/2) implies t > 1/64, and r <= x implies t <= 1/64; otherwise undecided.
Prints E1 CONTROL PASS when both packings are decided and neither has exactly 3 tilts > 1/64.
Usage (repository root or anywhere): /opt/homebrew/bin/python3 <this file>
"""
import json
import os
import subprocess
from fractions import Fraction as Q

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
X = Q(1, 64)
HI = X / (1 - X * X / 2)


def count(squares):
    big = small = und = 0
    rmax_small = Q(0)
    rmin_big = None
    for sq in squares:
        c, s = abs(Q(sq["cos"])), abs(Q(sq["sin"]))
        r = min(c, s) / max(c, s)
        if r > HI:
            big += 1
            rmin_big = r if rmin_big is None else min(rmin_big, r)
        elif r <= X:
            small += 1
            rmax_small = max(rmax_small, r)
        else:
            und += 1
    return big, small, und, rmax_small, rmin_big


def main():
    ok = True
    e1u = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    e1v = json.loads(subprocess.run([GIT, "-C", ROOT, "show",
                                     "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                                    capture_output=True, text=True, check=True).stdout)
    for name, d in (("E1 at U (candidate_data.json)", e1u), ("E1 at V (Team B 49d4f23)", e1v)):
        sq = d["squares"]
        big, small, und, rs, rb = count(sq)
        print(f"{name}: {len(sq)} squares, tilt > 1/64: {big}, tilt <= 1/64: {small}, undecided: {und}; "
              f"max near-axis tan {float(rs):.3g}, min tilted tan {float(rb):.4f}")
        if len(sq) != 17 or und or big == 3:
            ok = False
    print("E1 CONTROL PASS (outside C14: not exactly three tilts > 1/64)" if ok else "E1 CONTROL FAIL")


if __name__ == "__main__":
    main()
