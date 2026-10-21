"""xa_disc78.py -- DISCOVERY ONLY (not evidence, no certificate): how far is the failed pilot box I_7 x I_8 from an
actual T-only-ATC-feasible pair?  (xaudit-atc-pilot)

For tilts m0 in {lo, mid, hi} of I_7 and m1 in {lo, mid, hi} of I_8 (sign -1, si12 cell 0102), the single-square
feasible set (actual typing box, ATC(a) with the actual chord on the 328 lines) is sampled on a GRID x GRID grid of
the actual typing box (float prefilter, every retained point re-decided EXACTLY).  For every tilt pair, the
extreme feasible points along each of the 8 edge normals are paired and tested with exact SAT; any disjoint pair
would be an exact T-only-ATC-feasible point of the box (an obstruction to the model).  The largest separation
margin found is reported (negative = the sampled pairs overlap).  Sampling proves nothing about emptiness.
Usage: /opt/homebrew/bin/python3 xa_disc78.py [GRID]      (default 120)
"""
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402
import xa_counter as XC  # noqa: E402

I7 = (Fr(492689, 1280000), Fr(497689, 1280000))
I8 = (Fr(497689, 1280000), Fr(502689, 1280000))


def feas_set(m, grid, Lf):
    sq = G.actual_square(m, -1)
    f = G.f_of_w(sq['w'])
    X0, X1 = G.s + f / 2, XC.EX - f / 2
    Y0, Y1 = 2 * G.s + f / 2, XC.EY - f / 2
    c, a, ff = float(sq['c']), float(sq['a']), float(f)
    pts = []
    for ix in range(grid + 1):
        x = X0 + (X1 - X0) * Fr(ix, grid)
        for iy in range(grid + 1):
            y = Y0 + (Y1 - Y0) * Fr(iy, grid)
            if XC.float_feasible(Lf, c, a, ff, float(x), float(y)) and XC.exact_feasible(sq, (x, y)):
                pts.append((x, y))
    return sq, pts


def main():
    grid = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    t0 = time.process_time()
    Lf = XC.float_setup()
    tl = lambda I: [I[0], (I[0] + I[1]) / 2, I[1]]
    S7 = {m: feas_set(m, grid, Lf) for m in tl(I7)}
    S8 = {m: feas_set(m, grid, Lf) for m in tl(I8)}
    for m, (_, p) in list(S7.items()) + list(S8.items()):
        print("m = %s: %d exactly feasible grid points" % (m, len(p)))
    best = None
    npair = 0
    for m0, (sq0, P0) in S7.items():
        for m1, (sq1, P1) in S8.items():
            norms = sq0['N'] + sq1['N']
            for n in norms:
                for (A, B, sA, sB) in ((P0, P1, sq0, sq1), (P1, P0, sq1, sq0)):
                    if not A or not B:
                        continue
                    z0 = min(A, key=lambda z: n[0] * z[0] + n[1] * z[1])
                    z1 = max(B, key=lambda z: n[0] * z[0] + n[1] * z[1])
                    npair += 1
                    if G.sat_disjoint(z0, sA, z1, sB):
                        print("EXACT T-only-ATC-feasible pair (obstruction):", m0, m1, z0, z1)
                        return
                    D = (z1[0] - z0[0], z1[1] - z0[1])
                    mg = max(float(abs(q[0] * D[0] + q[1] * D[1]) - G.sq_halfwidth(sA, q) - G.sq_halfwidth(sB, q))
                             for so in (sA, sB) for q in so['N'][:2])
                    best = mg if best is None or mg > best else best
    print("DISCOVERY: %d extreme pairs over 9 tilt pairs of I_7 x I_8, all overlap (exact SAT); largest separation "
          "margin found %.6f" % (npair, best))
    print("cpu %.1f s" % (time.process_time() - t0))


if __name__ == '__main__':
    main()
