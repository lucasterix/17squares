#!/usr/bin/env python3
"""closure-v2 negative control (exact rationals): E1 lies outside the fifteen-core class.
Reads archive/legacy_workspace/candidate_data.json (60-digit decimals read as exact Fractions).
For each square, u = min(|cos|,|sin|) / sqrt(cos^2+sin^2) is sin(unsigned tilt). Near-axis
(tilt <= 1/64) is certified by u^2 <= (1/64 - (1/64)^3/6)^2 (a lower bound for sin^2(1/64));
tilt > 1/64 by u^2 > (1/64)^2 >= sin^2(1/64). No square may fall between the two tests.
Also checks L_E1 < V = 11689/2500. Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/closure-v2/e1_control.py
Expected last line: E1 CONTROL: near=10 far=7 unclear=0 L<V True -> outside the class
"""
import json
from fractions import Fraction as F
d = json.load(open('archive/legacy_workspace/candidate_data.json'))
V = F(11689, 2500)
dl = F(1, 64)
lo2 = (dl - dl ** 3 / 6) ** 2
hi2 = dl ** 2
near = far = unclear = 0
for q in d['squares']:
    c, s = abs(F(q['cos'])), abs(F(q['sin']))
    u2 = min(c, s) ** 2 / (c * c + s * s)
    if u2 <= lo2:
        near += 1
    elif u2 > hi2:
        far += 1
    else:
        unclear += 1
L = F(d['L'])
print(f'E1 CONTROL: near={near} far={far} unclear={unclear} L<V {L < V} -> '
      + ('outside the class' if near < 15 and unclear == 0 else 'CHECK'))
