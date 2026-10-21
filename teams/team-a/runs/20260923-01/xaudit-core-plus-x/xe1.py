"""E1 negative control (own code).  Two actual packings are checked against the audited exclusions:
  (a) archive/legacy_workspace/candidate_data.json (E1 at U < V, 60-digit decimals read as exact rationals);
  (b) Team B's exact rational admissible packing at L = V (git show 49d4f23:.../lp-branch/e1_rational_at_V.json,
      read-only git), re-verified here exactly: unit frames, containment in [0,V]^2, pairwise disjoint interiors.
For both: the number of squares with unsigned tilt <= 1/64 is over-counted by min(|c|,|s|)/max(|c|,|s|) <= 100/6399
(> tan(1/64)); it must be <= 10 < 15 (outside the fifteen-core class, so B0/B1/Theorem A cannot touch it) and the
number of tilts > 1/64 must be >= 3 (consistent with Corollary B).
Usage: /opt/homebrew/bin/python3 xe1.py   Expected last line: XE1 PASSED
"""
import json
import os
import subprocess
from decimal import Decimal
from fractions import Fraction as Fr

import xpoint as xp
from xk import V

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
THR = Fr(100, 6399)


def counts(sqs):
    small = 0
    for c, s in sqs:
        c, s = abs(c), abs(s)
        if min(c, s) / max(c, s) <= THR:
            small += 1
    return small, len(sqs) - small


def main():
    ok = True
    e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    a = [(Fr(Decimal(q["cos"])), Fr(Decimal(q["sin"]))) for q in e1["squares"]]
    sa, la = counts(a)
    print("E1 (archive, at U): squares %d, tilt<=1/64 (over-count) %d, tilt>1/64 %d" % (len(a), sa, la))
    ok &= len(a) == 17 and sa <= 10 and la >= 3
    raw = subprocess.run([GIT, "-C", ROOT, "show",
                          "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(raw)
    assert Fr(d["L"]) == V
    Ks = []
    for q in d["squares"]:
        c, s = Fr(q["cos"]), Fr(q["sin"])
        assert c * c + s * s == 1
        Ks.append(xp.sq((Fr(q["x"]), Fr(q["y"])), (c, s)))
    cont = all(xp.contain_excess(K) <= 0 for K in Ks)
    disj = all(xp.gap_sq(Ks[i], Ks[j]) >= 0 for i in range(len(Ks)) for j in range(i + 1, len(Ks)))
    sb, lb = counts([(Fr(q["cos"]), Fr(q["sin"])) for q in d["squares"]])
    print("E1 rational at V (Team B 49d4f23): squares %d, contained %s, interiors disjoint %s, "
          "tilt<=1/64 %d, tilt>1/64 %d" % (len(Ks), cont, disj, sb, lb))
    ok &= len(Ks) == 17 and cont and disj and sb <= 10 and lb >= 3
    print("XE1 PASSED" if ok else "XE1 FAILED")


if __name__ == "__main__":
    main()
