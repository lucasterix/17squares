#!/usr/bin/env python3
"""closure-v2-check negative control (exact, Fraction): E1 (legacy 60-digit decimals read as exact rationals)
has L < V and at least three squares with unsigned tilt > 1/64 rad, so it lies outside the fifteen-core class
and v2 (like v1) does not exclude it. Criterion: sin t = min(|s|,|c|)/sqrt(s^2+c^2); if min^2 > (s^2+c^2)/64^2
then sin t > 1/64 > sin(1/64), hence t > 1/64. Run from the worktree root."""
import json
from fractions import Fraction as F
d = json.load(open('archive/legacy_workspace/candidate_data.json'))
V = F(11689, 2500); L = F(d['L'])
big = 0
for q in d['squares']:
    s, c = F(q['sin']), F(q['cos'])
    if min(abs(s), abs(c)) ** 2 * 64 ** 2 > s * s + c * c:
        big += 1
print('L < V:', L < V, ' squares with tilt > 1/64 (certified):', big, 'of', len(d['squares']))
print('E1 OUTSIDE CLASS' if L < V and big >= 3 else 'E1 CONTROL FAIL')
