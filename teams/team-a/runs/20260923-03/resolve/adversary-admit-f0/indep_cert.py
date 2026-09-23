#!/usr/bin/env python3
"""indep_cert.py -- resolve/adversary-admit-f0.  Resolver-written; imports nothing from the object.

Exact (Fraction/int only) ground truth for the test inputs used in this resolution:

  build(m, variant)    the big-digit family: 17 squares, centre of square k at
                       (3/5 + 6/5 (k mod 5), 3/5 + 6/5 floor(k/5)), rotation from
                       t_k = tan(theta_k/2) = (k+1)/10^m:  c = (1-t^2)/(1+t^2), s = 2t/(1+t^2),
                       so c^2 + s^2 = 1 exactly and cos/sin have (2m+1)-digit parts.
      variant 'feas'   L = 6;
      variant 'wall'   L = 59/10 (the three squares of column 4 cross the right wall);
      variant 'overlap' L = 6, square 1 moved to centre x = 3/2 (distance 9/10 from square 0);
      variant 'belowU' L = 467/100 < 9351/2000 < U.

  certify(L, squares)  exact certificates, each with a one-line proof:
      FEASIBLE (certified_feasible): no vertex beyond a wall (so, by convexity, the square
          lies in [0,L]^2) and every pair box-separated, where
          square k lies in the closed box a_k + [-w_k, w_k]^2,
          w_k = (|c|+|s|)/2 (support function of a_k + R Q in the directions e1, e2);
          if every box lies in [0,L]^2 and every two boxes are separated along x or y
          (|dx| >= w_i + w_j or |dy| >= w_i + w_j), the squares are contained and have
          disjoint interiors.  (Sufficient condition only.)
      wall witnesses: an exact vertex a + (e u + d v)/2 with a coordinate < 0 or > L;
          the vertex belongs to the closed square, so the square is not in [0,L]^2.
          count_walls counts (square, side) with a vertex beyond that side, which equals
          "support margin < 0" because the extreme vertex realises the support function.
      disc witnesses: |a_i - a_j|^2 < 1.  The open disc of radius 1/2 about a_k lies in
          int(Q_k) (inradius 1/2), and two such discs meet, so the interiors meet.
  recheck_violation(...) re-checks a violation record printed by a checker, exactly:
      a wall witness must be one of the 4 exact vertices of the named square and lie beyond
      the named side; an overlap witness z must satisfy |(z-a).u| < 1/2 and |(z-a).v| < 1/2
      for both squares of the pair.
"""
import json
import sys
from fractions import Fraction as F

sys.set_int_max_str_digits(0)      # this module parses only its own / known files


def rat(v):
    if type(v) is int:
        return F(v)
    if type(v) is not str:
        raise ValueError("not a rational: %r" % type(v))
    num, _, den = v.partition("/")
    return F(int(num), int(den) if den else 1)


def load(path):
    with open(path, "rb") as fh:
        d = json.loads(fh.read().decode("utf-8"))
    L = rat(d["L"])
    sq = [(rat(r["x"]), rat(r["y"]), rat(r["cos"]), rat(r["sin"])) for r in d["squares"]]
    return L, sq


def build(m, variant):
    rows = []
    for k in range(17):
        t = F(k + 1, 10 ** m)
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        x, y = F(3, 5) + F(6, 5) * (k % 5), F(3, 5) + F(6, 5) * (k // 5)
        if variant == "overlap" and k == 1:
            x = F(3, 2)
        rows.append({"x": str(x), "y": str(y), "cos": str(c), "sin": str(s)})
    L = {"feas": F(6), "wall": F(59, 10), "overlap": F(6), "belowU": F(467, 100)}[variant]
    return {"L": str(L), "squares": rows}


def vertices(q):
    x, y, c, s = q
    u, v = (c, s), (-s, c)
    return [(x + (e * u[0] + d * v[0]) / 2, y + (e * u[1] + d * v[1]) / 2)
            for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def count_walls(L, sq):
    out = []
    for k, q in enumerate(sq):
        P = vertices(q)
        for side, bad in (("left", min(p[0] for p in P) < 0), ("right", max(p[0] for p in P) > L),
                          ("bottom", min(p[1] for p in P) < 0), ("top", max(p[1] for p in P) > L)):
            if bad:
                out.append((k, side))
    return out


def certify(L, sq):
    """Return dict: unit (all c^2+s^2=1), walls (list), disc_pairs (list), box_feasible (bool)."""
    unit = all(c * c + s * s == 1 for (_, _, c, s) in sq)
    walls = count_walls(L, sq)
    n = len(sq)
    disc = [(i, j) for i in range(n) for j in range(i + 1, n)
            if (sq[i][0] - sq[j][0]) ** 2 + (sq[i][1] - sq[j][1]) ** 2 < 1]
    w = [(abs(c) + abs(s)) / 2 for (_, _, c, s) in sq]
    box_in = all(x - wk >= 0 and x + wk <= L and y - wk >= 0 and y + wk <= L
                 for (x, y, _, _), wk in zip(sq, w))
    box_sep = all(abs(sq[i][0] - sq[j][0]) >= w[i] + w[j] or abs(sq[i][1] - sq[j][1]) >= w[i] + w[j]
                  for i in range(n) for j in range(i + 1, n))
    sep = {(i, j) for i in range(n) for j in range(i + 1, n)
           if abs(sq[i][0] - sq[j][0]) >= w[i] + w[j] or abs(sq[i][1] - sq[j][1]) >= w[i] + w[j]}
    undecided = [(i, j) for i in range(n) for j in range(i + 1, n) if (i, j) not in sep and (i, j) not in disc]
    # exact violation count is known when every pair is box-separated (no overlap) or
    # disc-overlapping (overlap); walls are always decided exactly by the vertices.
    exact = None if undecided else len(walls) + len(disc)
    return {"n": n, "unit": unit, "walls": walls, "disc_pairs": disc, "undecided_pairs": undecided,
            "exact_violation_count": exact,
            "certified_feasible": unit and n == 17 and exact == 0,
            "box_feasible": unit and n == 17 and box_in and box_sep}


def recheck_violation(L, sq, rec):
    """Exact re-check of one printed violation record; returns True iff the witness is valid."""
    if rec["type"] == "wall":
        k, side = rec["square"], rec["side"]
        z = tuple(rat(t) for t in rec["witness_vertex_of_square_outside_box"])
        if z not in vertices(sq[k]):
            return False
        return {"left": z[0] < 0, "right": z[0] > L, "bottom": z[1] < 0, "top": z[1] > L}[side]
    if rec["type"] == "overlap":
        z = tuple(rat(t) for t in rec["witness_point_in_both_interiors"])
        for k in rec["pair"]:
            x, y, c, s = sq[k]
            d = (z[0] - x, z[1] - y)
            if not (abs(d[0] * c + d[1] * s) < F(1, 2) and abs(-d[0] * s + d[1] * c) < F(1, 2)):
                return False
        return True
    return False


if __name__ == "__main__":
    L, sq = load(sys.argv[1])
    r = certify(L, sq)
    print("n=%d unit=%s walls=%d disc_pairs=%d box_feasible=%s" %
          (r["n"], r["unit"], len(r["walls"]), len(r["disc_pairs"]), r["box_feasible"]))
