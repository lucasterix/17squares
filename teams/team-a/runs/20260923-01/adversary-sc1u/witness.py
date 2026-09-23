#!/usr/bin/env python3
"""adversary-sc1u: exact upper bound on the sharp SC1U constant.

(1) Exact scan of the TRUE minimum SAT slack m(theta1,theta2) (validate.true_margin)
    on a rational grid near the minimising leaf of adv_verify in a given cell.
(2) At the best grid point, extract explicit centres z1, z2 (maximising vertices of
    the true regions for the worst branch) and re-verify with a THIRD method,
    directly from the definitions: square vertices inside [0,V]^2, eq:box, and for
    each of the 24 open rectangles an exact separating-axis test of int(z+Q) vs R;
    Lemma-2 corner conditions for interior cells.  Then recompute the penetration
    depth min_branches (c - sigma n.(z1-z2)) exactly and check F > D exactly.
Usage: python3 witness.py <k> <r> <u1lo> <u1hi> <u2lo> <u2hi> <N>
"""
import sys, os, json
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adv_verify as A
import validate as Vd


def square_vertices(z, n):
    p = A.perp(n)
    h = Fr(1, 2)
    return [(z[0] + (s1 * n[0] + s2 * p[0]) * h, z[1] + (s1 * n[1] + s2 * p[1]) * h)
            for s1, s2 in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def open_overlap_square_rect(Sv, n, R):
    """int(square) cap R (open rectangle) nonempty?  exact SAT over the 4 axes."""
    (x0, x1), (y0, y1) = R
    Rv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for ax in ((1, 0), (0, 1), n, A.perp(n)):
        a = [A.dot(ax, v) for v in Sv]
        b = [A.dot(ax, v) for v in Rv]
        if max(a) <= min(b) or max(b) <= min(a):
            return False          # separated (projections meet in at most a point)
    return True


def admissible(k, r, z, u):
    n = A.npt(u)
    w = abs(n[0]) + abs(n[1]); f = A.fw(w)
    Sv = square_vertices(z, n)
    checks = {}
    checks["container"] = all(0 <= v[0] <= A.V and 0 <= v[1] <= A.V for v in Sv)
    checks["eq_box"] = (k * A.SS + f / 2 <= z[0] <= (k + 1) * A.SS + A.DD - f / 2 and
                        r * A.SS + f / 2 <= z[1] <= (r + 1) * A.SS + A.DD - f / 2)
    checks["rects"] = not any(open_overlap_square_rect(Sv, n, R) for R in A.rectangles(k, r))
    if k in (1, 2) and r in (1, 2):
        xs = [v[0] for v in Sv]; ys = [v[1] for v in Sv]
        right = max(xs) > (k + 1) * A.SS + A.DD; left = min(xs) < k * A.SS
        top = max(ys) > (r + 1) * A.SS + A.DD; bot = min(ys) < r * A.SS
        checks["lemma2"] = not ((right and top) or (left and bot) or (left and top) or (right and bot))
    return all(checks.values()), checks


def argmax_vertex(pieces, l):
    best = None
    for P in pieces:
        for v in P:
            val = A.dot(l, v)
            if best is None or val > best[0]:
                best = (val, v)
    return best[1]


def main():
    k, r = int(sys.argv[1]), int(sys.argv[2])
    u1lo, u1hi, u2lo, u2hi = (Fr(x) for x in sys.argv[3:7])
    N = int(sys.argv[7])
    best = None
    for i in range(N + 1):
        u1 = u1lo + (u1hi - u1lo) * i / N
        for j in range(N + 1):
            u2 = u2lo + (u2hi - u2lo) * j / N
            n1, n2 = A.npt(u1), A.npt(u2)
            F = A.fw(abs(n1[0]) + abs(n1[1])) + A.fw(abs(n2[0]) + abs(n2[1]))
            if F <= A.DREG:
                continue
            res = Vd.true_margin(k, r, u1, u2)
            if res is None:
                continue
            if best is None or res[0] < best[0]:
                best = (res[0], u1, u2)
    m, u1, u2 = best
    P1, n1 = Vd.true_region_pieces(k, r, u1)
    P2, n2 = Vd.true_region_pieces(k, r, u2)
    cD, sD = A.dot(n1, n2), A.cross(n2, n1)
    c = (1 + abs(cD) + abs(sD)) / 2
    # worst branch and its maximising centres
    worst = None
    for n in (n1, A.perp(n1), n2, A.perp(n2)):
        for sg in (1, -1):
            l = (sg * n[0], sg * n[1])
            z1 = argmax_vertex(P1, l); z2 = argmax_vertex(P2, (-l[0], -l[1]))
            val = c - A.dot(l, (z1[0] - z2[0], z1[1] - z2[1]))
            if worst is None or val < worst[0]:
                worst = (val, z1, z2)
    _, z1, z2 = worst
    ok1, ch1 = admissible(k, r, z1, u1)
    ok2, ch2 = admissible(k, r, z2, u2)
    dz = (z1[0] - z2[0], z1[1] - z2[1])
    pd = min(c - sg * A.dot(n, dz) for n in (n1, A.perp(n1), n2, A.perp(n2)) for sg in (1, -1))
    F = A.fw(abs(n1[0]) + abs(n1[1])) + A.fw(abs(n2[0]) + abs(n2[1]))
    out = {"cell": [k, r], "grid": [str(u1lo), str(u1hi), str(u2lo), str(u2hi), N],
           "u1": str(u1), "u2": str(u2), "F_minus_D_float_eye": float(F - A.DREG), "F_gt_D": F > A.DREG,
           "true_min_slack_floor12": str(A.floor_dec(m)), "true_min_slack_float_eye": float(m),
           "z1": [str(z1[0]), str(z1[1])], "z2": [str(z2[0]), str(z2[1])],
           "z1_admissible": ok1, "z1_checks": ch1, "z2_admissible": ok2, "z2_checks": ch2,
           "penetration_depth_exact_equals_min_slack": pd == m,
           "penetration_depth_ceil12": str(-A.floor_dec(-pd)),
           "pd_below_0.0115": pd < Fr(115, 10000)}
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    with open(os.path.join(od, "witness_k%dr%d.json" % (k, r)), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
