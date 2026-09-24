#!/usr/bin/env python3
"""Exact controls for the master review; no numerical search or external inputs."""
from fractions import Fraction as F
from pathlib import Path
import json

assert __debug__

def dot(v, w):
    return sum(x*y for x, y in zip(v, w))

def segment(v, w):
    delta = tuple(x-y for x, y in zip(v, w))
    den = dot(delta, delta)
    t = F(0) if not den else min(F(1), max(F(0), -dot(w, delta)/den))
    z = tuple(y+t*x for x, y in zip(delta, w))
    return t, z, dot(z, z)

V, h = F(11689, 2500), F(4809, 5000)
G = V-4*h
assert G == F(2071, 2500) and (G+2)**2 == F(49999041, 6250000) < 8
assert (V-4*F(9617, 10000)+2)**2 > 8
assert F(45, 32)**2 < 2

# NX's general forward implication is valid. Its asserted converse fails
# when a notch rectangle is a proper subset of the listed obstacle.
a, b, d = F(7, 30), F(23, 80), F(9, 20)
u, ju = (F(3, 5), F(4, 5)), (-F(4, 5), F(3, 5))
_, z, m2 = segment((a, d), (d, b))
assert z == (F(3, 10), F(2, 5)) and m2 == F(1, 4)
assert a*u[0]+d*u[1] == d*u[0]+b*u[1] == F(1, 2)
# R+=[-99/100,0] x [a,a+1] is inside the unit obstacle
# O+=[-99/100,1/100] x [a,a+1]. R-=[-1,0] x [-b-1,-b].
q = (F(1, 200), a+F(1, 1000))
delta = (q[0]-d, q[1])
coords = (dot(delta, u), dot(delta, ju))
assert all(abs(x) < F(1, 2) for x in coords)
assert -F(99, 100) < q[0] < F(1, 100) and a < q[1] < a+1

# Two opposite notches: each permits a strictly feasible frame, but they
# cannot share one orientation. Their obstacles may all have side 1/100.
d2 = F(451, 1000)
notches = [((a, d2), (d2, b)), ((b, d2), (d2, a))]
frames = [u, (u[1], u[0])]
slacks = []
for vectors, frame in zip(notches, frames):
    assert dot(frame, frame) == 1
    margins = [dot(v, frame)-F(1, 2) for v in vectors]
    assert min(margins) > 0 and segment(*vectors)[2] > F(1, 4)
    slacks.append([str(x) for x in margins])
cross = tuple((x+y)/2 for x,y in zip(notches[0][0], notches[1][1]))
cross2 = dot(cross, cross)
assert cross2 < F(1, 4)

out = {
    'gap_budget': {'G': str(G), '(G+2)^2': str((G+2)**2)},
    'NX_converse_counterexample': {
        'point': [str(x) for x in q],
        'square_frame_coordinates': [str(x) for x in coords],
        'notch_M_squared': str(m2),
        'both_open_interiors_contain_point': True,
    },
    'multi_notch_control': {
        'a': str(a), 'b': str(b), 'd': str(d2),
        'separate_frame_slacks': slacks,
        'cross_vector_midpoint': [str(x) for x in cross],
        'cross_midpoint_squared_norm': str(cross2),
        'strict_margin': str(F(1, 4)-cross2),
        'scope': 'Four positive-size rectangular obstacles, not four unit-square owners or a packing.',
    },
}
Path(__file__).with_name('CHECKS.json').write_text(json.dumps(out, indent=2)+'\n')
print('PASS exact S2, NX converse counterexample, and multi-notch controls')
