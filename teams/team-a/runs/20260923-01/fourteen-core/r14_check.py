"""Exact checker for configurations of the relaxation R14 (FOURTEEN.tex, sec. 6).

R14 with constant missing multisets K = {k1,k2} (columns) and
Lambda = {l1,l2} (rows): three closed unit squares T_1..T_3 (rational
centre, rational unit frame (c, sn) with c^2 + sn^2 = 1) such that
 (R0) T_i in [0,V]^2, pairwise disjoint interiors; tilts > 1/64 rad, and
      max tilt > 8.03 deg (certified via sin(tilt) = min(|c|,|sn|));
 (R1) for every x in an open column band C_k: n = 4 - mult_K(k); every open
      vertical chord of every T_i on the line x lies in one window
      [j, j + V - n] (j = 0..n), and the chord lengths sum to <= V - n;
 (R2) the same for horizontal lines y in C_l with Lambda;
 (R3) hole certificates: for every (a,b) in I^2 the set of cells (k,l) with
      (a + k s, b + l s) in int T_1 u int T_2 u int T_3 is contained in a
      pair of cells whose column multiset is K and row multiset is Lambda.
These are necessary conditions (proved in FOURTEEN.tex) for a C14 packing
whose missing multisets are constant; R14 is a RELAXATION (the fourteen
near-axis squares are replaced by these consequences).

The continuum conditions (R1),(R2) are checked on every linear piece of
the chord-endpoint functions over the CLOSED band (sufficient), (R3) by
exact convex clipping.  All arithmetic is Fraction.

Usage:  /opt/homebrew/bin/python3 r14_check.py WITNESS.json
Prints R14_CHECK PASS on success, otherwise the first failing condition.
"""
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c14common import V, S, D_, rad_bounds_deg, sin_hi  # noqa: E402

BANDS = [(k * S + D_, (k + 1) * S) for k in range(4)]


class Sq:
    def __init__(self, cx, cy, c, sn):
        assert c * c + sn * sn == 1, "frame not unit"
        self.cx, self.cy, self.c, self.sn = cx, cy, c, sn
        self.u = (c, sn)
        self.v = (-sn, c)
        h = F(1, 2)
        self.V = [(cx + a * h * c + b * h * (-sn), cy + a * h * sn + b * h * c) for a, b in
                  ((1, 1), (-1, 1), (-1, -1), (1, -1))]

    def transposed(self):
        """mirror in the diagonal x<->y (maps the square to a square)."""
        # frame (c, sn) -> reflected frame; the set {(y,x)} is the square with centre (cy,cx)
        # and edge directions (sn, c), (c, -sn) : use u' = (sn, c) -> write as (c', sn') with c'=sn, sn'=c
        t = Sq.__new__(Sq)
        t.cx, t.cy = self.cy, self.cx
        t.c, t.sn = self.sn, self.c
        t.u = (self.u[1], self.u[0])
        t.v = (self.v[1], self.v[0])
        t.V = [(y, x) for x, y in self.V]
        return t

    def chord(self, X):
        """closed chord [lo,hi] of the square on the vertical line x = X (None if the
        open chord is empty)."""
        lo, hi = None, None
        for n in (self.u, self.v):
            r = n[0] * (X - self.cx)
            b = n[1]
            if b == 0:
                if abs(r) >= F(1, 2):
                    return None
                continue
            y1 = self.cy + (F(-1, 2) - r) / b
            y2 = self.cy + (F(1, 2) - r) / b
            a1, a2 = min(y1, y2), max(y1, y2)
            lo = a1 if lo is None else max(lo, a1)
            hi = a2 if hi is None else min(hi, a2)
        if lo is None or hi <= lo:
            return None
        return (lo, hi)


def tilt_ok(T):
    ac, asn = abs(T.c), abs(T.sn)
    lo, hi = min(ac, asn), max(ac, asn)
    return lo / hi > F(1, 63)   # tan(tilt) > 1/63 > tan(1/64)


def tilt_gt_803(T):
    ac, asn = abs(T.c), abs(T.sn)
    _, thi = rad_bounds_deg(F(803, 100))
    return min(ac, asn) > sin_hi(thi)   # sin(tilt) > sin(8.03 deg)


def proj(poly, n):
    vals = [n[0] * x + n[1] * y for x, y in poly]
    return min(vals), max(vals)


def interiors_disjoint(A, B):
    for T in (A, B):
        for n in (T.u, T.v):
            a0, a1 = proj(A.V, n)
            b0, b1 = proj(B.V, n)
            if a1 <= b0 or b1 <= a0:
                return True
    return False


def cover_ok(pieces, lo_f, hi_f, width, nwin):
    """On [0,1] (parameter t) with lo(t), hi(t) linear, check that for every t
    some j in 0..nwin has lo(t) >= j and hi(t) <= j + width."""
    (l0, l1), (h0, h1) = lo_f, hi_f
    ivs = []
    for j in range(nwin + 1):
        # lo(t) = l0 + (l1-l0) t >= j ; hi(t) = h0 + (h1-h0) t <= j + width
        a, b = F(0), F(1)
        for (c0, c1, bound, sense) in ((l0, l1, F(j), ">="), (h0, h1, F(j) + width, "<=")):
            slope = c1 - c0
            if sense == ">=":
                # c0 + slope t >= bound
                if slope == 0:
                    if c0 < bound:
                        a, b = F(1), F(0)
                elif slope > 0:
                    a = max(a, (bound - c0) / slope)
                else:
                    b = min(b, (bound - c0) / slope)
            else:
                if slope == 0:
                    if c0 > bound:
                        a, b = F(1), F(0)
                elif slope > 0:
                    b = min(b, (bound - c0) / slope)
                else:
                    a = max(a, (bound - c0) / slope)
        if a <= b:
            ivs.append((a, b))
    ivs.sort()
    reach = None
    for a, b in ivs:
        if reach is not None and reach >= 1:
            return True
        if reach is None:
            if a > 0:
                return False
            reach = b
        else:
            if a > reach:
                return False
            reach = max(reach, b)
    return reach is not None and reach >= 1


def check_lines(Ts, M, label):
    """(R1) for vertical lines (Ts given in the orientation where lines are x = const)."""
    for k, (x0, x1) in enumerate(BANDS):
        n = 4 - M.count(k)
        width = V - n
        bps = {x0, x1}
        for T in Ts:
            for (vx, _) in T.V:
                if x0 < vx < x1:
                    bps.add(vx)
        bps = sorted(bps)
        for p, q in zip(bps, bps[1:]):
            mid = (p + q) / 2
            tot_p, tot_q = F(0), F(0)
            for T in Ts:
                if T.chord(mid) is None:
                    continue
                cp, cq = T.chord(p), T.chord(q)
                # endpoints may be vertices where the chord degenerates to a point
                if cp is None:
                    ys = [y for (x, y) in T.V if x == p]
                    cp = (min(ys), max(ys)) if ys else None
                if cq is None:
                    ys = [y for (x, y) in T.V if x == q]
                    cq = (min(ys), max(ys)) if ys else None
                if cp is None or cq is None:
                    return "%s: chord evaluation failed at band %d piece [%s,%s]" % (label, k, p, q)
                tot_p += cp[1] - cp[0]
                tot_q += cq[1] - cq[0]
                if not cover_ok(None, (cp[0], cq[0]), (cp[1], cq[1]), width, n):
                    return "%s: window violated, band %d piece [%s,%s], n=%d" % (label, k, float(p), float(q), n)
            if tot_p > width or tot_q > width:
                return "%s: budget violated, band %d piece [%s,%s]: %s %s > %s" % (
                    label, k, float(p), float(q), float(tot_p), float(tot_q), float(width))
    return None


def clip(poly, x0, x1, y0, y1):
    def clip_edge(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            P, Q = pts[i - 1], pts[i]
            ip, iq = inside(P), inside(Q)
            if iq:
                if not ip:
                    out.append(inter(P, Q))
                out.append(Q)
            elif ip:
                out.append(inter(P, Q))
        return out

    def ix(xc):
        return lambda P, Q: (xc, P[1] + (Q[1] - P[1]) * (xc - P[0]) / (Q[0] - P[0]))

    def iy(yc):
        return lambda P, Q: (P[0] + (Q[0] - P[0]) * (yc - P[1]) / (Q[1] - P[1]), yc)

    pts = list(poly)
    for inside, inter in ((lambda P: P[0] >= x0, ix(x0)), (lambda P: P[0] <= x1, ix(x1)),
                          (lambda P: P[1] >= y0, iy(y0)), (lambda P: P[1] <= y1, iy(y1))):
        pts = clip_edge(pts, inside, inter)
        if not pts:
            return []
    return pts


def area(pts):
    if len(pts) < 3:
        return F(0)
    a = F(0)
    for i in range(len(pts)):
        x1, y1 = pts[i - 1]
        x2, y2 = pts[i]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def poly_inter_area(P, Q):
    """area of intersection of two convex polygons (clip P by each half-plane of Q)."""
    # orient Q counter-clockwise
    def signed(pts):
        a = F(0)
        for i in range(len(pts)):
            x1, y1 = pts[i - 1]
            x2, y2 = pts[i]
            a += x1 * y2 - x2 * y1
        return a
    if signed(Q) < 0:
        Q = Q[::-1]
    pts = list(P)
    for i in range(len(Q)):
        A, B = Q[i - 1], Q[i]
        def side(p, A=A, B=B):
            return (B[0] - A[0]) * (p[1] - A[1]) - (B[1] - A[1]) * (p[0] - A[0])
        out = []
        for j in range(len(pts)):
            Pp, Qq = pts[j - 1], pts[j]
            sp, sq = side(Pp), side(Qq)
            if sq >= 0:
                if sp < 0:
                    t = sp / (sp - sq)
                    out.append((Pp[0] + t * (Qq[0] - Pp[0]), Pp[1] + t * (Qq[1] - Pp[1])))
                out.append(Qq)
            elif sp >= 0:
                t = sp / (sp - sq)
                out.append((Pp[0] + t * (Qq[0] - Pp[0]), Pp[1] + t * (Qq[1] - Pp[1])))
        pts = out
        if not pts:
            return F(0)
    return area(pts)


def valid_pairs(K, L):
    k1, k2 = K
    l1, l2 = L
    res = []
    for (a, b) in (((k1, l1), (k2, l2)), ((k1, l2), (k2, l1))):
        if a != b and sorted([a[0], b[0]]) == sorted(K) and sorted([a[1], b[1]]) == sorted(L):
            res.append(frozenset([a, b]))
    return res


def check_holes(Ts, K, L):
    regions = {}
    for k in range(4):
        for l in range(4):
            x0, x1 = BANDS[k]
            y0, y1 = BANDS[l]
            polys = []
            for T in Ts:
                P = clip(T.V, x0, x1, y0, y1)
                if area(P) > 0:
                    polys.append([(x - k * S, y - l * S) for x, y in P])
            if polys:
                regions[(k, l)] = polys
    pairs = valid_pairs(K, L)
    allowed = set().union(*pairs) if pairs else set()
    for c in regions:
        if c not in allowed:
            return "hole certificate: cell %s certified but not in any valid hole pair" % (c,), regions
    cells = sorted(regions)
    for i in range(len(cells)):
        for j in range(i + 1, len(cells)):
            c, cc = cells[i], cells[j]
            if frozenset([c, cc]) in pairs:
                continue
            for P in regions[c]:
                for Q in regions[cc]:
                    if poly_inter_area(P, Q) > 0:
                        return "hole certificate: cells %s and %s certified at common phases" % (c, cc), regions
    return None, regions


def main(path):
    W = json.load(open(path))
    K = tuple(W["K"])
    L = tuple(W["Lambda"])
    Ts = [Sq(F(t["cx"]), F(t["cy"]), F(t["c"]), F(t["sn"])) for t in W["squares"]]
    assert len(Ts) == 3
    for T in Ts:
        for x, y in T.V:
            if not (0 <= x <= V and 0 <= y <= V):
                print("container violated")
                return False
    for i in range(3):
        for j in range(i + 1, 3):
            if not interiors_disjoint(Ts[i], Ts[j]):
                print("squares %d,%d overlap" % (i, j))
                return False
    if not all(tilt_ok(T) for T in Ts):
        print("some tilt <= 1/64")
        return False
    if not any(tilt_gt_803(T) for T in Ts):
        print("no tilt > 8.03 deg")
        return False
    e = check_lines(Ts, K, "columns")
    if e:
        print(e)
        return False
    e = check_lines([T.transposed() for T in Ts], L, "rows")
    if e:
        print(e)
        return False
    e, regions = check_holes(Ts, K, L)
    if e:
        print(e)
        return False
    print("certified cells:", sorted(regions))
    print("R14_CHECK PASS")
    return True


if __name__ == "__main__":
    ok = main(sys.argv[1])
    sys.exit(0 if ok else 1)
