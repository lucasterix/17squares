#!/usr/bin/env python3
"""Exact arithmetic controls and frozen-functional obstruction, not a full sweep.

The continuum proofs are in WALL_SHADOWS.tex. The chord controls are finite
implementation checks only. No producer or sweep code is imported.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json

assert __debug__, 'Do not run with python -O'
HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'global-geometry-20260925/candidate_462_base.json'
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == '056a8ba8b694484cee098f5b194aaa6bbb8099a4d30668d7da1c0bdb3a2abed8'
c = json.loads(raw)
A, L, D = F(c['A']), F(c['L']), c['coordinate_denominator']
N = L * D
assert N.denominator == 1
N = int(N)
sites, weights, triples = [], [], []
for x, y, w in c['point_orbits']:
    assert type(w) is int and w >= 0
    orbit = sorted({(u, v) for a, b in ((x, y), (y, x))
                    for u in (a, N-a) for v in (b, N-b)})
    sites.extend((F(u, D), F(v, D)) for u, v in orbit)
    weights.extend([w] * len(orbit))
assert len(sites) == len(set(sites)) == 8988
for orbit in c['threshold_orbits']:
    assert orbit['weight'] >= 0
    for t in orbit['triples']:
        assert len(t) == len(set(t)) == 3 and all(0 <= i < len(sites) for i in t)
        triples.append((t, orbit['weight']))
M = sum(weights) + sum(w for _, w in triples)
assert len(triples) == 2008 and M == c['budget_units'] == 16998427356

def charge(test):
    mask = [test(x, y) for x, y in sites]
    p = sum(w for v, w in zip(mask, weights) if v)
    t = sum(w for ids, w in triples if sum(mask[i] for i in ids) >= 2)
    return dict(point=p, triple=t, total=p+t, sites=sum(mask))

cx, cy = F(4113894, 10**6), F(499266, 10**6)
l, r, b, t = cx-A/2, cx+A/2, cy-A/2, cy+A/2
assert min(l, b, L-r, L-t) > 0
assert l > A/2 and L-t > A/2 and t > A/2 and L-A/2 > l
parent = charge(lambda x, y: l <= x <= r and b <= y <= t)
enlarged = charge(lambda x, y: l <= x <= L and 0 <= y <= t)
assert parent == enlarged
assert parent['total'] == 589901223 and M-17*parent['total'] == 6970106565

# Positive exact control for a site outside its parent but in its wall shadow.
h, eta, beta = F(1, 5), F(1, 100), F(1, 4)
px, py = F(3, 2), F(0)
e = beta * (h-py) + eta
test_points = [(px-e, h), (px+e, h)]
assert e == F(3, 50)
assert all(F(101, 100) <= x <= F(199, 100) and F(11, 100) <= y <= F(109, 100)
           for x, y in test_points)
assert py < F(1, 10) and min(px, 3-px, 3-py) > py

# Independently intersect polygon edges for selected low chords. These finite
# controls exercise the formula, including reflected frames and zero angle;
# they are NOT a replacement for the continuum proof in the manuscript.
def chord(vertices, height):
    xs = []
    for p, q in zip(vertices, vertices[1:]+vertices[:1]):
        if p[1] == q[1]:
            if p[1] == height:
                xs.extend((p[0], q[0]))
        elif min(p[1], q[1]) <= height <= max(p[1], q[1]):
            z = (height-p[1])/(q[1]-p[1])
            xs.append(p[0]+z*(q[0]-p[0]))
    assert xs
    return min(xs), max(xs)

nchecks = 0
for u in [F(0), F(1, 1000), F(1, 20), F(1, 5), F(2, 5)]:
    co, si = (1-u*u)/(1+u*u), 2*u/(1+u*u)
    assert 0 <= si <= co and co*co+si*si == 1
    for h in [F(1, 1000), F(1, 10), F(1, 2)]:
        beta = h/(1-h)
        for bottom in [F(0), h/3, h]:
            vertices = [(F(0), bottom), (co, bottom+si),
                        (co-si, bottom+co+si), (-si, bottom+co)]
            for reflected in [False, True]:
                v = [((-x if reflected else x), y) for x, y in vertices]
                lh, rh = chord(v, h)
                for y in sorted({bottom, (bottom+h)/2, h}):
                    ly, ry = chord(v, y)
                    assert lh <= ly+beta*(h-y)
                    assert rh >= ry-beta*(h-y)
                    for x in (ly, (ly+ry)/2, ry):
                        dist = max(lh-x, x-rh, F(0))
                        assert dist <= beta*(h-y)
                        nchecks += 1

out = dict(
    status='AUTHOR_EXACT_CHECKS_PASS_INDEPENDENT_AUDIT_PENDING',
    source_role='site-and-triple data only; 4.62 target remains uncertified',
    source_sha256=hashlib.sha256(raw).hexdigest(),
    parent=parent, wall_extended_rectangle=enlarged,
    mass=M, deficit=M-17*enlarged['total'],
    containment_guard=dict(left=str(l), top_gap=str(L-t), half_side=str(A/2)),
    positive_control=dict(site=[str(px), str(py)],
                          raised_points=[[str(x),str(y)] for x,y in test_points],
                          parent_charge=0, shadow_charge=1),
    chord_controls=nchecks,
    scope='Uniform all-h/core obstruction follows from analytic set inclusion; no full new weighted sweep.'
)
(HERE/'SHADOW_CHECKS.json').write_text(json.dumps(out, indent=2)+'\n')
print(json.dumps(out, indent=2))
