"""Single-square pruning for the B&B (exact kills on inner squares).  Discovery of the surviving set; the kill of a box
is exact, survivors are only 'not killed at this resolution'.
Usage: python3 bb_single.py R MSTOP [--noA]"""
import sys, time, json
from fractions import Fraction as Fr
from bb_core import *

def kill_single(box, r, useA=True):
    t0, t1, x0, x1, y0, y1 = box
    fmin, fmax = f_range(t0, t1)
    if fmin >= DBIG - F_LOWER:
        return "SC"
    K, m = box_inner(box)
    if K is None:
        return None
    if not contained(K):
        return "C0"
    for l in range(4):
        if l == r:
            continue
        for i in range(4):
            if meets_rect(K, B[i], C[l]):
                return "C4"
    if useA and r in (1, 2):
        # Corollary A1 test on the whole box (after y-reflection for r = 2)
        ya, yb = (y0, y1) if r == 1 else (V - y1, V - y0)
        rho = max(abs(x0 - V / 2), abs(x1 - V / 2), abs(ya - V / 2), abs(yb - V / 2))
        if rho < (1 - DD) / 2:
            cg = [abs(frame(t)[0] - frame(t)[1]) for t in (t0, t1)]
            if max(cg) <= DD - 2 * rho:
                return "A"
    if capacity(phi_set(K, r)) < 3:
        return "CAP"
    return None

def split(box):
    t0, t1, x0, x1, y0, y1 = box
    wt, wx, wy = 2 * (t1 - t0), x1 - x0, y1 - y0
    if wt >= wx and wt >= wy:
        tm = (t0 + t1) / 2
        return [(t0, tm, x0, x1, y0, y1), (tm, t1, x0, x1, y0, y1)]
    if wx >= wy:
        xm = (x0 + x1) / 2
        return [(t0, t1, x0, xm, y0, y1), (t0, t1, xm, x1, y0, y1)]
    ym = (y0 + y1) / 2
    return [(t0, t1, x0, x1, y0, ym), (t0, t1, x0, x1, ym, y1)]

def run(r, mstop, useA=True):
    root = (Fr(0), Fr(1), Fr(1, 2), V - Fr(1, 2), Fr(1, 2), V - Fr(1, 2))
    stack = [root]
    surv = []
    stats = {}
    while stack:
        bx = stack.pop()
        why = kill_single(bx, r, useA)
        if why:
            stats[why] = stats.get(why, 0) + 1
            continue
        K, m = box_inner(bx)
        if K is not None and m < mstop:
            surv.append(bx)
            continue
        stack.extend(split(bx))
    return surv, stats

if __name__ == "__main__":
    r = int(sys.argv[1]); mstop = Fr(sys.argv[2])
    t = time.time()
    surv, stats = run(r, mstop, "--noA" not in sys.argv)
    vol = sum((b[1]-b[0])*(b[3]-b[2])*(b[5]-b[4]) for b in surv)
    print("r=%d mstop=%s survivors=%d vol=%.4g kills=%s t=%.1fs" % (r, mstop, len(surv), float(vol), stats, time.time()-t))
