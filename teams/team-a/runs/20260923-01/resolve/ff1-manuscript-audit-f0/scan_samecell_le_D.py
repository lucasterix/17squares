#!/opt/homebrew/bin/python3
"""DISCOVERY ONLY (labelled HEURISTIC): exact m* on a coarse grid of Pythagorean orientation pairs with f1+f2 <= D,
in the same-cell model (both centres in the SAME cell's region R_j). m* > 0 at a grid point means no admissible
disjoint pair at those two orientations; the grid is a sample and proves nothing about the continuum.
Replay: /opt/homebrew/bin/python3 scan_samecell_le_D.py > scan_samecell_le_D.out"""
import math
from sat_slack import F, frame, Region, slack, D
TS = [F(j, 100) for j in (-41, -38, -30, -20, -10, -5, 5, 10, 20, 30, 38, 41)] + [F(4142, 10000), F(-4142, 10000)]
for cell in [(0, 0), (0, 1), (1, 1)]:
    k, r = cell
    best, cnt, nonempty = None, 0, 0
    for i, t1 in enumerate(TS):
        for t2 in TS[i:]:
            fr1, fr2 = frame(t1), frame(t2)
            if Region(k, r, fr1).f + Region(k, r, fr2).f > D:
                continue
            cnt += 1
            res = slack(k, r, fr1, fr2)
            if res is None:
                continue
            nonempty += 1
            m = res[0][0]
            if best is None or m < best[0]:
                best = (m, t1, t2)
    if best is None:
        print(cell, "pairs", cnt, "all with an empty region")
    else:
        m, t1, t2 = best
        print(cell, "pairs with f1+f2<=D:", cnt, "both regions nonempty:", nonempty, "min m* = %.6f at %.2f, %.2f deg" % (
            float(m), math.degrees(2 * math.atan(float(t1))), math.degrees(2 * math.atan(float(t2)))), flush=True)
