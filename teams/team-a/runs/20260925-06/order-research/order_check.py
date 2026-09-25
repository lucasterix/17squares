#!/usr/bin/env python3
"""A-022 order-research exact checker (Fraction only; no floats in any verdict).

Replay (from the worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/order-research/order_check.py

Parts
  N  negative control: E1 rational packing at L=V (Team B, pinned 49d4f23),
     exact admissibility re-check (containment + 8-branch SAT on all 136 pairs),
     then SLICE-ORDER on both axes: pair orientation at 9 rational abscissae per
     overlap (sample consistency only; the theorem is the proof), acyclicity by
     Kahn, and agreement of every orientation bit with the sign of a separating
     normal (SEP-CONE lemma).  E1 must PASS (it is an actual packing).
  C1 closed-slice counterexample (why OPEN projections are required).
  C2 abstract CROSS-STACK control: per-line length sums and per-line positioned
     disjointness pass, the pose-linked cross-line stack fails.
  C3 abstract pair-flip control: per-line sums pass, order constancy fails.
  C4 exact counterexample to the JOINT (x-order union y-order) assertion: two
     edge-sharing squares at frame (3/5,4/5) give a 2-cycle; E1 union also reported.
"""
import json, subprocess
from fractions import Fraction as F

GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
E1_REF = "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"
V = F(11689, 2500)


def verts(sq):
    x, y, c, s = sq
    u = (c / 2, s / 2); w = (-s / 2, c / 2)
    return [(x + e1 * u[0] + e2 * w[0], y + e1 * u[1] + e2 * w[1])
            for e1, e2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def slice_at(P, x):
    """Vertical slice [a,b] of convex polygon P (vertex list) at abscissa x."""
    ys = []
    n = len(P)
    for k in range(n):
        (x0, y0), (x1, y1) = P[k], P[(k + 1) % n]
        if x0 == x1:
            if x0 == x:
                ys += [y0, y1]
            continue
        lo, hi = min(x0, x1), max(x0, x1)
        if lo <= x <= hi:
            ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return (min(ys), max(ys)) if ys else None


def sat_normals(sq):
    _, _, c, s = sq
    return [(c, s), (-s, c), (-c, -s), (s, -c)]


def support(P, n):
    return max(n[0] * p[0] + n[1] * p[1] for p in P)


def separating(Pi, Pj, normals):
    """Normals n with max_{Pi} n.p <= min_{Pj} n.p (i on the negative side)."""
    out = []
    for n in normals:
        if support(Pi, n) <= -support(Pj, (-n[0], -n[1])):
            out.append(n)
    return out


def transpose(P):
    return [(q[1], q[0]) for q in P]


def order_axis(polys, sqs, label):
    N = len(polys)
    edges = {}
    samples = 0
    for i in range(N):
        for j in range(i + 1, N):
            li, ri = min(p[0] for p in polys[i]), max(p[0] for p in polys[i])
            lj, rj = min(p[0] for p in polys[j]), max(p[0] for p in polys[j])
            lo, hi = max(li, lj), min(ri, rj)
            if not lo < hi:
                continue  # open projections disjoint: pair not oriented
            bits = set()
            for t in range(1, 10):
                x = lo + (hi - lo) * t / 10
                ai, bi = slice_at(polys[i], x)
                aj, bj = slice_at(polys[j], x)
                assert ai < bi and aj < bj, "nondegenerate open slice"
                if bi <= aj:
                    bits.add((i, j))
                elif bj <= ai:
                    bits.add((j, i))
                else:
                    raise AssertionError(f"{label}: slices overlap {i},{j} at {x}")
                samples += 1
            assert len(bits) == 1, f"{label}: order flips for pair {i},{j}"
            (lowr, upr), = bits
            # SEP-CONE: every separating normal (lower -> upper) has positive
            # second coordinate in this frame.
            ns = sat_normals(sqs[i]) + sat_normals(sqs[j])
            if label == "y-slices(transposed)":
                ns = [(n[1], n[0]) for n in ns]
            seps = separating(polys[lowr], polys[upr], ns)
            assert seps, "some SAT normal separates (actual packing)"
            assert all(n[1] > 0 for n in seps), f"{label}: sep normal sign {i},{j}"
            edges[(i, j)] = (lowr, upr)
    # Kahn acyclicity
    succ = {k: set() for k in range(N)}
    indeg = {k: 0 for k in range(N)}
    for (a, b) in edges.values():
        succ[a].add(b); indeg[b] += 1
    ready = sorted(k for k in range(N) if indeg[k] == 0)
    perm = []
    while ready:
        k = ready.pop(0); perm.append(k)
        for m in sorted(succ[k]):
            indeg[m] -= 1
            if indeg[m] == 0:
                ready.append(m)
        ready.sort()
    acyclic = len(perm) == N
    return {"oriented_pairs": len(edges), "samples": samples,
            "acyclic": acyclic, "bottom_to_top_perm": perm}


def part_N():
    raw = subprocess.run([GIT, "show", E1_REF], capture_output=True, check=True).stdout
    d = json.loads(raw)
    L = F(d["L"]); assert L == V
    sqs = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in d["squares"]]
    assert len(sqs) == 17
    for q in sqs:
        assert q[2] ** 2 + q[3] ** 2 == 1
    polys = [verts(q) for q in sqs]
    for P in polys:
        for (px, py) in P:
            assert 0 <= px <= L and 0 <= py <= L
    for i in range(17):
        for j in range(i + 1, 17):
            ns = sat_normals(sqs[i]) + sat_normals(sqs[j])
            assert separating(polys[i], polys[j], ns), f"E1 overlap {i},{j}"
    rx = order_axis(polys, sqs, "x-slices")
    ry = order_axis([transpose(P) for P in polys], sqs, "y-slices(transposed)")
    return {"E1_admissible_exact": True, "x": rx, "y": ry, "union": union_relation(polys)}


def part_C1():
    A = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1)), (F(0), F(1))]
    B = [(F(1), F(0)), (F(2), F(0)), (F(2), F(1)), (F(1), F(1))]
    sa, sb = slice_at(A, F(1)), slice_at(B, F(1))
    strict = sa[1] <= sb[0] or sb[1] <= sa[0]
    return {"slice_A_at_1": [str(v) for v in sa], "slice_B_at_1": [str(v) for v in sb],
            "closed_slices_ordered": strict}


def part_C2():
    """Near-axis (tau=0) chords, x1=0, x2=1/2, L=V.  B1,B2 below M at x1 only;
    C1,C2 above M at x2 only.  Per-line data chosen independently per line."""
    L = V
    line1 = {"B1": (F(0), F(1)), "B2": (F(1), F(2)), "M": (F(2), F(3))}
    line2 = {"M": (F(0), F(1)), "C1": (F(1), F(2)), "C2": (F(2), F(3))}
    def ok(line):
        iv = sorted(line.values())
        disj = all(iv[k][1] <= iv[k + 1][0] for k in range(len(iv) - 1))
        inside = all(0 <= a and b <= L for a, b in iv)
        return sum(b - a for a, b in iv) <= L, disj and inside
    s1, p1 = ok(line1); s2, p2 = ok(line2)
    # pose link for M with tau=0: a_M, b_M independent of x (slope tan 0 = 0),
    # so b_M(x2)-a_M(x1) = 1 in any pose-realisation.
    below_x1 = 2; above_x2 = 2
    cross_lhs = below_x1 + 1 + above_x2
    return {"per_line_sums_pass": [s1, s2], "per_line_positioned_pass": [p1, p2],
            "abstract_M_positions_consistent": line1["M"] == line2["M"],
            "cross_stack_lhs": str(cross_lhs), "L": str(L),
            "cross_stack_pass": cross_lhs <= L}


def part_C3():
    L = V
    line1 = {"A": (F(0), F(1)), "B": (F(2), F(3))}
    line2 = {"B": (F(0), F(1)), "A": (F(2), F(3))}
    sums = [sum(b - a for a, b in l.values()) <= L for l in (line1, line2)]
    o1 = line1["A"][1] <= line1["B"][0]
    o2 = line2["A"][1] <= line2["B"][0]
    return {"per_line_sums_pass": sums, "A_below_B_line1": o1, "A_below_B_line2": o2,
            "order_constant": o1 == o2}


def union_relation(polys):
    """Arrows i->j if (open x-overlap and i below j) or (open y-overlap and i left of j)."""
    N = len(polys); arrows = set(); both = 0; quad = {}
    for i in range(N):
        for j in range(i + 1, N):
            ox = oy = None
            for axis in (0, 1):
                Pi = polys[i] if axis == 0 else [(q[1], q[0]) for q in polys[i]]
                Pj = polys[j] if axis == 0 else [(q[1], q[0]) for q in polys[j]]
                lo = max(min(p[0] for p in Pi), min(p[0] for p in Pj))
                hi = min(max(p[0] for p in Pi), max(p[0] for p in Pj))
                if lo < hi:
                    x = (lo + hi) / 2
                    ai, bi = slice_at(Pi, x); aj, bj = slice_at(Pj, x)
                    r = (i, j) if bi <= aj else (j, i)
                    arrows.add(r)
                    if axis == 0: ox = r
                    else: oy = r
            if ox and oy:
                both += 1
                key = "NE/SW" if ox == oy else "NW/SE"
                quad[key] = quad.get(key, 0) + 1
    two_cycles = sorted((a, b) for (a, b) in arrows if (b, a) in arrows and a < b)
    return {"pairs_overlapping_both_axes": both, "quadrant_types": quad,
            "union_two_cycles": [list(t) for t in two_cycles]}


def part_C4():
    """Two unit squares, frame cos=3/5, sin=4/5, sharing an edge; j = i + (4/5,-3/5)."""
    c, s = F(3, 5), F(4, 5)
    qi = (F(0), F(0), c, s); qj = (F(4, 5), F(-3, 5), c, s)
    Pi, Pj = verts(qi), verts(qj)
    sep = separating(Pi, Pj, sat_normals(qi) + sat_normals(qj))
    return {"interior_disjoint": bool(sep), "separating_normals": [[str(a), str(b)] for a, b in sep],
            **union_relation([Pi, Pj])}


if __name__ == "__main__":
    out = {"N": part_N(), "C1": part_C1(), "C2": part_C2(), "C3": part_C3(), "C4": part_C4()}
    print(json.dumps(out, indent=1))
    ok = (out["N"]["x"]["acyclic"] and out["N"]["y"]["acyclic"]
          and not out["C1"]["closed_slices_ordered"]
          and all(out["C2"]["per_line_sums_pass"]) and all(out["C2"]["per_line_positioned_pass"])
          and not out["C2"]["cross_stack_pass"]
          and all(out["C3"]["per_line_sums_pass"]) and not out["C3"]["order_constant"]
          and out["C4"]["interior_disjoint"] and len(out["C4"]["union_two_cycles"]) == 1)
    print("ALL_EXPECTED" if ok else "UNEXPECTED")
