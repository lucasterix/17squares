"""e1_s1_control.py -- negative control for Lemma S1 on E1 (resolver f0).
E1 = archive/legacy_workspace/candidate_data.json (60-digit decimals read as exact rationals;
these decimals approximate the exact algebraic packing at U < V).  Selects the squares with
min(|sin|,|cos|) <= 1/65 (so unsigned tilt <= arcsin(1/65) < 1/64) and checks the S1 inequality
max(|dx|+|dy|/64, |dy|+|dx|/64) >= 1 on every pair of them, exactly.  Expected: E1 S1 CONTROL PASS"""
import itertools
import json
import os
import sys
from fractions import Fraction as Q

root = sys.argv[1]
d = json.load(open(os.path.join(root, "archive/legacy_workspace/candidate_data.json")))
sq = [(Q(t["x"]), Q(t["y"]), Q(t["sin"]), Q(t["cos"])) for t in d["squares"]]
assert len(sq) == 17
A = [i for i, (x, y, sn, cs) in enumerate(sq) if min(abs(sn), abs(cs)) <= Q(1, 65)]
gs = []
for i, j in itertools.combinations(A, 2):
    dx, dy = abs(sq[i][0] - sq[j][0]), abs(sq[i][1] - sq[j][1])
    gs.append(max(dx + dy / 64, dy + dx / 64) - 1)
print("E1: near-axis squares", len(A), "pairs", len(gs), "min g =", float(min(gs)), "zero pairs:", sum(1 for v in gs if v == 0))
assert min(gs) >= 0
print("E1 S1 CONTROL PASS")
