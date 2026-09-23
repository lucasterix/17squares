"""Exact minimum wall margin and minimum pair separation of the V-control (own geometry).

Usage: /opt/homebrew/bin/python3 control_margins.py
Shows that the only rotated configurations in the producer's test (the V-control and
its two images) contain no exact contact: min wall margin > 0 and every pair has a
strictly positive best gap. Floats are printed for display only; decisions are exact.
Exit 0 iff both minima are strictly positive.
"""
from fractions import Fraction as F
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rotated_contacts as rc  # noqa: E402

d = json.load(open(os.path.join(HERE, 'object_00050cf', 'control_packing_at_V.json')))
Lv = F(d['L'])
sq = [tuple(F(q[k]) for k in ('x', 'y', 'cos', 'sin')) for q in d['squares']]
r = rc.certify(sq, Lv)
best = None
for i in range(17):
    for j in range(i + 1, 17):
        gi, gj = rc.pair_gaps(sq[i], sq[j])
        g = max(gi + gj)
        if best is None or g < best[0]:
            best = (g, i, j)
rot = sum(1 for q in sq if q[2] * q[3] != 0)
print('V-control: L = %s, rotated squares %d, min wall margin %s (%.3e)'
      % (Lv, rot, r['min_wall_margin'], float(r['min_wall_margin'])))
print('smallest best pair gap %.6e at pair (%d,%d); exact value positive: %s'
      % (float(best[0]), best[1], best[2], best[0] > 0))
ok = r['min_wall_margin'] > 0 and best[0] > 0 and not r['sep_fail'] and not r['wall_bad']
print('NO EXACT CONTACT IN V-CONTROL' if ok else 'UNEXPECTED')
sys.exit(0 if ok else 1)
