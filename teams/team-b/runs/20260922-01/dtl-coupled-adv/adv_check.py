"""Independent exact checker for the R_perp / R4 witnesses of TEAM-B-R01-DTLC.

Written by the adversary `dtl-coupled-adv`; does NOT import the producer's code.
Python 3.12 stdlib only, all certified arithmetic in fractions.Fraction.
Do not run with python -O (assertions are part of the certificate).

Usage:
    python adv_check.py WITNESS.json [--anchored] [--signs]

What is checked (continuum argument in AUDIT.md, Layer 1):
  (R1) containment of every square in [0,L]^2 (vertex test, exact);
  (R2) for each integer normal n in {(1,0),(0,1),(1,1),(1,-1)} and EVERY real t,
       sum_i chi_i(t) <= S(t), where chi_i is the length of line{<p,n>=t} cap int Q_i
       and S the length of line cap int [0,L]^2.  All lengths are measured as
       extents of the parameter u=<p,d>, d=(-n2,n1); the common factor 1/|n| cancels.
       Evaluated as one-sided limits at every breakpoint (vertex projections of all
       squares and of the container), which suffices by the argument in AUDIT.md;
  (R3) octagons O_i = Q_i cap mirror(Q_i) (mirror in the horizontal line through the
       centre; equivalently the square of tilt -theta) have pairwise interior-disjoint
       interiors: exact Sutherland-Hodgman clip, intersection area must be 0;
  (R4, --anchored) on every line of the four directions, the squares whose octagon
       interior meets the line admit closed intervals with pairwise disjoint
       interiors, inside the closed container section, of length = square chord,
       each containing its closed octagon chord.  Exact greedy test at one-sided
       limits of every breakpoint interval (breakpoints include octagon vertices);
  (--signs) for each of the 2^k sign patterns of the tilted squares (theta -> -theta),
       an exact point strictly inside two squares (so no sign variant is a packing).
"""
import sys, json, itertools
from fractions import Fraction as F

HALF = F(1, 2)
NORMALS = [(1, 0), (0, 1), (1, 1), (1, -1)]


def square_vertices(x, y, c, s):
    # CCW: R(u,v) = (c*u - s*v, s*u + c*v); c^2+s^2 = 1 checked by caller
    out = []
    for (u, v) in [(HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF)]:
        out.append((x + c * u - s * v, y + s * u + c * v))
    return out


def area2(poly):
    a = F(0)
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        a += x1 * y2 - x2 * y1
    return a


def clip(subject, clipper):
    """Sutherland-Hodgman: subject cap clipper (clipper convex, CCW). Closed sets."""
    out = list(subject)
    m = len(clipper)
    for k in range(m):
        ax, ay = clipper[k]
        bx, by = clipper[(k + 1) % m]
        inp = out
        out = []
        if not inp:
            break

        def side(p):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        n = len(inp)
        for j in range(n):
            P = inp[j]
            Qp = inp[(j + 1) % n]
            sp, sq = side(P), side(Qp)
            if sp >= 0:
                out.append(P)
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                lam = sp / (sp - sq)
                out.append((P[0] + lam * (Qp[0] - P[0]), P[1] + lam * (Qp[1] - P[1])))
    return out


def ccw(poly):
    return poly if area2(poly) > 0 else list(reversed(poly))


def closed_chord(poly, n, t):
    """Return (umin, umax) of line {<p,n>=t} cap poly (closed convex polygon), or None."""
    d = (-n[1], n[0])
    us = []
    m = len(poly)
    for k in range(m):
        P = poly[k]
        Qp = poly[(k + 1) % m]
        gP = P[0] * n[0] + P[1] * n[1]
        gQ = Qp[0] * n[0] + Qp[1] * n[1]
        uP = P[0] * d[0] + P[1] * d[1]
        uQ = Qp[0] * d[0] + Qp[1] * d[1]
        if gP == t:
            us.append(uP)
        if (gP - t) * (gQ - t) < 0:
            us.append(uP + (t - gP) / (gQ - gP) * (uQ - uP))
    if not us:
        return None
    return (min(us), max(us))


def support(poly, n):
    g = [P[0] * n[0] + P[1] * n[1] for P in poly]
    return (min(g), max(g))


def load(path):
    W = json.load(open(path))
    L = F(W["L"])
    sq = []
    for q in W["squares"]:
        x, y, c, s = F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])
        assert c * c + s * s == 1, "cos^2+sin^2 != 1"
        sq.append((x, y, c, s))
    return L, sq


def geometry(L, sq):
    B = [(F(0), F(0)), (L, F(0)), (L, L), (F(0), L)]
    SQ = [ccw(square_vertices(x, y, c, s)) for (x, y, c, s) in sq]
    MIR = [ccw(square_vertices(x, y, c, -s)) for (x, y, c, s) in sq]
    OCT = [ccw(clip(SQ[i], MIR[i])) for i in range(len(sq))]
    return B, SQ, OCT


def check_R1(L, SQ):
    worst = None
    for P in SQ:
        for (vx, vy) in P:
            m = min(vx, vy, L - vx, L - vy)
            worst = m if worst is None or m < worst else worst
    return worst >= 0, worst


def one_sided_intervals(polys, B, n):
    bps = set()
    for P in polys + [B]:
        for V in P:
            bps.add(V[0] * n[0] + V[1] * n[1])
    bps = sorted(bps)
    return list(zip(bps[:-1], bps[1:]))


def check_R2(L, B, SQ):
    worst = None
    where = None
    for n in NORMALS:
        sups = [support(P, n) for P in SQ]
        bsup = support(B, n)
        for (a, b) in one_sided_intervals(SQ, B, n):
            if not (bsup[0] <= a and b <= bsup[1]):
                # outside the container support: every square is contained in B,
                # so no square is active either
                assert all(not (s0 <= a and b <= s1) for (s0, s1) in sups)
                continue
            for t in (a, b):  # right limit at a, left limit at b
                tot = F(0)
                for i, P in enumerate(SQ):
                    s0, s1 = sups[i]
                    if s0 <= a and b <= s1:
                        ch = closed_chord(P, n, t)
                        tot += ch[1] - ch[0]
                cb = closed_chord(B, n, t)
                g = tot - (cb[1] - cb[0])
                if worst is None or g > worst:
                    worst, where = g, (n, t)
    return worst <= 0, worst, where


def greedy_ok(items, s0, s1):
    """items: list of (alpha, beta, ell) sorted by anchor; returns min slack."""
    slack = None
    cur = s0

    def upd(v):
        nonlocal slack
        slack = v if slack is None or v < slack else slack
    for (al, be, ell) in items:
        upd(ell - (be - al))
        x = max(cur, be - ell)
        upd(al - x)
        cur = x + ell
    upd(s1 - cur)
    return slack


def check_R4(L, B, SQ, OCT):
    worst = None
    where = None
    for n in NORMALS:
        osup = [support(P, n) for P in OCT]
        bsup = support(B, n)
        for (a, b) in one_sided_intervals(SQ + OCT, B, n):
            act = [i for i in range(len(SQ)) if osup[i][0] <= a and b <= osup[i][1]]
            if not act:
                continue
            assert bsup[0] <= a and b <= bsup[1]
            mid = (a + b) / 2
            order = sorted(act, key=lambda i: closed_chord(OCT[i], n, mid)[0])
            # anchors of consecutive items must not overlap at the midpoint
            for i, j in zip(order, order[1:]):
                assert closed_chord(OCT[i], n, mid)[1] <= closed_chord(OCT[j], n, mid)[0]
            for t in (a, b):
                items = []
                for i in order:
                    al, be = closed_chord(OCT[i], n, t)
                    sa, sb = closed_chord(SQ[i], n, t)
                    items.append((al, be, sb - sa))
                cb = closed_chord(B, n, t)
                sl = greedy_ok(items, cb[0], cb[1])
                if worst is None or sl < worst:
                    worst, where = sl, (n, t)
    return worst >= 0, worst, where


def check_R3(OCT):
    bad = []
    for i in range(len(OCT)):
        for j in range(i + 1, len(OCT)):
            I = clip(OCT[i], OCT[j])
            if len(I) >= 3 and area2(I) != 0:
                bad.append((i, j, area2(I) / 2))
    return not bad, bad


def strictly_inside(p, x, y, c, s):
    dx, dy = p[0] - x, p[1] - y
    return abs(c * dx + s * dy) < HALF and abs(-s * dx + c * dy) < HALF


def overlap_point(sq, i, j):
    Pi = ccw(square_vertices(*sq[i]))
    Pj = ccw(square_vertices(*sq[j]))
    I = clip(Pi, Pj)
    if len(I) < 3 or area2(I) == 0:
        return None
    p = (sum(v[0] for v in I) / len(I), sum(v[1] for v in I) / len(I))
    assert strictly_inside(p, *sq[i]) and strictly_inside(p, *sq[j])
    return p


def check_signs(sq):
    tilted = [i for i, q in enumerate(sq) if q[3] != 0 and q[2] != 0]
    res = []
    for mask in itertools.product([1, -1], repeat=len(tilted)):
        v = list(sq)
        for sgn, i in zip(mask, tilted):
            x, y, c, s = sq[i]
            v[i] = (x, y, c, sgn * s)
        found = None
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                p = overlap_point(v, i, j)
                if p is not None:
                    found = (i, j, p)
                    break
            if found:
                break
        res.append((mask, found))
    return all(f is not None for _, f in res), res


def main():
    path = sys.argv[1]
    L, sq = load(path)
    B, SQ, OCT = geometry(L, sq)
    print("L =", L, "=", float(L))
    for i, P in enumerate(OCT):
        k = len(set(P))
        fold0 = sq[i][3] == 0 or sq[i][2] == 0
        assert (k == 4) if fold0 or sq[i][2] == sq[i][3] else (k == 8), (i, k)
    ok1, w1 = check_R1(L, SQ)
    print("R1 containment:", ok1, " min wall clearance =", float(w1))
    ok2, w2, wh2 = check_R2(L, B, SQ)
    print("R2 line budgets (continuum, 4 directions):", ok2, " max(sum chi - S) in u-units =", float(w2), "at", wh2[0], float(wh2[1]))
    ok3, bad = check_R3(OCT)
    print("R3 octagon interiors pairwise disjoint:", ok3, bad[:3])
    ok = ok1 and ok2 and ok3
    if "--anchored" in sys.argv:
        ok4, w4, wh4 = check_R4(L, B, SQ, OCT)
        print("R4 anchoring:", ok4, " min slack (u-units) =", float(w4), " /|n| =", float(w4) / (1 if wh4[0][0] * wh4[0][1] == 0 else 2 ** 0.5), "at n =", wh4[0], "t =", float(wh4[1]))
        ok = ok and ok4
    if "--signs" in sys.argv:
        oks, res = check_signs(sq)
        pairs = sorted(set((f[0], f[1]) for _, f in res))
        print("sign variants:", len(res), " every variant has an exact common interior point:", oks, " pairs used:", pairs)
        ok = ok and oks
    print("ADV VERDICT:", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
