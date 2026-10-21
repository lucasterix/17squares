"""Integer-indexed parameter boxes shared by the float search (bb_search.py) and the exact verifier (bb_verify.py).

A box is (root, kt, it, kx, ix, ky, iy): root in {1, 2} selects the root domain, and on each axis the box is the
i-th of the 2^k equal closed subintervals of the root interval.  Exact endpoints are Fractions; the split rule
depends only on these integers, so the search and the verifier build the same tree.
Roots (all squares inside [0,V]^2 have centres in [1/2, V-1/2]^2; t in [0,1] covers every orientation mod 90 deg):
  root 1: t in [0,1], x in [1/2, V/2], y in [1/2, V-1/2]   (Q1; WLOG x <= V/2 by the mirror x -> V - x)
  root 2: t in [0,1], x in [1/2, V-1/2], y in [1/2, V-1/2]  (Q2)
"""
from fractions import Fraction as Fr

from cpx_exact import V

ROOTS = {1: ((Fr(0), Fr(1)), (Fr(1, 2), V / 2), (Fr(1, 2), V - Fr(1, 2))),
         2: ((Fr(0), Fr(1)), (Fr(1, 2), V - Fr(1, 2)), (Fr(1, 2), V - Fr(1, 2)))}
# weights for the split rule: the angle a = 2 atan t moves at most 2|dt|, so t-widths count double
WEIGHT = (2, 1, 1)


def set_domain(dom):
    """dom = {"t1": [lo, hi], "t2": [lo, hi]} (strings of rationals); replaces the t-ranges of the two roots.
    Stored in the certificate directory as domain.json and re-read by the verifier."""
    global ROOTS
    for rid, key in ((1, "t1"), (2, "t2")):
        if key in dom:
            lo, hi = Fr(dom[key][0]), Fr(dom[key][1])
            assert 0 <= lo < hi <= 1
            ROOTS[rid] = ((lo, hi),) + ROOTS[rid][1:]
    _W.clear()


def exact(box):
    root, kt, it, kx, ix, ky, iy = box
    out = []
    for (lo, hi), k, i in zip(ROOTS[root], (kt, kx, ky), (it, ix, iy)):
        w = (hi - lo) / (2 ** k)
        out += [lo + i * w, lo + (i + 1) * w]
    return tuple(out)


def fl(box):
    return tuple(float(v) for v in exact(box))


_W = {}


def width(box, axis):
    key = (box[0], axis, box[1 + 2 * axis])
    w = _W.get(key)
    if w is None:
        lo, hi = ROOTS[box[0]][axis]
        w = WEIGHT[axis] * (hi - lo) / (2 ** key[2])
        _W[key] = w
    return w


def size(box):
    return max(width(box, a) for a in range(3))


def split(box):
    """children of the box (two), splitting the axis of largest weighted width (ties: t, then x, then y)."""
    ws = [width(box, a) for a in range(3)]
    a = max(range(3), key=lambda j: (ws[j], -j))
    root = box[0]
    b = list(box)
    k, i = b[1 + 2 * a], b[2 + 2 * a]
    c1 = list(b)
    c2 = list(b)
    c1[1 + 2 * a], c1[2 + 2 * a] = k + 1, 2 * i
    c2[1 + 2 * a], c2[2 + 2 * a] = k + 1, 2 * i + 1
    return [tuple(c1), tuple(c2)]


def vol(box):
    e = exact(box)
    return float((e[1] - e[0]) * (e[3] - e[2]) * (e[5] - e[4]))


ROOT1 = (1, 0, 0, 0, 0, 0, 0)
ROOT2 = (2, 0, 0, 0, 0, 0, 0)
