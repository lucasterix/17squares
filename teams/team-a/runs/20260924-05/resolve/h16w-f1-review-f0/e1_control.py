#!/usr/bin/env python3
"""Negative control: E1 (L = U < V) is compatible with every repaired wording.
Reads archive/legacy_workspace/candidate_data.json (60-digit decimals read as exact
rationals).  The listed cos/sin are 60-digit roundings of the exact algebraic values;
we allow an error of 1e-55 per entry, far below the margins found.
Counts squares with width |cos|+|sin| > 21/20 (equivalently unsigned tilt > t(21/20)).
Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/resolve/h16w-f1-review-f0/e1_control.py
Expected last line: E1 CONTROL PASS
"""
from fractions import Fraction as F
import json, os

root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
d = json.load(open(os.path.join(root, "archive/legacy_workspace/candidate_data.json")))
L = F(d["L"])
V = F(11689, 2500)
assert L < V
eps = F(1, 10 ** 55)
W = F(21, 20)
margins = []
for s in d["squares"]:
    c, si = F(s["cos"]), F(s["sin"])
    assert abs(c * c + si * si - 1) < F(1, 10 ** 50)
    w = abs(c) + abs(si)
    margins.append(w - W)
big = sorted([m for m in margins if m > 2 * eps], reverse=True)
print("E1: L < V; squares with width > 21/20:", len(big),
      "; smallest such margin > %s" % format(float(big[-1]), '.4f') if big else "")
assert len(big) >= 3, "E1 would contradict M3"
print("E1 CONTROL PASS")
