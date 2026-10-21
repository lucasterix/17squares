#!/opt/homebrew/bin/python3
"""DISCOVERY ONLY (labelled): exact slack m* on a coarse grid of Pythagorean orientation pairs, all 16 cells,
restricted to f1+f2 > D. Each grid value is exact, but the grid is a sample: its minimum is NOT a class infimum.
Used only to choose the exact configuration certified in certify_m1.py.
Replay: /opt/homebrew/bin/python3 scan_discovery.py > scan_discovery.out"""
import math
from multiprocessing import Pool
from sat_slack import F, frame, Region, slack, D

T1 = [F(j, 100) for j in range(-4, 5)]
T2 = [F(j, 1000) for j in list(range(-414, -359, 6)) + list(range(360, 415, 6))]

def job(cell):
    k, r = cell
    best = None
    for t1 in T1:
        for t2 in T2:
            fr1, fr2 = frame(t1), frame(t2)
            if Region(k, r, fr1).f + Region(k, r, fr2).f <= D:
                continue
            res = slack(k, r, fr1, fr2)
            if res is None:
                continue
            m = res[0][0]
            if best is None or m < best[0]:
                best = (m, t1, t2)
    return cell, best

if __name__ == "__main__":
    cells = [(k, r) for k in range(4) for r in range(4)]
    with Pool(8) as p:
        out = p.map(job, cells)
    for cell, best in out:
        if best is None:
            print(cell, "no admissible pair on grid")
        else:
            m, t1, t2 = best
            print(cell, "min m* on grid = %.6f at t1=%s (%.3f deg), t2=%s (%.3f deg)" % (
                float(m), t1, math.degrees(2*math.atan(float(t1))), t2, math.degrees(2*math.atan(float(t2)))))
