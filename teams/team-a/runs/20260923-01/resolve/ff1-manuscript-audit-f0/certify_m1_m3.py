#!/opt/homebrew/bin/python3
"""Exact certificates for M1 (sampled 0.0115 is not the class infimum) and M2 (intersection area of that pair),
plus an M3 ATTEMPT (same-cell pairs with f1+f2<=D; none found disjoint, reported, not a check). Resolver ff1-manuscript-audit-f0.

The configurations are FOUND with sat_slack.Region (vertex enumeration), but every assertion below is
re-verified DIRECTLY on the final exact data, without octagons:
  * containment: w/2 <= x,y <= L0 - w/2;
  * fat-interval box: ks+f/2 <= x <= (k+1)s+d-f/2 and rs+f/2 <= y <= (r+1)s+d-f/2;
  * open rectangle R vs open square: interiors disjoint iff some n in {e1,e2,u,v} has projection intervals
    overlapping in at most one point (SAT for two convex polygons; edge normals of both);
  * corner quadrants of lem:corner (interior cells only): the four strict inequality pairs are false;
  * pair: g = min_n (h - |n.(a1-a2)|), n in {u1,v1,u2,v2}, h = 1/2 + (|cos D|+|sin D|)/2;
    g > 0 iff the open squares intersect; g <= 0 iff interiors are disjoint.
Replay: /opt/homebrew/bin/python3 certify_m1_m3.py   (expected last line: DONE <n> checks, 0 FAIL)
"""
import math
from sat_slack import F, frame, Region, slack, deficit, pair_h, L0, s, d, gamma, D, C, Bi, dot

N = 0
FAIL = 0


def check(name, ok, info=""):
    global N, FAIL
    N += 1
    if not ok:
        FAIL += 1
    print(("[PASS] " if ok else "[FAIL] ") + name + (("  (" + info + ")") if info else ""))


def proj(n, pts):
    vals = [dot(n, p) for p in pts]
    return min(vals), max(vals)


def square_pts(fr, a):
    c, sn = fr
    u, v = (c, sn), (-sn, c)
    return [(a[0] + e1 * u[0] / 2 + e2 * v[0] / 2, a[1] + e1 * u[1] / 2 + e2 * v[1] / 2)
            for e1 in (1, -1) for e2 in (1, -1)]


def open_disjoint(P, Q, normals):
    for n in normals:
        a0, a1 = proj(n, P)
        b0, b1 = proj(n, Q)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def individual_ok(k, r, fr, a):
    """Direct check of every individual condition of the same-cell model. Returns (ok, detail)."""
    c, sn = fr
    w = abs(c) + abs(sn)
    f = w - gamma * (w * w - 1)
    x, y = a
    if not (w / 2 <= x <= L0 - w / 2 and w / 2 <= y <= L0 - w / 2):
        return False, "containment"
    if not (k * s + f / 2 <= x <= (k + 1) * s + d - f / 2 and r * s + f / 2 <= y <= (r + 1) * s + d - f / 2):
        return False, "fat-interval box"
    # A_j meets C_k and A'_j meets C_r (automatic from length f > d, re-checked)
    if not (x - f / 2 < (k + 1) * s and x + f / 2 > k * s + d and y - f / 2 < (r + 1) * s and y + f / 2 > r * s + d):
        return False, "band"
    sq = square_pts(fr, a)
    u, v = (c, sn), (-sn, c)
    normals = [(F(1), F(0)), (F(0), F(1)), u, v]
    rects = [(C(kp), Bi(i)) for kp in range(4) if kp != k for i in range(4)] + \
            [(Bi(i), C(l)) for l in range(4) if l != r for i in range(4)]
    for (x1, x2), (y1, y2) in rects:
        rp = [(x1, y1), (x1, y2), (x2, y1), (x2, y2)]
        if not open_disjoint(sq, rp, normals):
            return False, "rectangle %s" % str(((float(x1), float(x2)), (float(y1), float(y2))))
    if k in (1, 2) and r in (1, 2):
        R_, L_ = x + w / 2 > (k + 1) * s + d, x - w / 2 < k * s
        T_, B_ = y + w / 2 > (r + 1) * s + d, y - w / 2 < r * s
        if (R_ and T_) or (L_ and B_) or (L_ and T_) or (R_ and B_):
            return False, "corner quadrant"
    return True, "all individual conditions hold"


def deg(t):
    return math.degrees(2 * math.atan(float(t)))


def report_pair(tag, k, r, t1, t2, a1, a2):
    fr1, fr2 = frame(t1), frame(t2)
    ok1, m1 = individual_ok(k, r, fr1, a1)
    ok2, m2 = individual_ok(k, r, fr2, a2)
    check(tag + ": square 1 satisfies every individual condition of cell (%d,%d)" % (k, r), ok1, m1)
    check(tag + ": square 2 satisfies every individual condition of cell (%d,%d)" % (k, r), ok2, m2)
    g = deficit(fr1, a1, fr2, a2)
    P, Q = square_pts(fr1, a1), square_pts(fr2, a2)
    c1, s1 = fr1
    c2, s2 = fr2
    disj = open_disjoint(P, Q, [(c1, s1), (-s1, c1), (c2, s2), (-s2, c2)])
    return g, disj


if __name__ == "__main__":
    # ---------------- M1: an exact configuration of the excluded class with deficit < 0.0115
    k, r = 0, 1
    t1, t2 = F(0), F(3946, 10000)
    fr1, fr2 = frame(t1), frame(t2)
    w1, w2 = abs(fr1[0]) + abs(fr1[1]), abs(fr2[0]) + abs(fr2[1])
    f1, f2 = w1 - gamma * (w1 * w1 - 1), w2 - gamma * (w2 * w2 - 1)
    print("M1 configuration: cell (%d,%d), theta1 = 0, frame2 = (%s, %s) (theta2 = %.6f deg)" % (k, r, fr2[0], fr2[1], deg(t2)))
    check("M1: orientation pair is in the excluded regime f1+f2 > D", f1 + f2 > D, "f1+f2-D = %.6g" % float(f1 + f2 - D))
    best, R1, R2 = slack(k, r, fr1, fr2)
    m, nn, a1, a2 = best
    print("M1: exact m* at this orientation pair and cell =", m, "~ %.8f" % float(m))
    print("M1: argmax centres a1 =", a1, " a2 =", a2)
    g, disj = report_pair("M1", k, r, t1, t2, a1, a2)
    check("M1: the two squares overlap (consistent with thm:samecell): g > 0", g > 0 and not disj, "g = %.8f" % float(g))
    check("M1: g <= m* (the vertex pair realises the infimum at these orientations)", g <= m)
    check("M1: g < 0.0115 - 0.0009 (below the printed 'about 0.0115' at its printed precision)", g < F(106, 10000),
          "g = %s" % g)
    check("M1: g < 0.01151 (the leaf-centre sample minimum reported by the SC1 cross-audit)", g < F(1151, 100000))
    # moving square 2 by g along the minimising normal separates the pair (sup-norm displacement <= Euclidean = g)
    c1, s1 = fr1
    c2, s2 = fr2
    dz = (a1[0] - a2[0], a1[1] - a2[1])
    h = pair_h(fr1, fr2)
    ns = [(c1, s1), (-s1, c1), (c2, s2), (-s2, c2)]
    nstar = min(ns, key=lambda n: h - abs(dot(n, dz)))
    sgn = 1 if dot(nstar, dz) >= 0 else -1
    a2m = (a2[0] - sgn * g * nstar[0], a2[1] - sgn * g * nstar[1])
    check("M1: displacing centre 2 by g*n* (sup-norm <= g) makes the squares interior-disjoint",
          deficit(fr1, a1, fr2, a2m) <= 0 and max(abs(g * nstar[0]), abs(g * nstar[1])) <= g)

    # ---------------- M2: exact intersection area of the M1 pair (a convex-polygon clip, all rational)
    def clip(P, Q):
        """Sutherland-Hodgman: P clipped by convex Q (both counter-clockwise)."""
        out = P
        for i in range(len(Q)):
            A, B = Q[i], Q[(i + 1) % len(Q)]
            inp, out = out, []
            def side(p):
                return (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
            for j in range(len(inp)):
                Pc, Pn = inp[j], inp[(j + 1) % len(inp)]
                sc, sn_ = side(Pc), side(Pn)
                if sc >= 0:
                    out.append(Pc)
                if (sc >= 0) != (sn_ >= 0):
                    tt = sc / (sc - sn_)
                    out.append((Pc[0] + tt * (Pn[0] - Pc[0]), Pc[1] + tt * (Pn[1] - Pc[1])))
            if not out:
                return []
        return out

    def ccw_square(fr, a):
        c, sn = fr
        u, v = (c, sn), (-sn, c)
        cs = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
        return [(a[0] + e1 * u[0] / 2 + e2 * v[0] / 2, a[1] + e1 * u[1] / 2 + e2 * v[1] / 2) for e1, e2 in
                [(1, 1), (-1, 1), (-1, -1), (1, -1)]]

    def area(P):
        return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2

    fr1m, fr2m = frame(F(0)), frame(F(3946, 10000))
    P1, P2 = ccw_square(fr1m, a1), ccw_square(fr2m, a2)
    check("M2 sanity: both squares have exact area 1", area(P1) == 1 and area(P2) == 1)
    Ar = area(clip(P1, P2))
    check("M2: the M1 pair (admissible, in the excluded class) has intersection area < 1.6e-4",
          0 < Ar < F(16, 100000), "area = %.6g" % float(Ar))

    # ---------------- M3 (attempt, not a check): same-cell pairs with f1+f2 <= D
    for (k, r, t1, t2) in [(0, 1, F(38, 100), F(-38, 100)), (0, 1, F(20, 100), F(-38, 100)),
                           (1, 1, F(38, 100), F(-38, 100)), (0, 0, F(38, 100), F(-38, 100))]:
        fr1, fr2 = frame(t1), frame(t2)
        w1, w2 = abs(fr1[0]) + abs(fr1[1]), abs(fr2[0]) + abs(fr2[1])
        f1, f2 = w1 - gamma * (w1 * w1 - 1), w2 - gamma * (w2 * w2 - 1)
        res = slack(k, r, fr1, fr2)
        if res is None:
            print("M3 attempt cell (%d,%d) t=(%s,%s): an admissible region is empty" % (k, r, t1, t2))
            continue
        print("M3 attempt cell (%d,%d) t=(%s,%s) (%.2f, %.2f deg): f1+f2-D = %.5f, exact m* = %.6f "
              "(m* > 0: no disjoint same-cell pair at these orientations)" % (
                  k, r, t1, t2, deg(t1), deg(t2), float(f1 + f2 - D), float(res[0][0])))
    print("DONE %d checks, %d FAIL" % (N, FAIL))
