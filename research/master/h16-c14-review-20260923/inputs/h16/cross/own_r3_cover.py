#!/usr/bin/env python3
"""Team A xaudit-b-h16: OWN exact covering certificate for Theorem R3 (Team B, 370fcae).

Written independently of the producer's r3_certificate.py and the adversary's
adv_r3_thales.py (neither imported nor copied).  Standard library only; every
decision is an exact rational inequality (fractions.Fraction).  Floats are used
ONLY to order candidates / choose vertex pairs (any choice is valid) and for
printed diagnostics.  Do not run with python -O is irrelevant here: no assert
statements are used; failures raise SystemExit explicitly.

Mathematics certified (see REPORT.txt, section "Own certificate"):
  Fix L, w0, h0 with width(2*arctan h0) >= w0.  A=w0-(w0^2-1)/2, l=1+w0-w0^2.
  (H1) 2A+3l-L > 0 (every T_k nonempty), T_k subset of A_k, T's ordered.
  (H2) every closed complementary interval of U T_k in [0,L] has length < 1.
  (H3) for every junction rectangle J = G'_i x G'_i' (25 of them) there is a
       finite list of closed cells C covering J, each with a label (k,j) and a
       partition of [-h0,h0] into closed h-intervals H, each H with a pair (P,P')
       of vertices of the octagon O_kj, such that for every vertex v of C the
       quartic
          G_v(h) = (1+h^2)^2/4 - (a1(1-h^2)+2 a2 h)^2 - (b2(1-h^2)-2 b1 h)^2,
          a = P - v, b = P' - v,
       has all Bernstein coefficients on H strictly positive.
  Meaning: for tilt theta = 2 arctan h, u=(cos,sin), u'=(-sin,cos),
  q=(P.u)u+(P'.u')u' satisfies |q-v|^2 = ((P-v).u)^2+((P'-v).u')^2
  = (X(h)^2+Y(h)^2)/(1+h^2)^2, so G_v(h)>0  <=>  |q-v| < 1/2.  By convexity of
  z -> |z-q|^2 the bound at the 4 vertices gives |z-q|<1/2 for all z in C.

Usage:
  python3 own_r3_cover.py                 # certify at L=V, w0=5479/5000, h0=8101/160159
  python3 own_r3_cover.py control         # negative/positive controls (must behave as stated)
"""
import sys
import math
from fractions import Fraction as F

V = F(11689, 2500)
W0 = F(5479, 5000)
H0 = F(8101, 160159)


# ---------------------------------------------------------------- polynomials
def padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def pmul(p, q):
    r = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0:
            continue
        for j, b in enumerate(q):
            r[i + j] += a * b
    return r


def pscale(p, c):
    return [c * a for a in p]


def peval(p, x):
    r = F(0)
    for a in reversed(p):
        r = r * x + a
    return r


def shift_scale(p, h1, d):
    """coefficients of t -> p(h1 + d t)"""
    r = [F(0)]
    base = [h1, d]
    powk = [F(1)]
    for a in p:
        r = padd(r, pscale(powk, a))
        powk = pmul(powk, base)
    return r


BINOM = [[math.comb(n, k) for k in range(n + 1)] for n in range(9)]


def bernstein_min(p, h1, h2):
    """exact minimum Bernstein coefficient of p on [h1,h2] (h1<h2).
    Theorem (convex-hull property): p(h) >= min coefficient on [h1,h2]."""
    e = shift_scale(p, h1, h2 - h1)
    n = len(e) - 1
    while n > 0 and e[n] == 0:
        n -= 1
    e = e[: n + 1]
    best = None
    for k in range(n + 1):
        bk = F(0)
        for i in range(k + 1):
            bk += F(BINOM[k][i], BINOM[n][i]) * e[i]
        if best is None or bk < best:
            best = bk
    return best


ONE_PLUS_H2_SQ_QUARTER = pscale(pmul([F(1), F(0), F(1)], [F(1), F(0), F(1)]), F(1, 4))


def gpoly(P, Pp, v):
    a1, a2 = P[0] - v[0], P[1] - v[1]
    b1, b2 = Pp[0] - v[0], Pp[1] - v[1]
    X = [a1, 2 * a2, -a1]          # a1(1-h^2)+2 a2 h
    Y = [b2, -2 * b1, -b2]         # b2(1-h^2)-2 b1 h
    return padd(ONE_PLUS_H2_SQ_QUARTER, pscale(padd(pmul(X, X), pmul(Y, Y)), F(-1)))


def poly_positive_on(p, h1, h2):
    if h1 == h2:
        return peval(p, h1) > 0
    return bernstein_min(p, h1, h2) > 0


# ---------------------------------------------------------------- geometry setup
class Setup:
    def __init__(self, L, w0, h0):
        self.L, self.w0, self.h0 = L, w0, h0
        self.A = w0 - (w0 * w0 - 1) / 2
        self.l = 1 + w0 - w0 * w0
        A, l = self.A, self.l
        self.T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in range(1, 5)]
        self.Aa = [(L - 5 + k, F(k)) for k in range(1, 5)]
        self.ok, self.why = self.hypotheses()

    def hypotheses(self):
        L, w0, h0, A, l = self.L, self.w0, self.h0, self.A, self.l
        if not (1 <= w0 and w0 * w0 < 2):
            return False, "w0 out of [1,sqrt2)"
        # h0 covers every orientation of width <= w0: width(2 arctan h0) >= w0, h0 <= 2/5 < tan(pi/8)
        if not (0 <= h0 <= F(2, 5)):
            return False, "h0 range"
        if not ((1 - h0 * h0 + 2 * h0) >= w0 * (1 + h0 * h0)):
            return False, "h0 too small: width(2 arctan h0) < w0"
        if not (2 * A + 3 * l - L > 0):
            return False, "T_k empty (L >= 2A+3l)"
        for k in range(4):
            a, b = self.T[k]
            al, be = self.Aa[k]
            if not (al <= a < b <= be):
                return False, "T_k not inside A_k"
            if k < 3 and not (b < self.T[k + 1][0]):
                return False, "T not ordered"
        gaps = [self.T[0][0]] + [self.T[k + 1][0] - self.T[k][1] for k in range(3)] + [L - self.T[3][1]]
        if not all(0 < g < 1 for g in gaps):
            return False, "a T-gap has length >= 1 (Lemma F hypothesis fails)"
        if not (L > 4):
            return False, "L <= 4"
        self.gaps = gaps
        return True, "ok"

    def junction_intervals(self):
        L = self.L
        half = F(1, 2)
        G = [(half, L - 4), (F(1), L - 3), (F(2), L - 2), (F(3), L - 1), (F(4), L - half)]
        # sanity: these are exactly [1/2, L-1/2] minus the open A_k
        for lo, hi in G:
            if not lo <= hi:
                raise SystemExit("junction interval empty/inverted")
        return G

    def octagon(self, k, j):
        a, b = self.T[k]
        al, be = self.Aa[k]
        aj, bj = self.T[j]
        alj, bej = self.Aa[j]
        return [(b, bej), (be, bj), (a, bej), (al, bj), (al, aj), (a, alj), (b, alj), (be, aj)]


# ---------------------------------------------------------------- covering search
def fl(x):
    return float(x)


def float_maxdist2(P, Pp, verts, h):
    c = (1 - h * h) / (1 + h * h)
    s = 2 * h / (1 + h * h)
    m = 0.0
    for v in verts:
        a1, a2 = P[0] - v[0], P[1] - v[1]
        b1, b2 = Pp[0] - v[0], Pp[1] - v[1]
        d = (a1 * c + a2 * s) ** 2 + (-b1 * s + b2 * c) ** 2
        m = max(m, d)
    return m


class Cover:
    def __init__(self, S, max_cell_depth=9, max_h_depth=7, npairs=4):
        self.S = S
        self.max_cell_depth = max_cell_depth
        self.max_h_depth = max_h_depth
        self.npairs = npairs
        self.cells = []          # (junction, cell, (k,j), [(h1,h2,P,Pp)])
        self.poly_checks = 0
        self.oct = {(k, j): S.octagon(k, j) for k in range(4) for j in range(4)}
        self.octf = {kj: [(fl(x), fl(y)) for x, y in o] for kj, o in self.oct.items()}

    def h_cover(self, kj, verts, h1, h2, depth):
        """return list of (h1,h2,P,Pp) covering [h1,h2] or None"""
        O = self.oct[kj]
        Of = self.octf[kj]
        vf = [(fl(x), fl(y)) for x, y in verts]
        hm = (fl(h1) + fl(h2)) / 2
        scored = []
        for i in range(8):
            for ii in range(8):
                scored.append((float_maxdist2(Of[i], Of[ii], vf, hm), i, ii))
        scored.sort()
        for sc, i, ii in scored[: self.npairs]:
            if sc >= 0.25:
                break
            ok = True
            for v in verts:
                self.poly_checks += 1
                if not poly_positive_on(gpoly(O[i], O[ii], v), h1, h2):
                    ok = False
                    break
            if ok:
                return [(h1, h2, O[i], O[ii])]
        if depth >= self.max_h_depth or h1 == h2:
            return None
        # split at 0 first if it is interior (not needed for validity, only for efficiency)
        hmid = F(0) if h1 < 0 < h2 else (h1 + h2) / 2
        left = self.h_cover(kj, verts, h1, hmid, depth + 1)
        if left is None:
            return None
        right = self.h_cover(kj, verts, hmid, h2, depth + 1)
        if right is None:
            return None
        return left + right

    def candidates(self, cell):
        (x0, x1), (y0, y1) = cell
        cx, cy = fl((x0 + x1) / 2), fl((y0 + y1) / 2)
        out = []
        for k in range(4):
            for j in range(4):
                al, be = self.S.Aa[k]
                alj, bej = self.S.Aa[j]
                dx = max(fl(al) - cx, 0.0, cx - fl(be))
                dy = max(fl(alj) - cy, 0.0, cy - fl(bej))
                out.append((dx * dx + dy * dy, (k, j)))
        out.sort()
        return [kj for d, kj in out[:4]]

    def cover_cell(self, jn, cell, depth):
        (x0, x1), (y0, y1) = cell
        verts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
        for kj in self.candidates(cell):
            hc = self.h_cover(kj, verts, -self.S.h0, self.S.h0, 0)
            if hc is not None:
                self.cells.append((jn, cell, kj, hc))
                return True
        if depth >= self.max_cell_depth:
            return False
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        for c in (((x0, xm), (y0, ym)), ((xm, x1), (y0, ym)), ((x0, xm), (ym, y1)), ((xm, x1), (ym, y1))):
            if not self.cover_cell(jn, c, depth + 1):
                return False
        return True

    def run(self):
        G = self.S.junction_intervals()
        failed = []
        for i in range(5):
            for ii in range(5):
                if not self.cover_cell((i, ii), (G[i], G[ii]), 0):
                    failed.append((i, ii))
        return failed


# ---------------------------------------------------------------- independent re-verification of the list
def verify_cells(S, cells):
    """Re-check every recorded cell from scratch (exact) and check that the cells of each
    junction tile it: area sum equals junction area and every cell lies inside the junction.
    Cells come from recursive quadrisection, so they have disjoint interiors; equal area
    plus containment then gives covering of the closed junction (cells are closed and
    a finite union of closed sets with full measure in a rectangle, all inside it, and
    with disjoint interiors whose areas add up, covers the rectangle: the complement
    would be a nonempty relatively open set of positive area)."""
    G = S.junction_intervals()
    area = {}
    byj = {}
    for jn, cell, kj, hc in cells:
        (x0, x1), (y0, y1) = cell
        i, ii = jn
        if not (G[i][0] <= x0 < x1 <= G[i][1] and G[ii][0] <= y0 < y1 <= G[ii][1]):
            raise SystemExit("cell outside its junction or degenerate")
        area[jn] = area.get(jn, F(0)) + (x1 - x0) * (y1 - y0)
        byj.setdefault(jn, []).append(cell)
        # h partition covers [-h0,h0] contiguously
        if hc[0][0] != -S.h0 or hc[-1][1] != S.h0:
            raise SystemExit("h cover does not span [-h0,h0]")
        for t in range(len(hc) - 1):
            if hc[t][1] != hc[t + 1][0]:
                raise SystemExit("h cover not contiguous")
        O = S.octagon(*kj)
        verts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
        for h1, h2, P, Pp in hc:
            if P not in O or Pp not in O:
                raise SystemExit("pair not octagon vertices")
            for v in verts:
                if not poly_positive_on(gpoly(P, Pp, v), h1, h2):
                    raise SystemExit("re-verification failed")
    # pairwise disjoint interiors (checked exactly, not assumed from the generator)
    for jn, lst in byj.items():
        for t in range(len(lst)):
            (a0, a1), (b0, b1) = lst[t]
            for r in range(t + 1, len(lst)):
                (c0, c1), (d0, d1) = lst[r]
                if min(a1, c1) > max(a0, c0) and min(b1, d1) > max(b0, d0):
                    raise SystemExit("cells with overlapping interiors in junction %s" % (jn,))
    for i in range(5):
        for ii in range(5):
            ja = (G[i][1] - G[i][0]) * (G[ii][1] - G[ii][0])
            if area.get((i, ii), F(0)) != ja:
                raise SystemExit("junction %s not tiled: area %s vs %s" % ((i, ii), area.get((i, ii)), ja))
    return True


def certify(L, w0, h0, verbose=True, **kw):
    S = Setup(L, w0, h0)
    if not S.ok:
        return False, "hypothesis: " + S.why, None
    C = Cover(S, **kw)
    failed = C.run()
    if failed:
        return False, "uncovered junctions %s" % failed[:5], C
    verify_cells(S, C.cells)
    return True, "ok", C


def selftest():
    """Machinery tests (exact where claimed): gpoly identity vs direct geometry, Bernstein
    lower-bound property on random quartics, endpoint coefficients."""
    import random
    rnd = random.Random(20260923)
    for _ in range(300):
        P = (F(rnd.randint(-900, 900), 97), F(rnd.randint(-900, 900), 89))
        Pp = (F(rnd.randint(-900, 900), 83), F(rnd.randint(-900, 900), 79))
        v = (F(rnd.randint(-900, 900), 73), F(rnd.randint(-900, 900), 71))
        h = F(rnd.randint(-400, 400), 1000)
        c = (1 - h * h) / (1 + h * h)
        s = 2 * h / (1 + h * h)
        u, up = (c, s), (-s, c)
        pu = P[0] * u[0] + P[1] * u[1]
        ppu = Pp[0] * up[0] + Pp[1] * up[1]
        q = (pu * u[0] + ppu * up[0], pu * u[1] + ppu * up[1])
        # exact: q.u = P.u and q.u' = P'.u' (Lemma E identity), and G_v(h)/(1+h^2)^2 = 1/4 - |q-v|^2
        if q[0] * u[0] + q[1] * u[1] != pu or q[0] * up[0] + q[1] * up[1] != ppu:
            raise SystemExit("selftest: combined point identity")
        lhs = peval(gpoly(P, Pp, v), h) / (1 + h * h) ** 2
        rhs = F(1, 4) - ((q[0] - v[0]) ** 2 + (q[1] - v[1]) ** 2)
        if lhs != rhs:
            raise SystemExit("selftest: gpoly identity")
        # the producer's displayed formula (H16.tex, proof of R3), checked as an exact identity:
        # q - Z = (a1 + (b1-a1) s^2 + (a2-b2) sc,  b2 + (a2-b2) s^2 + (a1-b1) sc), a=P-Z, b=P'-Z
        Z = v
        a1, a2 = P[0] - Z[0], P[1] - Z[1]
        b1, b2 = Pp[0] - Z[0], Pp[1] - Z[1]
        fx = a1 + (b1 - a1) * s * s + (a2 - b2) * s * c
        fy = b2 + (a2 - b2) * s * s + (a1 - b1) * s * c
        if (q[0] - Z[0], q[1] - Z[1]) != (fx, fy):
            raise SystemExit("selftest: producer q-Z formula")
    for _ in range(300):
        p = [F(rnd.randint(-50, 50), rnd.randint(1, 9)) for _ in range(5)]
        h1 = F(rnd.randint(-500, 400), 1000)
        h2 = h1 + F(rnd.randint(1, 300), 1000)
        m = bernstein_min(p, h1, h2)
        e = shift_scale(p, h1, h2 - h1)
        if e[0] != peval(p, h1) or sum(e) != peval(p, h2):
            raise SystemExit("selftest: shift_scale")
        for t in range(0, 41):
            if peval(p, h1 + (h2 - h1) * F(t, 40)) < m:
                raise SystemExit("selftest: Bernstein lower bound violated")
    print("OWN SELFTEST PASS")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "control":
        return controls()
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        return selftest()
    ok, why, C = certify(V, W0, H0)
    S = Setup(V, W0, H0)
    print("L=V=%s  w0=%s  h0=%s" % (V, W0, H0))
    print("A=%s  l=%s  2A+3l-V=%s (>0)" % (S.A, S.l, 2 * S.A + 3 * S.l - V))
    print("width(2 arctan h0) - w0 = %s (>=0)" % ((1 - H0 * H0 + 2 * H0) / (1 + H0 * H0) - W0))
    print("T-gaps:", [str(g) for g in S.gaps], "all < 1")
    if not ok:
        print("OWN R3 COVER FAIL:", why)
        raise SystemExit(1)
    ncell = len(C.cells)
    nh = sum(len(hc) for _, _, _, hc in C.cells)
    perj = {}
    for jn, cell, kj, hc in C.cells:
        perj[jn] = perj.get(jn, 0) + 1
    # float diagnostic: worst max-distance over sampled tilts per cell (not a proof)
    worst = 0.0
    for jn, cell, kj, hc in C.cells:
        (x0, x1), (y0, y1) = cell
        vf = [(fl(x0), fl(y0)), (fl(x1), fl(y0)), (fl(x0), fl(y1)), (fl(x1), fl(y1))]
        for h1, h2, P, Pp in hc:
            for t in range(5):
                h = fl(h1) + (fl(h2) - fl(h1)) * t / 4
                worst = max(worst, float_maxdist2((fl(P[0]), fl(P[1])), (fl(Pp[0]), fl(Pp[1])), vf, h))
    print("cells=%d  (cell,h-interval) pieces=%d  exact quartic checks=%d" % (ncell, nh, C.poly_checks))
    print("cells per junction:", " ".join("%d%d:%d" % (a, b, perj[(a, b)]) for a in range(5) for b in range(5)))
    print("float diagnostic: max sampled |q-v| = %.6f (< 0.5)" % math.sqrt(worst))
    print("OWN R3 COVER PASS")


def controls():
    res = []
    # (1) sharpness: at L = 4 + 985/1393 > 4 + 1/sqrt2 with w0=1 (h0=0) the cross 16+disk
    # configuration exists, so any valid certificate MUST fail.
    Lc = 4 + F(985, 1393)
    if not (Lc - 4) ** 2 * 2 > 1:
        raise SystemExit("control setup")
    ok, why, _ = certify(Lc, F(1), F(0), max_cell_depth=7)
    res.append(("cross L=4+985/1393, w0=1: expect FAIL", not ok, why))
    # (2) w0=1 at L just below 4+1/sqrt2 (Lemma AX analogue): expect PASS
    L2 = F(4707, 1000)
    ok2, why2, _ = certify(L2, F(1), F(0))
    res.append(("L=4.707, w0=1: expect PASS", ok2, why2))
    # (3) w0 beyond the T_k-nonempty limit (1.0958768): hypothesis must fail
    ok3, why3, _ = certify(V, F(10959, 10000), F(1, 19))
    res.append(("w0=1.0959 at V: expect hypothesis FAIL", (not ok3) and why3.startswith("hypothesis"), why3))
    # (4) h0 slightly too small: hypothesis must fail
    ok4, why4, _ = certify(V, W0, F(8100, 160159))
    res.append(("h0=8100/160159: expect hypothesis FAIL", (not ok4) and "h0" in why4, why4))
    # (5) w0 = 5479/5000 but L = V + 1/1000: expect some failure (not claimed by R3)
    ok5, why5, _ = certify(V + F(1, 1000), W0, H0, max_cell_depth=6)
    res.append(("L=V+0.001, w0: not claimed (report only)", True, "certificate %s: %s" % ("passes" if ok5 else "fails", why5)))
    allgood = True
    for name, good, why in res:
        print("%-45s %s   [%s]" % (name, "OK" if good else "UNEXPECTED", why))
        allgood &= good
    print("OWN CONTROLS PASS" if allgood else "OWN CONTROLS FAIL")
    if not allgood:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
