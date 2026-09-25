#!/usr/bin/env python3
"""Direct exact check of B's returned thirteen-square configuration.

No solver call, no claim about all-angle completeness or extraction optimality.
Standard-library rational arithmetic; no producer code imported.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import itertools
import json

assert __debug__
HERE = Path(__file__).resolve().parent
BASE = HERE / 'inputs/b/q4repair'
raw = (BASE/'q4_input.json').read_bytes()
data = json.loads(raw)
L = F(data['L'])
assert L == F(11689, 2500) and F(data['moving_side']) == 1
result = json.loads((BASE/'solver_output.json').read_text())
assert result['status'] == 'feasible'
witness = result['witness']
assert all(F(witness[k]) == v for k, v in
           [('x', F(1, 2)), ('y', L-F(1, 2)), ('cos', F(1)), ('sin', F(0))])
poses = data['obstacles'] + [{**witness, 'side': '1'}]
assert len(poses) == 13
parsed = [{k: F(v[k]) for k in ['x', 'y', 'cos', 'sin', 'side']} for v in poses]

def axes(p):
    return [(p['cos'], p['sin']), (-p['sin'], p['cos'])]

def support(p, n):
    return p['side']/2 * sum(abs(u[0]*n[0]+u[1]*n[1]) for u in axes(p))

walls = []
for p in parsed:
    assert p['side'] == 1 and p['cos']**2+p['sin']**2 == 1
    hw = (abs(p['cos'])+abs(p['sin']))/2
    margin = min(p['x']-hw, L-p['x']-hw, p['y']-hw, L-p['y']-hw)
    assert margin >= 0
    walls.append(margin)

gaps = []
for i, j in itertools.combinations(range(len(parsed)), 2):
    p, q = parsed[i], parsed[j]
    dx, dy = q['x']-p['x'], q['y']-p['y']
    gap = max(abs(dx*n[0]+dy*n[1])-support(p,n)-support(q,n)
              for n in axes(p)+axes(q))
    assert gap >= 0, (i,j,gap)
    gaps.append((i,j,gap))
out = dict(status='EXACT_13_SQUARE_POSE_PASS_NO_17_SQUARE_GAIN',
           input_sha256=hashlib.sha256(raw).hexdigest(), squares=13,
           pairs_checked=len(gaps), container=str(L),
           minimum_wall_margin=str(min(walls)),
           minimum_pair_gap=str(min(g for _,_,g in gaps)),
           added_square_minimum_gap=str(min(g for _,j,g in gaps if j==12)),
           added_square={'x':'1/2','y':str(L-F(1,2)),'cos':'1','sin':'0'},
           solver_calls=0,
           not_checked=['extraction maximum independent set','float rationalization accuracy',
                        'solver execution completeness','resource accounting'])
assert out['pairs_checked'] == 78
assert out['added_square_minimum_gap'] == '51702008868850192729597245391871/407374086344623610000000000000000'
(HERE/'RETURNED_POSE_CHECK.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
