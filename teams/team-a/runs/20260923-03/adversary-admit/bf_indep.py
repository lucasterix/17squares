#!/usr/bin/env python3
"""bf_indep.py -- adversary-admit's own brute-force exact reference (Team A 20260923-03).

Written by the auditor without importing or copying admit_indep.py.  Standard
library only; Fraction / integer arithmetic only; no floats in any decision.

Geometry (different method from the audited SAT + Sutherland-Hodgman path):
  * square k = conv of its 4 vertices a + R(e/2, d/2), R = [[c,-s],[s,c]];
  * containment: every vertex in the closed box [0,L]^2 (convex hull argument);
  * interiors meet  <=>  area(P n Q) > 0  <=>  the candidate set
        {vertices of P in closed Q} u {vertices of Q in closed P}
        u {transversal crossings of a closed edge of P with a closed edge of Q}
    contains three non-collinear points.  (Every extreme point of the compact
    convex set P n Q is in the candidate set and every candidate lies in P n Q,
    so P n Q = conv(candidates); int P n int Q = int(P n Q).)  Point-in-polygon
    uses edge cross products, not the (u,v) frame.

Comparator (different method from Sturm): uniqueness and simplicity of the root
of PL in (lo,hi) are certified by Descartes' rule of signs after the Moebius map
x = (lo + hi*y)/(1+y); one sign variation <=> exactly one root, simple.  A
rational L inside the bracket is then decided by sign(PL(L)) vs sign(PL(lo)).
"""
import json
import re
from fractions import Fraction

HALF = Fraction(1, 2)


# ------------------------------------------------------------------ parsing --
def to_q(v):
    if isinstance(v, bool):
        raise ValueError("bool")
    if isinstance(v, int):
        return Fraction(v)
    if isinstance(v, str) and re.fullmatch(r"-?[0-9]+(/[0-9]+)?", v, flags=re.ASCII):
        return Fraction(v)
    raise ValueError("not an exact rational: %r" % (v,))


def load(path):
    with open(path, "rb") as fh:
        d = json.loads(fh.read().decode("utf-8"))
    L = to_q(d["L"])
    sq = [(to_q(r["x"]), to_q(r["y"]), to_q(r["cos"]), to_q(r["sin"])) for r in d["squares"]]
    return L, sq


# ----------------------------------------------------------------- geometry --
def verts(q):
    x, y, c, s = q
    out = []
    for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        ex, dy = Fraction(e, 2), Fraction(d, 2)
        out.append((x + c * ex - s * dy, y + s * ex + c * dy))
    return out


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def in_closed_poly(P, z):
    """P convex, counter-clockwise."""
    m = len(P)
    return all(cross(P[k], P[(k + 1) % m], z) >= 0 for k in range(m))


def is_ccw(P):
    m = len(P)
    return sum(P[k][0] * P[(k + 1) % m][1] - P[(k + 1) % m][0] * P[k][1] for k in range(m)) > 0


def crossings(P, Q):
    pts = []
    for i in range(4):
        p1, p2 = P[i], P[(i + 1) % 4]
        d1 = (p2[0] - p1[0], p2[1] - p1[1])
        for j in range(4):
            q1, q2 = Q[j], Q[(j + 1) % 4]
            d2 = (q2[0] - q1[0], q2[1] - q1[1])
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if den == 0:
                continue
            w = (q1[0] - p1[0], q1[1] - p1[1])
            t = (w[0] * d2[1] - w[1] * d2[0]) / den
            u = (w[0] * d1[1] - w[1] * d1[0]) / den
            if 0 <= t <= 1 and 0 <= u <= 1:
                pts.append((p1[0] + t * d1[0], p1[1] + t * d1[1]))
    return pts


def interiors_meet(qa, qb):
    P, Q = verts(qa), verts(qb)
    if not (is_ccw(P) and is_ccw(Q)):
        raise RuntimeError("orientation")
    cand = [p for p in P if in_closed_poly(Q, p)] + [p for p in Q if in_closed_poly(P, p)] + crossings(P, Q)
    uniq = []
    for p in cand:
        if p not in uniq:
            uniq.append(p)
    if len(uniq) < 3:
        return False
    p0, p1 = uniq[0], uniq[1]
    return any(cross(p0, p1, z) != 0 for z in uniq[2:])


def walls_bad(q, L):
    bad = []
    V = verts(q)
    if min(p[0] for p in V) < 0:
        bad.append("left")
    if max(p[0] for p in V) > L:
        bad.append("right")
    if min(p[1] for p in V) < 0:
        bad.append("bottom")
    if max(p[1] for p in V) > L:
        bad.append("top")
    return bad


def geometry(L, sq):
    """Return (wall_set, pair_set): sets of (k, side) and (i, j) violations."""
    walls = set()
    for k, q in enumerate(sq):
        if q[2] * q[2] + q[3] * q[3] != 1:
            raise ValueError("non-unit rotation")
        for side in walls_bad(q, L):
            walls.add((k, side))
    pairs = set()
    n = len(sq)
    for i in range(n):
        for j in range(i + 1, n):
            if interiors_meet(sq[i], sq[j]):
                pairs.add((i, j))
    return walls, pairs


# --------------------------------------------------------------- comparator --
PL_DESC_BF = [4775, -190430, 3501307, -39318012, 300416928, -1640654808, 6502333062,
              -18310153596, 32970034584, -18522084588, -93528282146, 350268230564,
              -662986732745, 808819596154, -660388959899, 358189195800, -126167814419,
              26662976550, -2631254953]
LO_BF, HI_BF = Fraction(46755, 10000), Fraction(46756, 10000)


def peval(desc, x):
    acc = Fraction(0)
    for c in desc:
        acc = acc * x + c
    return acc


def sgn(v):
    return (v > 0) - (v < 0)


def poly_mul(a, b):  # ascending
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def descartes_variations_on(desc, lo, hi):
    """Sign variations of (1+y)^n p((lo+hi*y)/(1+y)) (ascending in y)."""
    asc = list(reversed(desc))
    n = len(asc) - 1
    tot = [Fraction(0)] * (n + 1)
    for k, c in enumerate(asc):
        term = [Fraction(c)]
        for _ in range(k):
            term = poly_mul(term, [Fraction(lo), Fraction(hi)])
        for _ in range(n - k):
            term = poly_mul(term, [Fraction(1), Fraction(1)])
        for i, t in enumerate(term):
            tot[i] += t
    signs = [sgn(t) for t in tot if t != 0]
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


class RefBF:
    def __init__(self, desc=PL_DESC_BF, lo=LO_BF, hi=HI_BF):
        self.desc, self.lo, self.hi = list(desc), Fraction(lo), Fraction(hi)
        self.slo, self.shi = sgn(peval(self.desc, self.lo)), sgn(peval(self.desc, self.hi))
        if self.slo == 0 or self.shi == 0 or self.slo == self.shi:
            raise RuntimeError("bracket")
        if descartes_variations_on(self.desc, self.lo, self.hi) != 1:
            raise RuntimeError("Descartes test does not certify a unique simple root")

    def compare(self, x):
        x = Fraction(x)
        if x <= self.lo:
            return "less"
        if x >= self.hi:
            return "greater"
        s = sgn(peval(self.desc, x))
        if s == 0:
            return "equal"
        return "less" if s == self.slo else "greater"


if __name__ == "__main__":
    import sys
    L, sq = load(sys.argv[1])
    w, p = geometry(L, sq)
    print(json.dumps({"n": len(sq), "walls": sorted(w), "pairs": sorted(p), "feasible": not w and not p,
                      "vsU": RefBF().compare(L)}))
