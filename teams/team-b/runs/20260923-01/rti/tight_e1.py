"""tight_e1.py -- exact TI capacities at E1 and its flexes, in K (worker rti; repair R3 of TI).

Replay (repository root; Python 3.12 stdlib; never -O):
    python teams/team-b/runs/20260923-01/rti/tight_e1.py
Last line: TIGHT E1: PASS

Checks (exact, K = Q[t]/(P_t), E1 rebuilt from the archived formulas):
  * E1, E1p (13 slid onto the corner (2,1) of square 9), E1pp (then 4 slid onto 13) are admissible
    packings of 17 unit squares in [0, U]^2 (all 136 pairs, containment);
  * with the ten axis squares as the family and the seven tilted squares as obstacles, at L = U:
    band(1) = 4 and above(1) = 6 EXACTLY for all three (fault line at the unshifted height h = 1);
    vertical = 10 EXACTLY for E1p and E1pp, > 10 for E1; horizontal > 10;
  * the one-sided h-derivatives at h = 1 (dual jets) of band and above: band'(1-) = 4 (so band(h) < 4
    for h slightly below 1) and above'(1+) < 0 (so above(h) < 6 for h slightly above 1): at E1 the
    integer fault-line inequality with the split 4 | 6 holds at h = 1 and fails at every other h
    near 1.
"""
import os
import sys
import time
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kfield  # noqa: E402
from e1_local import bases, suite, moved, REQ  # noqa: E402
from cap_kernel import admissible, sgn  # noqa: E402

FAIL = []


def ok(c, m):
    if not c:
        FAIL.append(m)
        print('  FAILED:', m)
    return c


def main():
    t0 = time.time()
    kfield.check_e1_exact()
    B = bases()
    print(f'flex amounts (exact in K): sigma(13) = {float(B["_sig"]):.13f}, gap(4) = {float(B["_gap4"]):.13f}')
    for nm in ('E1', 'E1p', 'E1pp'):
        L, sq = B[nm]
        ok(admissible(sq, L), f'{nm} admissible (exact)')
        r = suite(L, sq, Fr(1))
        line = []
        for w, x in r.items():
            z = sgn(x - REQ[w]) == 0
            line.append(f'{w} {float(x):.12f}{" (= " + str(REQ[w]) + " exactly)" if z else ""}')
            ok(sgn(x - REQ[w]) >= 0, f'{nm} {w} >= {REQ[w]}')
        ok(sgn(r['band'] - 4) == 0 and sgn(r['above'] - 6) == 0, f'{nm}: fault split tight')
        if nm != 'E1':
            ok(sgn(r['vert'] - 10) == 0, f'{nm}: vertical tight')
        print(f' {nm}: ' + '; '.join(line))
        for sgn_h in (1, -1):
            Ld, sqd, hd = moved(nm, {22: Fr(sgn_h)}, 'dual')
            rd = suite(Ld, sqd, hd, which=('band', 'above'))
            print(f'   h = 1 {"+" if sgn_h > 0 else "-"} tau:  d band/dtau = {float(rd["band"].q):+.10f}, '
                  f'd above/dtau = {float(rd["above"].q):+.10f}')
            if sgn_h < 0:
                ok(sgn(rd['band'].q) < 0, f'{nm}: band decreases below h = 1')
            else:
                ok(sgn(rd['above'].q) < 0, f'{nm}: above decreases above h = 1')
    print(f'time {time.time() - t0:.1f} s')
    if FAIL:
        print('TIGHT E1: FAIL', FAIL)
        sys.exit(1)
    print('TIGHT E1: PASS')


if __name__ == '__main__':
    main()
