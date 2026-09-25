#!/usr/bin/env python3
"""Finite exact continuum envelope, not a packing search or a SAT replay.

Run from any directory; stdlib only. The inherited witness is NOT a packing.
The mathematical endpoint reduction is proved in CHORD_BUDGET_SCOPE.tex.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
raw = (HERE / 'inputs/COREBAR_WITNESS.json').read_bytes()
pins = json.loads((HERE / 'SCOPE_INPUTS.json').read_text())
pin = next(x for x in pins if x['copy'] == 'inputs/COREBAR_WITNESS.json')
if hashlib.sha256(raw).hexdigest() != pin['sha256']:
    raise ValueError('Changed witness')
data = json.loads(raw)
rows = [{k: F(v) for k, v in row.items()} for row in data['squares']]
near = set(data['near_indices'])
side, s = F(data['L']), F(data['sigma'])
q = F(707107, 500000)
if not (q > 0 and q*q > 2 and q-s < 1):
    raise ValueError('Envelope constants invalid')
if len(rows) != 17 or len(near) != 10:
    raise ValueError('Wrong class')
for i, row in enumerate(rows):
    if row['cos']**2 + row['sin']**2 != 1:
        raise ValueError('Non-unit frame')
    if i in near and (row['cos'], row['sin']) != (F(1), F(0)):
        raise ValueError('Inherited near frames changed')
    if i not in near and min(abs(row['cos']), abs(row['sin'])) == 0:
        raise ValueError('Exceptional frames require positive smaller coordinate for the endpoint proof')


def full_chord(row, axis, x):
    """Open-interior chord; tangent axis edges have length zero."""
    c = max(abs(row['cos']), abs(row['sin']))
    z = min(abs(row['cos']), abs(row['sin']))
    u = abs(x - row[axis])
    if not z:
        return F(int(u < F(1, 2)))
    return max(F(0), min(1/c, ((c+z)/2-u)/(c*z)))


def upper_near(row, axis, x):
    """Closed endpoint values dominate both one-sided limits."""
    u = abs(x-row[axis])
    if u <= s/2:
        return F(1)
    if u <= F(1, 2):
        return min(F(1), q-2*u)
    return F(0)


out = {'witness_sha256': pin['sha256'], 'q': str(q),
       'method': 'Piecewise affine on every open event interval; upper endpoint values dominate the two limits.',
       'axes': {}}
for axis in ('x', 'y'):
    pts = {F(0), side}
    for i, row in enumerate(rows):
        if i in near:
            radii = [F(1, 2), s/2, (q-1)/2]
        else:
            c = max(abs(row['cos']), abs(row['sin']))
            z = min(abs(row['cos']), abs(row['sin']))
            radii = [(c+z)/2, (c-z)/2]
        for radius in radii:
            for sign in (-1, 1):
                x = row[axis]+sign*radius
                if 0 <= x <= side:
                    pts.add(x)
    values = []
    for x in sorted(pts):
        value = sum(upper_near(row, axis, x) if i in near
                    else full_chord(row, axis, x)
                    for i, row in enumerate(rows))
        values.append((value, x))
    maximum, maximizer = max(values)
    margin = F(1, 50) if axis == 'x' else F(1, 100)
    if not maximum < side-margin:
        raise ValueError('Hybrid budget does not pass with promised margin')
    testline = F(1) if axis == 'x' else F(1837, 500)
    total = sum(full_chord(row, axis, testline) for row in rows)
    if not total > side+F(1, 125):
        raise ValueError('Full-chord escape control failed')
    out['axes'][axis] = {
        'event_count': len(pts), 'maximum': str(maximum),
        'maximizer': str(maximizer), 'slack': str(side-maximum),
        'proved_slack_greater_than': str(margin),
        'full_chord_line': str(testline), 'full_chord_sum': str(total),
        'full_chord_excess': str(total-side),
        'all_events': [{'x': str(x), 'upper': str(v)} for v, x in values]}
(HERE/'BUDGET_SCOPE_CHECKS.json').write_text(json.dumps(out, indent=2)+'\n')
print('PASS: all-line hybrid budgets on both axes; full-chord control rejects on both axes.')
