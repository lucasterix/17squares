"""adv_octtest.py -- exact randomized test of the octagon formula (worker rti-flow-adv).

For random rational obstacles (side a, frame from a rational half-angle tangent, i.e. exact
c^2 + s^2 = 1) and random rational core sides b and centres p, compare
  (A) p in the OPEN octagon of adv_geo.Oct (half-widths (a w + b)/2 and (a + b w)/2), with
  (B) the interiors of the axis core p + [-b/2, b/2]^2 and of the obstacle intersect, decided by the
      separating-axis theorem directly on the vertices (interiors disjoint iff some edge normal of
      either polygon separates them weakly).
Also near-boundary points (p moved onto the octagon boundary and slightly inside/outside).
python adv_octtest.py -> OCTTEST: PASS
"""
from fractions import Fraction as Fr
import random

import adv_geo as G
from adv_geo import J, CTX
from adv_k import KE


def sat_disjoint(P, Q, normals):
    for n in normals:
        p = [v[0] * n[0] + v[1] * n[1] for v in P]
        q = [v[0] * n[0] + v[1] * n[1] for v in Q]
        if max(p) <= min(q) or max(q) <= min(p):
            return True
    return False


def main():
    rnd = random.Random(20260924)
    CTX.delta = None
    n_in = n_out = n_bd = 0
    for it in range(400):
        h = Fr(rnd.randint(-999, 999), 1000)
        c, s = (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)
        if c == 0 or s == 0:
            continue
        a = Fr(rnd.randint(500, 1000), 1000)
        b = Fr(rnd.randint(500, 1000), 1000)
        zx, zy = Fr(rnd.randint(0, 4000), 1000), Fr(rnd.randint(0, 4000), 1000)
        o = G.Oct(J(zx), J(zy), KE.of(c), KE.of(s), J(a), J(b))
        Q = [(zx + e1 * c * a / 2 - e2 * s * a / 2, zy + e1 * s * a / 2 + e2 * c * a / 2)
             for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        pts = [(zx + Fr(rnd.randint(-1500, 1500), 1000), zy + Fr(rnd.randint(-1500, 1500), 1000))
               for _ in range(20)]
        # boundary points: vertices of the octagon (exact) and points just inside/outside them
        for (vx, vy) in o.V:
            vx, vy = vx.p, vy.p
            fx = Fr(vx.n[0], vx.d)  # rational (the field element is rational here)
            fy = Fr(vy.n[0], vy.d)
            if any(vx.n[1:]) or any(vy.n[1:]):
                raise RuntimeError('non-rational vertex')
            for dx, dy in ((0, 0), (Fr(1, 10 ** 6), 0), (-Fr(1, 10 ** 6), 0), (0, Fr(1, 10 ** 6)),
                           (0, -Fr(1, 10 ** 6))):
                pts.append((fx + dx, fy + dy))
        for (px, py) in pts:
            A = all(G.lt(J(px) * n[0] + J(py) * n[1], d) for (n, d) in o.cons)
            P = [(px - b / 2, py - b / 2), (px + b / 2, py - b / 2), (px + b / 2, py + b / 2),
                 (px - b / 2, py + b / 2)]
            B = not sat_disjoint(P, Q, [(1, 0), (0, 1), (c, s), (-s, c)])
            if A != B:
                raise RuntimeError(f'mismatch at iteration {it}: {A} {B}')
            onb = any((J(px) * n[0] + J(py) * n[1] - d).sign() == 0 for (n, d) in o.cons)
            if onb:
                n_bd += 1
            elif A:
                n_in += 1
            else:
                n_out += 1
    print(f'points inside {n_in}, outside {n_out}, on the boundary {n_bd}: all agree with SAT')
    print('OCTTEST: PASS')


if __name__ == '__main__':
    main()
