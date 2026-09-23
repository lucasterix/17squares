"""kc_e1_control.py -- mandatory negative control (own code, exact).

E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals) and Team B's
exact rational packing at L = V (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json)
are actual admissible packings.  Every result verified here is about the class C14 (EXACTLY three unsigned
tilts > 1/64).  I count the tilts > 1/64 exactly: with the reduced unsigned tilt t, sin t = min(|sin|, |cos|);
t > 1/64 iff sin t > sin(1/64), and sin(1/64) lies in [x - x^3/6, x], x = 1/64.  If E1 has != 3 such tilts it
lies outside C14, so no C14 certificate (coupled or not) can contain it.  Prints KC_E1 PASS/FAIL.
Run from the repository root or from this directory.
"""
import json
import os
import subprocess
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
X = Fr(1, 64)
SLO, SHI = X - X ** 3 / 6, X


def count_big(pairs):
    big, small, und = 0, 0, 0
    for c, s in pairs:
        mn = min(abs(c), abs(s))
        if mn > SHI:
            big += 1
        elif mn < SLO:
            small += 1
        else:
            und += 1
    return big, small, und


def main():
    fails = []
    d = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    e1 = [(Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]]
    r1 = count_big(e1)
    print("E1 at U: squares", len(e1), "tilts > 1/64:", r1[0], "<= 1/64:", r1[1], "undecided:", r1[2])
    if len(e1) != 17 or r1[2] or r1[0] == 3:
        fails.append("E1 at U")
    try:
        raw = subprocess.run([GIT, "-C", ROOT, "show",
                              "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                             capture_output=True, check=True).stdout
        b = json.loads(raw)
        sq = b.get("squares") or b.get("packing") or []
        pairs = []
        for q in sq:
            if "cos" in q and "sin" in q:
                pairs.append((Fr(q["cos"]), Fr(q["sin"])))
            elif "c" in q and "s" in q:
                pairs.append((Fr(q["c"]), Fr(q["s"])))
        if pairs:
            r2 = count_big(pairs)
            print("E1 at V (Team B rational): squares", len(pairs), "tilts > 1/64:", r2[0], "undecided:", r2[2])
            if len(pairs) != 17 or r2[2] or r2[0] == 3:
                fails.append("E1 at V")
        else:
            print("E1 at V: format not recognised; keys", sorted(b.keys())[:8])
            fails.append("E1 at V format")
    except (subprocess.CalledProcessError, ValueError) as e:
        print("E1 at V: could not read", e)
        fails.append("E1 at V read")
    print("KC_E1 PASS" if not fails else f"KC_E1 FAIL {fails}")


if __name__ == "__main__":
    main()
