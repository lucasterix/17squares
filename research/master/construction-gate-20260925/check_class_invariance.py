#!/usr/bin/env python3
"""Exact kinematic countercheck of SN-REDOCK's claimed k=7 invariance.

This produces a contained search state, NOT an actual packing or bound.
Internal geometry is preserved by one common rational rotation of a group.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
raw = (HERE/'inputs/WITNESS.json').read_bytes()
pins = json.loads((HERE/'INPUTS.json').read_text())
expected = next(p['sha256'] for p in pins if p['copy'].endswith('/inputs/WITNESS.json'))
if hashlib.sha256(raw).hexdigest() != expected:
    raise ValueError('Changed input')
data = json.loads(raw)
rows = [{k: F(v) for k, v in r.items()} for r in data['squares']]
side = F(data['L'])
group = [2, 6, 9, 15]
c, z = F(3, 5), F(4, 5)
if c*c+z*z != 1:
    raise ValueError('Non-unit rotation')


def exceptional_count(squares):
    answer = 0
    for r in squares:
        m = min(abs(r['cos']), abs(r['sin']))
        if m == 0:
            continue
        # sin(t) = m for unsigned tilt t. sin(1/64) <= 1/64.
        if not m > F(1, 64):
            raise ValueError('This simple exact classifier is inconclusive')
        answer += 1
    return answer


def vertices(r):
    return [(r['x']+(a*r['cos']-b*r['sin'])/2,
             r['y']+(a*r['sin']+b*r['cos'])/2)
            for a in (-1, 1) for b in (-1, 1)]


before = exceptional_count(rows)
origin = [sum(rows[i][axis] for i in group)/len(group) for axis in ('x', 'y')]
out = [r.copy() for r in rows]
for i in group:
    r = rows[i]
    dx, dy = r['x']-origin[0], r['y']-origin[1]
    out[i].update(x=c*dx-z*dy, y=z*dx+c*dy,
                  cos=c*r['cos']-z*r['sin'], sin=z*r['cos']+c*r['sin'])
verts = [v for i in group for v in vertices(out[i])]
shift = [(side-min(v[a] for v in verts)-max(v[a] for v in verts))/2 for a in (0, 1)]
for i in group:
    out[i]['x'] += shift[0]
    out[i]['y'] += shift[1]
if not all(0 <= x <= side and 0 <= y <= side for r in out for x, y in vertices(r)):
    raise ValueError('Transformed state not contained')
after = exceptional_count(out)
if (before, after) != (7, 11):
    raise ValueError('Claimed class change not verified')
for i in group:
    for j in group:
        old = (rows[i]['x']-rows[j]['x'])**2+(rows[i]['y']-rows[j]['y'])**2
        new = (out[i]['x']-out[j]['x'])**2+(out[i]['y']-out[j]['y'])**2
        if old != new:
            raise ValueError('Not a rigid group motion')
result = {'input_sha256': expected, 'group': group,
          'rotation': {'cos': str(c), 'sin': str(z)},
          'k_before': before, 'k_after': after, 'all_contained': True,
          'internal_distances_preserved': True,
          'scope': 'Counterexample to invariance of the search parametrization; NOT a packing.',
          'L': str(side), 'squares': [{k: str(v) for k, v in r.items()} for r in out]}
(HERE/'CLASS_INVARIANCE_CHECK.json').write_text(json.dumps(result, indent=2)+'\n')
print('PASS: allowed rigid group motion changes k from 7 to 11; all squares contained; no packing claim.')
