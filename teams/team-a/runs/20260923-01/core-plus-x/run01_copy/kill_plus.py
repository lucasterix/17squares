"""Exact certificate that a configuration (Q_1, Q_2, p) admits NO vertical core position b_i in [rs, rs+d] for some
row-r core i (so it violates R_core+ for every b), using convexity.

For fixed Q and fixed x-range (p_i, p_i+s), the SAT gap  g(b) = max over the axes n in {e1,e2,u,v} of
   max( min_R n.z - max_Q n.z , min_Q n.z - max_R n.z )
between the square and the rectangle (p_i,p_i+s) x (b, b+s) is a maximum of affine functions of b, hence CONVEX.
Interiors are disjoint iff g(b) >= 0. A convex function that is < 0 at both endpoints of an interval is < 0 on it.
Certificate: a partition rs = c_0 < c_1 < ... < c_m = rs+d such that on every piece [c_t, c_{t+1}] some square j has
g_j(c_t) < 0 and g_j(c_{t+1}) < 0 (then Q_j meets the open core for every b in the piece). Floats choose the cut
points; every decision is a Fraction comparison.

Usage: /opt/homebrew/bin/python3 kill_plus.py candidate.json [out.json]
"""
import json
import sys
from fractions import Fraction as Fr

from core_geom import Scale, Square, square_rect_gap


def fr(x):
    return Fr(x)


def gap(Q, xint, b, s):
    return square_rect_gap(Q, xint, (b, b + s))[0]


def certify_core(Q, xint, sc, r, max_pieces=64):
    lo, hi = r * sc.s, r * sc.s + sc.d
    s = sc.s
    # greedy: from the left endpoint, find (by bisection on floats, then exact check) the longest piece killed by one square
    pieces = []
    c = lo
    while c < hi:
        best = None
        for j in range(2):
            if gap(Q[j], xint, c, s) >= 0:
                continue
            # find the largest e in (c, hi] with gap_j(e) < 0 (convexity: the negative set is an interval)
            a, e = c, hi
            if gap(Q[j], xint, e, s) < 0:
                cand = e
            else:
                for _ in range(60):
                    m = (a + e) / 2
                    if gap(Q[j], xint, m, s) < 0:
                        a = m
                    else:
                        e = m
                cand = a
                # step slightly inside and re-verify exactly
                cand = a if gap(Q[j], xint, a, s) < 0 else None
            if cand is not None and (best is None or cand > best[1]):
                best = (j, cand)
        if best is None:
            return None, pieces
        j, e = best
        assert gap(Q[j], xint, c, s) < 0 and gap(Q[j], xint, e, s) < 0
        pieces.append({"from": str(c), "to": str(e), "killer": "Q%d" % (j + 1),
                       "gap_from": str(gap(Q[j], xint, c, s)), "gap_to": str(gap(Q[j], xint, e, s))})
        if e >= hi:
            return True, pieces
        if e == c:
            return None, pieces
        c = e
        if len(pieces) > max_pieces:
            return None, pieces
    return True, pieces


def main():
    cand = json.load(open(sys.argv[1]))
    sc = Scale(fr(cand.get("scale_s", "3937/4000")))
    r = int(cand["r"])
    Q = [Square([fr(t) for t in cand[k]["z"]], [fr(t) for t in cand[k]["u"]]) for k in ("Q1", "Q2")]
    p = [fr(t) for t in cand["p"]]
    out = {"scale_s": str(sc.s), "r": r, "cores": []}
    killed_any = False
    for i in range(3):
        xint = (p[i], p[i] + sc.s)
        ok, pieces = certify_core(Q, xint, sc, r)
        out["cores"].append({"core": i + 1, "x_range": [str(xint[0]), str(xint[1])],
                             "no_admissible_b": bool(ok), "pieces": pieces})
        killed_any = killed_any or bool(ok)
        print("core %d x-range (%.5f,%.5f): %s (%d pieces)" % (
            i + 1, float(xint[0]), float(xint[1]), "NO admissible b in [rs,rs+d] (certified)" if ok
            else "admissible b may exist (not certified)", len(pieces)))
    out["status"] = "KILLED by R_core+ for every b" if killed_any else "NOT killed"
    print(out["status"])
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()
