"""adv_r123.py -- adversary exact check that the four dtl-offset witnesses satisfy (R1)-(R3) of WALL.tex
Definition 12 (the premise of Theorem 13(a)), with own code (dtl-wall-adv, round 20260922-01).

(R1) every square inside [0,L]^2 (all vertices, exact);
(R2) for each probe direction u in {x, y, sigma, delta}: f(t) = sum_i chi(Q_i, l_u(t)) - |l_u(t) cap int B| <= 0 for
     EVERY t.  Interior chords (0 on supporting lines, STATUS Correction 9).  f is affine on each open interval
     between consecutive breakpoints (projections of all vertices of all squares and of B); checked exactly at
     every breakpoint and at both one-sided limits (affine extrapolation from two interior points), which
     covers all t.  Chords are compared as extents of the same unnormalised parameter (common factor);
(R3) octagon cores O_i = Q_i cap (c_i + Q_{-theta_i}) have pairwise disjoint interiors (exact positive-area test).
Usage: python -B adv_r123.py
"""
import os
from fractions import Fraction as F
from adv_core import chord_ext, DIR, dot, area2
from adv_controls import load, sq_poly, octagon, inter, WITNESSES, RUN


def check(path):
    L, sq = load(path)
    polys = [sq_poly(q) for q in sq]
    r1 = all(0 <= v[0] <= L and 0 <= v[1] <= L for P in polys for v in P)
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    r2 = True
    worst = None
    for u in 'xysd':
        U = DIR[u]
        bps = sorted({dot(v, U) for P in polys + [B] for v in P})
        def f(t):
            return sum(chord_ext(P, U, t) for P in polys) - chord_ext(B, U, t)
        vals = [f(t) for t in bps]
        for k in range(len(bps) - 1):
            a, b = bps[k], bps[k + 1]
            t1, t2 = a + (b - a) / 3, a + 2 * (b - a) / 3
            f1, f2 = f(t1), f(t2)
            slope = (f2 - f1) / (t2 - t1)
            la = f1 + slope * (a - t1)
            lb = f1 + slope * (b - t1)
            # affinity sanity check at the midpoint
            assert f((a + b) / 2) == f1 + slope * ((a + b) / 2 - t1)
            vals += [la, lb]
        m = max(vals)
        worst = m if worst is None else max(worst, m)
        if m > 0:
            r2 = False
            print('   R2 violated in direction', u, float(m))
    oc = [octagon(q) for q in sq]
    r3 = all(not inter(oc[i], oc[j]) for i in range(len(sq)) for j in range(i + 1, len(sq)))
    return L, r1, r2, r3, worst


def main():
    allok = True
    for wf in WITNESSES:
        L, r1, r2, r3, worst = check(os.path.join(RUN, 'dtl-offset', wf))
        print('%s  L = %s: R1 %s  R2 %s (max slack defect %s)  R3 %s' % (wf, L, r1, r2, float(worst), r3))
        allok = allok and r1 and r2 and r3
    print('R123 VERDICT:', 'ALL FOUR WITNESSES SATISFY (R1)-(R3)' if allok else 'FAILURE')


if __name__ == '__main__':
    main()
