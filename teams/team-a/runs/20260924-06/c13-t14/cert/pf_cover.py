"""pf_cover.py -- exact coverage check for the rank-labelled tilt region
      S(TMAX) = {(t1,t2,t3,t4) : TMAX >= t1 >= t2 >= t3 >= t4 >= 9/10}   (degrees)
by a finite list of boxes (products of closed rational degree intervals, rank-labelled).  A symmetric box
[a,b]^4 is certified for ALL orderings (labels exchangeable), so it covers every tuple in [a,b]^4.
Method: recursive bisection of cells; a cell is discarded when it misses S (the rank order is impossible:
max of t_i interval < min of t_{i+1} interval), accepted when it lies in a box, else split along its
widest side.  Cells are split at box endpoints lying inside them (else bisected); a depth limit stops the search and
reports failure (never silently accepted).
usage: from pf_cover import covers; covers(boxes, TMAX) -> (ok, n_cells)"""
from fractions import Fraction as Fr

def _inside(cell, box):
    return all(b[0] <= c[0] and c[1] <= b[1] for c, b in zip(cell, box))

def _misses(cell, lo, hi):
    for i in range(3):
        if cell[i][1] < cell[i + 1][0]:
            return True
    return any(c[1] < lo or c[0] > hi for c in cell)

def _tighten(cell):
    """smallest product of intervals containing cell cap {t1 >= t2 >= t3 >= t4} (order propagation)."""
    lo = [c[0] for c in cell]; hi = [c[1] for c in cell]
    for _ in range(4):
        for i in range(3):
            hi[i + 1] = min(hi[i + 1], hi[i]); lo[i] = max(lo[i], lo[i + 1])
    return tuple(zip(lo, hi))

def covers(boxes, tmax, lo=Fr(9, 10), maxdepth=60):
    root = tuple((Fr(lo), Fr(tmax)) for _ in range(4))
    stack = [(root, 0)]; n = 0
    while stack:
        cell, dep = stack.pop(); n += 1
        if _misses(cell, lo, tmax):
            continue
        if any(_inside(_tighten(cell), b) for b in boxes):
            continue
        if dep >= maxdepth:
            return False, n, cell
        # split at a box endpoint strictly inside a side if there is one, else bisect the widest side
        cut = None
        for k in range(4):
            a, b = cell[k]
            for bx in boxes:
                for e in bx[k]:
                    if a < e < b:
                        cut = (k, e); break
                if cut: break
            if cut: break
        if cut is None:
            k = max(range(4), key=lambda q: cell[q][1] - cell[q][0])
            cut = (k, (cell[k][0] + cell[k][1]) / 2)
        i, m = cut; a, b = cell[i]
        for half in ((a, m), (m, b)):
            c2 = list(cell); c2[i] = half
            stack.append((tuple(c2), dep + 1))
    return True, n, None

def parse_box(spec):
    return tuple(tuple(Fr(x) for x in p.split(':')) for p in spec.split(','))

if __name__ == '__main__':
    import sys
    boxes = [parse_box(b) for b in sys.argv[2:]]
    print(covers(boxes, Fr(sys.argv[1]))[:2])
