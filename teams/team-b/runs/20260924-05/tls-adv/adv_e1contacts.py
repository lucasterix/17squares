"""adv_e1contacts.py -- E1 in K: touching pairs by exact max edge-normal separation (= 0) versus
kfield.check_e1_exact's contact list (first separating normal with a vertex on the edge line)."""
import os, sys
from fractions import Fraction as Fr
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '20260923-01', 'rti')))
import adv_tls as T
import kfield as KF
E = KF.e1_exact(); L = E['L']
V = [T.square_verts(cx, cy, c, s) for (cx, cy, c, s) in E['sq']]
mine = []
for i in range(17):
    for j in range(i + 1, 17):
        best = None
        for R in (V[i], V[j]):
            for e in range(4):
                (x1, y1), (x2, y2) = R[e], R[(e + 1) % 4]
                nx, ny = y1 - y2, x2 - x1
                pp = [nx * x + ny * y for (x, y) in V[i]]; qq = [nx * x + ny * y for (x, y) in V[j]]
                g = max(min(qq) - max(pp), min(pp) - max(qq))
                best = g if best is None else max(best, g)
        if best.sign() < 0: raise AssertionError('overlap')
        if best.is_zero(): mine.append((i, j))
_, kc = KF.check_e1_exact(verbose=False)
print('touching pairs (max separation exactly 0): %d' % len(mine))
print('kfield contacts: %d' % len(kc))
print('in kfield list but positive separation:', [p for p in kc if p not in mine])
print('touching but not in kfield list:', [p for p in mine if p not in kc])
print('ADV E1CONTACTS DONE')
