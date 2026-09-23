"""xv_cover.py -- auditor's own exact area of the union of certified tilt boxes (xv_verify.py tile
writes JOB.boxes.json with the boxes whose certificates it verified).  Sweep over x-slabs; in each
slab the union length of the covering y-intervals.  With --sym the swapped images (m1,m0) are added
(label swap of two T squares with the same cell and the same sign).
Usage: python3 xv_cover.py JOB.boxes.json [--sym]"""
import json
import sys
from fractions import Fraction as F

MMIN, MMAX = F(1, 128), F(41422, 100000)


def union_area(boxes):
    xs = sorted(set([b[0][0] for b in boxes] + [b[0][1] for b in boxes]))
    tot = F(0)
    for x0, x1 in zip(xs, xs[1:]):
        ys = sorted((b[1][0], b[1][1]) for b in boxes if b[0][0] <= x0 and x1 <= b[0][1])
        length, cur = F(0), None
        for a, b in ys:
            if cur is None or a > cur[1]:
                if cur is not None:
                    length += cur[1] - cur[0]
                cur = [a, b]
            else:
                cur[1] = max(cur[1], b)
        if cur is not None:
            length += cur[1] - cur[0]
        tot += (x1 - x0) * length
    return tot


def main(path, sym):
    B = [((F(a[0]), F(a[1])), (F(b[0]), F(b[1]))) for a, b in json.load(open(path))]
    for (x0, x1), (y0, y1) in B:
        assert MMIN <= x0 < x1 <= MMAX and MMIN <= y0 < y1 <= MMAX
    if sym:
        B = B + [(b[1], b[0]) for b in B]
    A = union_area(B)
    dom = (MMAX - MMIN) ** 2
    print("%s boxes %d%s: certified fraction of [1/128, 41422/100000]^2 = %.6f (exact %s)" % (
        path, len(B), " (with swaps)" if sym else "", float(A / dom), "complete" if A == dom else "incomplete"))


if __name__ == "__main__":
    main(sys.argv[1], "--sym" in sys.argv[2:])
