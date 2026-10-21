"""xa_extreme.py -- targeted counterexample search at the extremes of the kept cover (xaudit-atc-pilot).

Imports only xa_geom.py and xa_counter.py (both auditor's own).

Part C (exact).  For every refuted leaf: K random rational interior points x K random rational tilts of I_7:
  the ACTUAL square's chord on the named line exists and violates ATC(a) (the certificate claims this for EVERY
  point and tilt of the closed leaf).
Part D (exact decisions, pseudo-random sampling).  For each of the 8 facet normals n of K(I_7), take the kept
  leaves within DELTA of the extreme values max n.z and min n.z of the kept cover, sample P random rational
  points in each at tilts {m_lo, m_hi, random}, decide actual single-square T-only ATC feasibility exactly
  (typing with actual f, all 328 lines), and pair the extreme feasible points found for n with exact SAT.
  Reports the largest separation margin found (a disjoint pair would be an exact counterexample).
Usage: /opt/homebrew/bin/python3 xa_extreme.py [K] [P] [DELTA]      (defaults 2 6 1/50)
"""
import os
import random
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402
import xa_counter as XC  # noqa: E402


def rnd_in(rng, lo, hi, q=10 ** 6):
    return lo + (hi - lo) * Fr(rng.randrange(0, q + 1), q)


def main():
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    P = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    DELTA = Fr(sys.argv[3]) if len(sys.argv) > 3 else Fr(1, 50)
    t0 = time.process_time()
    rng = random.Random(924013)
    Z, leaves, box = XC.decode()
    # ---- Part C
    nC = 0
    for (dep, i, j, li) in leaves:
        if li < 0:
            continue
        ax, t, slots = XC.LINES[li]
        (x0, x1), (y0, y1) = box(dep, i, j)
        for _ in range(K):
            m = rnd_in(rng, XC.MLO, XC.MHI)
            sq = G.actual_square(m, -1)
            for _ in range(K):
                z = (rnd_in(rng, x0, x1), rnd_in(rng, y0, y1))
                ch = XC.actual_chord(sq, z, ax, t)
                if ch is None or G.atc_line_ok(slots, ch[0], ch[1]):
                    print("Part C FAIL at leaf", (dep, i, j), "m", m, "z", z)
                    print("XA EXTREME FAIL")
                    sys.exit(1)
                nC += 1
    print("Part C PASS: %d random (point, tilt) samples in refuted leaves violate ATC(a) on the named line" % nC)
    # ---- Part D
    O = G.octagon(XC.MLO, XC.MHI, -1)
    kept = [box(dep, i, j) for (dep, i, j, li) in leaves if li == -2]

    def lin(n, b, want_max):
        (x0, x1), (y0, y1) = b
        if want_max:
            return max(n[0] * x0, n[0] * x1) + max(n[1] * y0, n[1] * y1)
        return min(n[0] * x0, n[0] * x1) + min(n[1] * y0, n[1] * y1)
    best_overall = None
    nfeas_tot = 0
    npairs = 0
    for (n, hK) in O['edges']:
        nn = float(n[0] ** 2 + n[1] ** 2) ** 0.5
        mx = max(lin(n, b, True) for b in kept)
        mn = min(lin(n, b, False) for b in kept)
        dl = DELTA * Fr(int(nn * 10 ** 6), 10 ** 6)
        ext = {}
        used = {}
        for tag in ('hi', 'lo'):
            pts = []
            for mult in (1, 2, 5, 10, 20, 40):       # widen the band until feasible samples appear
                if tag == 'hi':
                    Ls = [b for b in kept if lin(n, b, True) >= mx - mult * dl]
                else:
                    Ls = [b for b in kept if lin(n, b, False) <= mn + mult * dl]
                for b in Ls:
                    (x0, x1), (y0, y1) = b
                    for _ in range(P):
                        m = rng.choice([XC.MLO, XC.MHI, rnd_in(rng, XC.MLO, XC.MHI)])
                        sq = G.actual_square(m, -1)
                        z = (rnd_in(rng, x0, x1), rnd_in(rng, y0, y1))
                        if XC.exact_feasible(sq, z):
                            pts.append((m, z))
                if pts:
                    used[tag] = (mult * DELTA, len(Ls))
                    break
            nfeas_tot += len(pts)
            ext[tag] = pts
        hi_leaves, lo_leaves = [used.get('hi', (0, 0))[1]], [used.get('lo', (0, 0))[1]]
        if not ext['hi'] or not ext['lo']:
            print("  normal (%+.4f,%+.4f): feasible samples hi %d lo %d (no pair within band 40*DELTA)" % (
                float(n[0]) / nn, float(n[1]) / nn, len(ext['hi']), len(ext['lo'])))
            continue
        (m1, z1) = max(ext['hi'], key=lambda p: n[0] * p[1][0] + n[1] * p[1][1])
        (m0, z0) = min(ext['lo'], key=lambda p: n[0] * p[1][0] + n[1] * p[1][1])
        sq0, sq1 = G.actual_square(m0, -1), G.actual_square(m1, -1)
        npairs += 1
        if G.sat_disjoint(z0, sq0, z1, sq1):
            print("COUNTEREXAMPLE pair:", m0, z0, m1, z1)
            print("XA EXTREME FAIL")
            sys.exit(1)
        D = (z1[0] - z0[0], z1[1] - z0[1])
        best = max(float(abs(q[0] * D[0] + q[1] * D[1]) - G.sq_halfwidth(sq0, q) - G.sq_halfwidth(sq1, q))
                   for sqo in (sq0, sq1) for q in sqo['N'][:2])
        width_feas = float(n[0] * (z1[0] - z0[0]) + n[1] * (z1[1] - z0[1])) / nn
        print("  normal (%+.4f,%+.4f): kept width %.6f; sampled feasible width >= %.6f (band hi %s [%d leaves], "
              "lo %s [%d leaves]); exact SAT overlap; margin %.6f" % (
                  float(n[0]) / nn, float(n[1]) / nn, float(mx - mn) / nn, width_feas, used['hi'][0],
                  used['hi'][1], used['lo'][0], used['lo'][1], best))
        best_overall = best if best_overall is None or best > best_overall else best_overall
    print("Part D PASS: %d exactly feasible samples near the kept extremes, %d extreme pairs overlap (exact SAT); "
          "largest separation margin found %.6f (DISCOVERY; negative = overlap)" % (nfeas_tot, npairs,
                                                                                    best_overall))
    print("cpu %.1f s" % (time.process_time() - t0))
    print("XA EXTREME PASS")


if __name__ == '__main__':
    main()
