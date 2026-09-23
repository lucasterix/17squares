"""Small exact helpers shared by the auditor's own checkers (no producer code).

vertices(px, py, c, s): the four vertices of the unit square centred at (px, py)
  with edge directions (c, s) and (-s, c) (exact if c^2 + s^2 = 1 exactly).
actual_chord(x0, verts): length of {x = x0} intersected with the INTERIOR.
chain_from_boxes(boxes): Lemma chain's extraction.  boxes = [(cx, cy, side)];
  returns (axis, indices of five boxes with pairwise disjoint OPEN projections
  on that axis), found by greedy colouring of the open x-interval graph in
  order of left endpoints (a clique of size five -> axis 1, else a colour class
  of size >= 5 -> axis 0), or None if neither occurs (impossible for 17 boxes
  with disjoint interiors, by the lemma).
"""
from fractions import Fraction as F


def vertices(px, py, c, s):
    out = []
    for a, bb in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
        out.append((px + F(a, 2) * c - F(bb, 2) * s, py + F(a, 2) * s + F(bb, 2) * c))
    return out


def actual_chord(x0, verts):
    xs = [v[0] for v in verts]
    if x0 <= min(xs) or x0 >= max(xs):
        return F(0)
    ys = []
    for i in range(4):
        (x1, y1), (x2, y2) = verts[i], verts[(i + 1) % 4]
        if x1 == x2:
            continue
        if min(x1, x2) <= x0 <= max(x1, x2):
            ys.append(y1 + (y2 - y1) * (x0 - x1) / (x2 - x1))
    return max(ys) - min(ys)


def _open_meet(a1, a2, b1, b2):
    return max(a1, b1) < min(a2, b2)


def chain_from_boxes(boxes):
    n = len(boxes)
    iv = [(cx - s / 2, cx + s / 2) for (cx, cy, s) in boxes]
    order = sorted(range(n), key=lambda i: iv[i][0])
    colour = {}
    for pos, i in enumerate(order):
        nb = [j for j in order[:pos] if _open_meet(*iv[i], *iv[j])]
        # earlier neighbours + i share (left_i, left_i + delta): a clique
        if len(nb) + 1 >= 5:
            clique = nb[:4] + [i]
            ivy = [(boxes[k][1] - boxes[k][2] / 2, boxes[k][1] + boxes[k][2] / 2) for k in clique]
            for a in range(5):
                for c in range(a + 1, 5):
                    assert _open_meet(*iv[clique[a]], *iv[clique[c]])
                    assert not _open_meet(*ivy[a], *ivy[c]), "boxes overlap"
            return (1, clique)
        used = {colour[j] for j in nb}
        colour[i] = min(k for k in range(n + 1) if k not in used)
    classes = {}
    for i, k in colour.items():
        classes.setdefault(k, []).append(i)
    for k, members in classes.items():
        if len(members) >= 5:
            m = members[:5]
            for a in range(5):
                for c in range(a + 1, 5):
                    assert not _open_meet(*iv[m[a]], *iv[m[c]])
            return (0, m)
    return None
