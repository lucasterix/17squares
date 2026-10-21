"""feas_search.py -- bounded search for an exact T-only-ATC-feasible point inside a failing tilt box.

Point tilts (degenerate intervals, kappa = 1: the octagon is the square itself) on an n x n rational grid of the
box I_i x I_j; for each tilt pair the point model {typing box at that tilt, ATC(a) on the 328 lines, T-T}
is refined exactly (atcbox machinery) to centre depth 18.
 - EXCLUDED: an exact point exclusion (measure zero) -- NOT a box certificate, only search information.
 - NOT EXCLUDED: candidate centre pairs from the surviving boxes are tested exactly as an actual pair of
   squares: typing at the actual tilt, ATC(a) with the ACTUAL chord on every one of the 328 lines (greedy with
   the actual open chord as obstacle), and disjoint interiors (exact separating axis).  A pair passing all
   three is an exact T-only-ATC-feasible point of the finite-line model: an obstruction for this pilot.
Usage: /opt/homebrew/bin/python3 feas_search.py i j n [cpu_cap_seconds]
"""
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import atcbox as ab  # noqa: E402
import atcbox_pilot as pl  # noqa: E402


def actual_square(z, m, sign):
    c, a = ab.cs_of(m)
    sn = sign * a
    return (z, c, sn)


def chord_actual(sq, ax, t):
    (x, y), c, sn = sq
    # open chord of the square {|u| < 1/2, |v| < 1/2}, u = (p - z).(c, sn), v = (p - z).(-sn, c)
    if ax == 'v':
        dx = t - x          # p = (t, y + e): u = dx c + e sn, v = -dx sn + e c
        cons = [(sn, dx * c), (c, -dx * sn)]
        base = y
    else:
        dy = t - y          # p = (x + e, t): u = e c + dy sn, v = -e sn + dy c
        cons = [(c, dy * sn), (-sn, dy * c)]
        base = x
    lo, hi = None, None
    for (k, r) in cons:     # |k e + r| < 1/2
        if k == 0:
            if abs(r) >= ab.HALF:
                return None
            continue
        e1, e2 = (-ab.HALF - r) / k, (ab.HALF - r) / k
        if e1 > e2:
            e1, e2 = e2, e1
        lo = e1 if lo is None else max(lo, e1)
        hi = e2 if hi is None else min(hi, e2)
    if lo is None or lo >= hi:
        return None
    return (base + lo, base + hi)


def atc_ok(sq):
    for (ax, t, slots) in ab.LINES:
        ch = chord_actual(sq, ax, t)
        if ch is None:
            continue
        a, b = ch
        if not any(a >= E and b <= Sv for (E, Sv) in slots):
            return False
    return True


def typed(z, m):
    c, a = ab.cs_of(m)
    w = c + a
    f = w - ab.GAM * (w * w - 1)
    return (z[0] - f / 2 >= ab.S and z[0] + f / 2 <= ab.EX and z[1] - f / 2 >= 2 * ab.S and
            z[1] + f / 2 <= ab.EY)


def separated(s0, s1):
    (z0, c0, n0), (z1, c1, n1) = s0, s1
    D = (z1[0] - z0[0], z1[1] - z0[1])
    for (own, oth) in (((c0, n0), (c1, n1)), ((c1, n1), (c0, n0))):
        c, sn = own
        co, so = oth
        for n in ((c, sn), (-sn, c)):
            h = (abs(n[0] * co + n[1] * so) + abs(-n[0] * so + n[1] * co)) / 2
            if abs(n[0] * D[0] + n[1] * D[1]) >= ab.HALF + h:
                return True
    return False


def main():
    i, j, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    cap = float(sys.argv[4]) if len(sys.argv) > 4 else 600.0
    t0 = time.process_time()
    ivs = pl.intervals()
    (a0, a1), (b0, b1) = ivs[i], ivs[j]
    grid = lambda lo, hi: [lo + (hi - lo) * Fr(k, n - 1) for k in range(n)]
    found = None
    nex = nnot = 0
    for m0 in grid(a0, a1):
        for m1 in grid(b0, b1):
            if time.process_time() - t0 > cap:
                print("cpu cap reached")
                print("points: %d excluded, %d not excluded; feasible point: %s" % (nex, nnot, found))
                return
            TA = ab.Tree(ab.TI(m0, m0, -1), 5)
            TB = TA if m0 == m1 else ab.Tree(ab.TI(m1, m1, -1), 5)
            res = ab.refine_pair(TA, TB, 18)
            if res[0] == 'REFUTED':
                nex += 1
                print("point (%s, %s): EXCLUDED (rounds %d)" % (m0, m1, res[1]), flush=True)
                continue
            nnot += 1
            print("point (%s, %s): NOT EXCLUDED at depth 18 -> exact candidate test" % (m0, m1), flush=True)
            A = sorted(TA.kept, key=lambda nd: -nd[0])[:400]
            B = sorted(TB.kept, key=lambda nd: -nd[0])[:400]
            for na in A:
                ba = TA.box(na)
                za = ((ba[0][0] + ba[0][1]) / 2, (ba[1][0] + ba[1][1]) / 2)
                sa = actual_square(za, m0, -1)
                if not (typed(za, m0) and atc_ok(sa)):
                    continue
                for nb in B:
                    bb = TB.box(nb)
                    zb = ((bb[0][0] + bb[0][1]) / 2, (bb[1][0] + bb[1][1]) / 2)
                    sb = actual_square(zb, m1, -1)
                    if separated(sa, sb) and typed(zb, m1) and atc_ok(sb):
                        found = (str(m0), str(m1), [str(v) for v in za], [str(v) for v in zb])
                        print("EXACT T-ONLY-ATC-FEASIBLE POINT:", found)
                        print("points: %d excluded, %d not excluded" % (nex, nnot))
                        return
    print("points: %d excluded, %d not excluded; feasible point: %s; cpu %.1f" % (
        nex, nnot, found, time.process_time() - t0))


if __name__ == "__main__":
    main()
