"""Exact check of the classical 'central cross' packing with exactly ONE wide square
(sharpness example for Lemma AX and the conjecture H16 of CM9X_EVADE.tex).

Sixteen axis-parallel unit squares in four 2x2 blocks pushed into the corners of
[0,L]^2, L = 4 + g with g = 985/1393 (> 1/sqrt2), and one square with half-angle
tangent 12/29 (rotation just below 45 degrees, width 1393/985) at the centre.

usage (repository root):
  python teams/team-b/runs/20260923-01/cm9-evade/cross_packing.py
Expected last line: CROSS PACKING PASS
"""
import itertools
from fractions import Fraction as F
from cm9x_core import V, W, Sq, contained, interiors_overlap, SQ2_LO, SQ2_HI

g = F(985, 1393)
L = 4 + g
sqs = []
for bx in (0, 1):
    for by in (0, 1):
        ox = F(0) if bx == 0 else 2 + g
        oy = F(0) if by == 0 else 2 + g
        for i in (0, 1):
            for j in (0, 1):
                sqs.append(Sq(0, ox + i + F(1, 2), oy + j + F(1, 2)))
sqs.append(Sq(F(12, 29), L/2, L/2))
assert len(sqs) == 17
assert all(contained(s, L) for s in sqs)
assert not any(interiors_overlap(a, b) for a, b in itertools.combinations(sqs, 2))
m = sum(1 for s in sqs if s.w > W)
assert m == 1
# 4 + 1/sqrt2 < L and L - V is small
assert 4 + 1/SQ2_LO > 4 + 1/SQ2_HI and L > 4 + 1/SQ2_LO
print('L =', L, '~', float(L), '; L - V ~', float(L - V), '; wide squares:', m)
print('CROSS PACKING PASS')
