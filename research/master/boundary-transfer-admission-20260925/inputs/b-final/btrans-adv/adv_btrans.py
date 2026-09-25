"""btrans-adv: independent exact checks (stdlib, Fractions, explicit raises; never run with -O).

Usage: python adv_btrans.py OUT.json
Written by adversary btrans-adv without reading btrans_controls.py.
"""
import json
import sys
from fractions import Fraction as Fr


def fail(msg):
    raise RuntimeError("CHECK FAILED: " + msg)


def req(cond, msg):
    if not cond:
        fail(msg)


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def area(poly):
    s = Fr(0)
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return s / 2


def clip(poly, a, b, c):
    """Keep {a x + b y <= c} (Sutherland-Hodgman, exact)."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        vp = a * p[0] + b * p[1] - c
        vq = a * q[0] + b * q[1] - c
        if vp <= 0:
            out.append(p)
        if (vp < 0 < vq) or (vq < 0 < vp):
            t = vp / (vp - vq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def clip_convex(poly, conv):
    """Intersect poly with convex CCW polygon conv."""
    for i in range(len(conv)):
        p, q = conv[i], conv[(i + 1) % len(conv)]
        # inside = left of p->q : cross(p,q,z) >= 0  <=>  a x + b y <= c
        a = q[1] - p[1]
        b = -(q[0] - p[0])
        c = a * p[0] + b * p[1]
        poly = clip(poly, a, b, c)
        if not poly:
            return []
    return poly


def square(c, rot):
    cs, sn = rot
    req(cs * cs + sn * sn == 1, "rotation not unit")
    u = (cs / 2, sn / 2)
    v = (-sn / 2, cs / 2)
    return [(c[0] + s * u[0] + t * v[0], c[1] + s * u[1] + t * v[1])
            for (s, t) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def hull(pts):
    pts = sorted(set(pts))
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def on_seg(p, a, b):
    return cross(a, b, p) == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) \
        and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def cot_at(v, a, b):
    """cot of the angle at v in triangle (v,a,b)."""
    dx1, dy1 = a[0] - v[0], a[1] - v[1]
    dx2, dy2 = b[0] - v[0], b[1] - v[1]
    cr = abs(dx1 * dy2 - dy1 * dx2)
    req(cr != 0, "degenerate triangle")
    return (dx1 * dx2 + dy1 * dy2) / cr


def sq(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def pos(x):
    return x if x > 0 else Fr(0)


def rat_sqrt(x):
    import math
    n, d = x.numerator, x.denominator
    rn, rd = math.isqrt(n), math.isqrt(d)
    req(rn * rn == n and rd * rd == d, "non-rational length %s" % x)
    return Fr(rn, rd)


def analyse(name, L, cents, rots, tris, support, s2prime):
    """Exact audit of one configuration.
    cents: list of centres; rots: list of (cos,sin); tris: index triples;
    support: dict boundary index -> (i,j) hull edge whose line is used as supporting line;
    s2prime: list of (i,j,apex) edges claimed in S'."""
    n = len(cents)
    L = Fr(L)
    sqs = [square(cents[i], rots[i]) for i in range(n)]
    # containment and legality
    for i, Q in enumerate(sqs):
        for (x, y) in Q:
            req(0 <= x <= L and 0 <= y <= L, "%s: square %d not in container" % (name, i))
    for i in range(n):
        for j in range(i + 1, n):
            inter = clip_convex(sqs[i], sqs[j])
            req(not inter or area(inter) == 0, "%s: squares %d,%d overlap" % (name, i, j))
    Cpoly = rect(Fr(1, 2), Fr(1, 2), L - Fr(1, 2), L - Fr(1, 2))
    Kpoly = hull(cents)
    Karea = area(Kpoly)
    req(Karea > 0, "collinear")
    bidx = [i for i in range(n)
            if any(on_seg(cents[i], Kpoly[k], Kpoly[(k + 1) % len(Kpoly)]) for k in range(len(Kpoly)))]
    b = len(bidx)
    # triangulation checks
    tri_area = Fr(0)
    edges = {}
    for t in tris:
        A, B_, C_ = (cents[k] for k in t)
        ar = cross(A, B_, C_) / 2
        req(ar > 0, "%s: triangle %s not CCW/nondegenerate" % (name, t))
        tri_area += ar
        for k in range(n):
            if k in t:
                continue
            p = cents[k]
            inside = cross(A, B_, p) >= 0 and cross(B_, C_, p) >= 0 and cross(C_, A, p) >= 0
            req(not inside, "%s: point %d in closed triangle %s" % (name, k, t))
        for (u, v, w) in ((t[0], t[1], t[2]), (t[1], t[2], t[0]), (t[2], t[0], t[1])):
            key = (min(u, v), max(u, v))
            edges.setdefault(key, []).append(w)
    req(tri_area == Karea, "%s: triangles do not tile K" % name)
    req(len(tris) == 2 * n - b - 2, "%s: Euler count" % name)
    bedges = [e for e, w in edges.items() if len(w) == 1]
    for e, w in edges.items():
        req(len(w) in (1, 2), "edge multiplicity")
    for (i, j) in bedges:
        req(i in bidx and j in bidx, "boundary edge off hull")
    # q(T), E, I, B
    def p_term(i, j, w):
        c = sq(cents[i], cents[j])
        return pos(c - 2) / 4 * cot_at(cents[w], cents[i], cents[j])
    E = Fr(0)
    ET = {}
    for t in tris:
        A, B_, C_ = (cents[k] for k in t)
        D = cross(A, B_, C_) / 2
        q = D - p_term(t[0], t[1], t[2]) - p_term(t[1], t[2], t[0]) - p_term(t[2], t[0], t[1])
        req(q >= Fr(1, 2), "%s: q(T)<1/2 contradicts prop:localq" % name)
        ET[tuple(t)] = q - Fr(1, 2)
        E += q - Fr(1, 2)
    I = Fr(0)
    Bsum = Fr(0)
    Be = {}
    for (i, j), w in edges.items():
        c = sq(cents[i], cents[j])
        if len(w) == 2:
            cs = cot_at(cents[w[0]], cents[i], cents[j]) + cot_at(cents[w[1]], cents[i], cents[j])
            req(cs >= 0, "%s: Delaunay angle condition fails on %s" % (name, (i, j)))
            I += pos(c - 2) / 4 * cs
        else:
            Be[(i, j)] = p_term(i, j, w[0])
            if 2 < c < 4:
                ct = cot_at(cents[w[0]], cents[i], cents[j])
                req(ct >= 0 or ct * ct * c * (4 - c) <= (c - 2) ** 2, "%s: penalty proposition fails" % name)
            Bsum += Be[(i, j)]
    req(Karea == n - Fr(b, 2) - 1 + E + I + Bsum, "%s: transfer identity fails" % name)
    # wall-frame pieces, per boundary centre, exact areas
    f = {}
    for i in range(n):
        f[i] = 1 - area(clip_convex(sqs[i], Cpoly))
    Kccw = Kpoly  # monotone chain returns CCW
    halves = {}
    outside = {}
    for i in bidx:
        a_, c_ = support[i]
        P0, P1 = cents[a_], cents[c_]
        req(on_seg(cents[i], P0, P1) or cents[i] in (P0, P1), "support line not through centre")
        # half-plane H containing K: left of P0->P1 (check all centres)
        side = [cross(P0, P1, p) for p in cents]
        if all(s >= 0 for s in side):
            a, bb = -(P1[1] - P0[1]), (P1[0] - P0[0])
        elif all(s <= 0 for s in side):
            a, bb = (P1[1] - P0[1]), -(P1[0] - P0[0])
        else:
            fail("not a supporting line")
        cc = a * cents[i][0] + bb * cents[i][1]
        # complement of H = {a x + b y <= cc} with the sign chosen so K is on the other side
        half = clip(sqs[i], a, bb, cc)
        halfC = clip_convex(half, Cpoly)
        req(area(half) == Fr(1, 2), "%s: half-square area != 1/2 for %d" % (name, i))
        req(area(halfC) >= pos(Fr(1, 2) - f[i]), "%s: clipped half-square bound fails %d" % (name, i))
        halves[i] = area(halfC)
        outside[i] = area(clip_convex(sqs[i], Cpoly)) - area(clip_convex(sqs[i], Kccw))
        req(outside[i] >= halves[i], "monotonicity")
    CminusK = (L - 1) ** 2 - Karea
    req(CminusK >= sum(outside.values()), "%s: |C\\K| < sum of outside pieces" % name)
    wall_rhs = (L - 1) ** 2 + 1 + sum(min(Fr(1, 2), f[i]) for i in bidx) - I - Bsum
    req(n <= wall_rhs, "%s: wall-frame inequality fails" % name)
    res = {"n": n, "b": b, "L": str(L), "K": str(Karea), "E": str(E), "I": str(I), "B": str(Bsum),
           "f": {str(i): str(f[i]) for i in range(n)},
           "halfC": {str(i): str(halves[i]) for i in bidx},
           "CminusK": str(CminusK), "sum_outside": str(sum(outside.values())),
           "sum_half_bound": str(sum(pos(Fr(1, 2) - f[i]) for i in bidx)),
           "wall_rhs": str(wall_rhs)}
    # S and S2-i
    S = []
    for (i, j), w in edges.items():
        if len(w) != 1:
            continue
        k = w[0]
        if sq(cents[i], cents[j]) > 2 and sq(cents[i], cents[k]) <= 2 and sq(cents[j], cents[k]) <= 2:
            S.append((i, j, k))
    s2 = {}
    sumS = Fr(0)
    for (i, j, k) in S:
        t = [tt for tt in tris if set(tt) == {i, j, k}][0]
        D = abs(cross(cents[i], cents[j], cents[k])) / 2
        req(ET[tuple(t)] + Be[(i, j)] == D - Fr(1, 2), "%s: S2-i identity fails" % name)
        sumS += Fr(1, 2) - D
        s2[str((i, j))] = {"apex": k, "B_e": str(Be[(i, j)]), "E_T": str(ET[tuple(t)]), "Delta": str(D)}
    rhs_s2i = (L - 1) ** 2 + 1 + sum(min(Fr(1, 2), f[i]) for i in bidx) - I \
        - sum(v for e, v in Be.items() if e not in [(s[0], s[1]) for s in S]) + sumS
    req(n <= rhs_s2i, "S2-i form fails")
    # S2-ii
    extra = Fr(0)
    apexes = []
    for (i, j, k) in s2prime:
        req((i, j, k) in S, "%s: claimed S' edge not in S" % name)
        req(k not in bidx, "apex on boundary")
        req(k not in apexes, "apex repeated")
        apexes.append(k)
        A, B_ = cents[i], cents[j]
        ell = rat_sqrt(sq(A, B_))
        D = abs(cross(A, B_, cents[k])) / 2
        h = 2 * D / ell
        tx, ty = (B_[0] - A[0]) / ell, (B_[1] - A[1]) / ell
        cs, sn = rots[k]
        m = 1 / max(abs(tx * cs + ty * sn), abs(-tx * sn + ty * cs))
        # half-plane H_e containing K; complement side
        side = cross(A, B_, cents[k])
        if side > 0:
            a, bb = -(B_[1] - A[1]), (B_[0] - A[0])
        else:
            a, bb = (B_[1] - A[1]), -(B_[0] - A[0])
        cline = a * A[0] + bb * A[1]
        cq = a * cents[k][0] + bb * cents[k][1]
        beyond = clip(sqs[k], a, bb, cline)
        outer_half = clip(sqs[k], a, bb, cq)
        req(area(outer_half) == Fr(1, 2), "apex bisection")
        strip = area(outer_half) - area(beyond)
        req(strip <= m * h, "%s: Fubini strip bound fails" % name)
        beyondC = area(clip_convex(beyond, Cpoly))
        req(beyondC >= pos(Fr(1, 2) - m * h - f[k]), "%s: apex clipped bound fails" % name)
        net = (Fr(1, 2) - D) - pos(Fr(1, 2) - m * h - f[k])
        req(net == min(Fr(1, 2) - D, f[k] + h * (m - ell / 2)), "net formula")
        extra += pos(Fr(1, 2) - m * h - f[k])
        out_k = area(clip_convex(sqs[k], Cpoly)) - area(clip_convex(sqs[k], Kccw))
        req(out_k >= beyondC, "apex outside piece")
        outside[k] = out_k
        s2[str((i, j))].update({"ell": str(ell), "h": str(h), "m": str(m), "f_q": str(f[k]),
                               "strip": str(strip), "beyondC": str(beyondC), "net": str(net),
                               "one_half_minus_Delta": str(Fr(1, 2) - D)})
    req(CminusK >= sum(outside.values()), "%s: |C\\K| < boundary + apex pieces" % name)
    rhs_s2ii = rhs_s2i - extra
    req(n <= rhs_s2ii, "%s: S2-ii fails" % name)
    res.update({"S": s2, "rhs_s2i": str(rhs_s2i), "rhs_s2ii": str(rhs_s2ii)})
    return res


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: adv_btrans.py OUT.json")
    ax = (Fr(1), Fr(0))
    rt = (Fr(4, 5), Fr(3, 5))
    h = Fr(1, 2)
    out = {}
    # R1: collinear boundary centres, rotated middle square, B != 0, partial wall loss
    cents = [(Fr(1), Fr(1)), (Fr(5, 2), Fr(1)), (Fr(4), Fr(1)), (Fr(5, 2), Fr(3))]
    out["R1_collinear_rotated"] = analyse(
        "R1", Fr(9, 2), cents, [ax, rt, ax, ax], [(0, 1, 3), (1, 2, 3)],
        {0: (0, 2), 1: (0, 2), 2: (0, 2), 3: (0, 3)}, [])
    # C2 replay (btrans): flush wall row, interior apex, c = 4
    cents = [(h, h), (Fr(5, 2), h), (Fr(3, 2), Fr(5, 2)), (Fr(3, 2), Fr(3, 4))]
    out["C2_replay"] = analyse("C2", 3, cents, [ax] * 4, [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
                               {0: (0, 1), 1: (0, 1), 2: (2, 0)}, [(0, 1, 3)])
    # C3 replay: C2 translated by (1,1) in L = 5
    cents3 = [(x + 1, y + 1) for (x, y) in cents]
    out["C3_replay"] = analyse("C3", 5, cents3, [ax] * 4, [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
                               {0: (0, 1), 1: (0, 1), 2: (2, 0)}, [(0, 1, 3)])
    s = out["C3_replay"]["S"]["(0, 1)"]
    req(Fr(s["one_half_minus_Delta"]) > min(h, Fr(s["f_q"])), "C3 is not a counterexample to P*")
    # R2: rotated apex (m = 5/4), gap l = 5/2 = 2m, apex square crosses the wall strip
    cents = [(h, h), (Fr(3), h), (Fr(7, 4), Fr(3)), (Fr(7, 4), Fr(3, 4))]
    out["R2_rotated_apex"] = analyse("R2", Fr(7, 2), cents, [ax, ax, ax, rt],
                                     [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
                                     {0: (0, 1), 1: (0, 1), 2: (2, 0)}, [(0, 1, 3)])
    # R3: R2 translated by (1,1) in L = 9/2: rotated apex off the wall, apex term active
    cents = [(x + 1, y + 1) for (x, y) in cents]
    out["R3_rotated_apex_offwall"] = analyse("R3", Fr(9, 2), cents, [ax, ax, ax, rt],
                                             [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
                                             {0: (0, 1), 1: (0, 1), 2: (2, 0)}, [(0, 1, 3)])
    req(Fr(out["R3_rotated_apex_offwall"]["rhs_s2ii"]) < Fr(out["R3_rotated_apex_offwall"]["rhs_s2i"]),
        "R3 apex term inactive")
    # C4 family: legal, B_e = (d^2-1)/(4d)
    fam = []
    for d in (Fr(1, 2), Fr(1, 10), Fr(1, 1000)):
        cents = [(Fr(1, 2), Fr(1, 2)), (Fr(3, 2), Fr(1, 2) + d), (Fr(5, 2), Fr(1, 2))]
        r = analyse("C4_%s" % d, 3 + d, cents, [ax] * 3, [(0, 2, 1)], {0: (0, 2), 1: (1, 2), 2: (0, 2)}, [])
        req(Fr(r["B"]) == (d * d - 1) / (4 * d), "C4 closed form")
        fam.append([str(d), r["B"]])
    out["C4_family_B_total"] = fam
    with open(sys.argv[1], "w", newline="\n") as fh:
        json.dump(out, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("all checks passed")


if __name__ == "__main__":
    main()
