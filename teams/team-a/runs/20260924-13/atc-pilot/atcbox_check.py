"""atcbox_check.py -- independent exact replay of cert/atcbox_cert.json.gz (worker atc-pilot).

Does NOT import atcbox.py.  Own re-implementation of every ingredient, with different algorithms where possible:
  (0) W14 bounds and X4 components for H = {(0,1),(1,2)} (Bellman-Ford), confirming J_x = [0, EX] (hole bands
      C_0, C_1) and J_y = [7937/8000, EY] (hole bands C_1, C_2), i.e. the typing box of cell 0102.
  (1) line list (328 lines; index order as in tp_point.py) and Fix-token anchors;
  (2) per tilt interval: kappa, the octagon K as an explicit POLYGON (Sutherland-Hodgman clipping of the
      square kappa R_th0 Q by the four half-planes of kappa R_th1 Q), the typing box Z(I);
  (3) the quadtree: preorder decoding must consume the list exactly (a partition of Z(I) into dyadic boxes);
  (4) every refuted leaf: the chord of the POLYGON on the named line at both offset ends (edge intersection),
      a_max / b_min, and a direct greedy decision (tokens stacked from 0 below a_max, from V above b_min, for
      every split index) -> must be infeasible;
  (5) every refuted tilt box (i,j): the aggregate overlap condition over ALL kept leaves, fully exact (integer
      linear forms on the common dyadic grid), for every outward edge normal of both polygons (taken from the
      polygon edges, not from the half-plane list), with h = polygon support functions;
  (6) coverage: which boxes I_i x I_j of the strip are refuted (label exchange covers (j,i)).
Usage: /opt/homebrew/bin/python3 atcbox_check.py [cert path]   -> ATCBOX CHECK PASS / FAIL and a summary
"""
import gzip
import json
import os
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4 * s
gam = V - 4
iota = (1 - s) / 2
sig0 = 1 - d / 64
EX = Fr(172481, 64000)
EY = Fr(147339, 40000)
HOLES = {(0, 1), (1, 2)}
M0 = Fr(497689, 1280000)
MCAP = Fr(41422, 100000)


def fail(msg):
    print("FAIL:", msg)
    print("ATCBOX CHECK FAIL")
    sys.exit(1)


# ---------------------------------------------------------------- (0) W14 / X4 components
def w14_components():
    occ = [(k, l) for k in range(4) for l in range(4) if (k, l) not in HOLES]
    P = {c: [max(c[0] * s, iota), min(c[0] * s + d, V - s - iota)] for c in occ}
    Q = {c: [max(c[1] * s, iota), min(c[1] * s + d, V - s - iota)] for c in occ}
    for _ in range(50):
        ch = False
        for a in occ:
            for b in occ:
                if a[1] == b[1] and b[0] > a[0]:          # same row: p_b - p_a >= sig0
                    if P[a][0] + sig0 > P[b][0]:
                        P[b][0] = P[a][0] + sig0; ch = True
                    if P[b][1] - sig0 < P[a][1]:
                        P[a][1] = P[b][1] - sig0; ch = True
                if a[0] == b[0] and b[1] > a[1]:          # same column: q_b - q_a >= sig0
                    if Q[a][0] + sig0 > Q[b][0]:
                        Q[b][0] = Q[a][0] + sig0; ch = True
                    if Q[b][1] - sig0 < Q[a][1]:
                        Q[a][1] = Q[b][1] - sig0; ch = True
        if not ch:
            break
    else:
        fail("W14 did not converge")

    def comps(B):
        pts = sorted({Fr(0), V} | {B[c][1] for c in occ} | {B[c][0] + s for c in occ})
        out, cur = [], None
        for a, b in zip(pts, pts[1:]):
            mid = (a + b) / 2
            if sum(1 for c in occ if B[c][1] < mid < B[c][0] + s) >= 4:
                if cur:
                    out.append(cur)
                cur = None
            else:
                cur = (cur[0], b) if cur else (a, b)
        if cur:
            out.append(cur)
        return out
    return comps(P), comps(Q)


# ---------------------------------------------------------------- (1) lines
def lines():
    out = []
    for ax in ('v', 'h'):
        for k in range(4):
            lo, hi = k * s + d, (k + 1) * s
            ts = [lo + (hi - lo) * Fr(r, 40) for r in range(1, 40)] + [lo + (hi - lo) / 10 ** 6,
                                                                       hi - (hi - lo) / 10 ** 6]
            if ax == 'v':
                anchors = sorted((l * s + d, (l + 1) * s) for l in range(4) if (k, l) not in HOLES)
            else:
                anchors = sorted((a * s + d, (a + 1) * s) for a in range(4) if (a, k) not in HOLES)
            for t in ts:
                out.append((ax, t, anchors))
    return out


def fits_below(anchors, top):
    """greedy: tokens (in anchor order) stacked from 0, each an interval of length 1 containing its anchor,
    all inside [0, top]."""
    y = Fr(0)
    for (g, h) in anchors:
        y = max(y, h - 1)
        if y > g or y + 1 > top:
            return False
        y = y + 1
    return True


def fits_above(anchors, bot):
    y = V
    for (g, h) in reversed(anchors):
        y = min(y, g + 1)
        if y < h or y - 1 < bot:
            return False
        y = y - 1
    return True


def blocked(anchors, a_max, b_min):
    """True iff no split index i lets tokens 1..i lie in [0, a] and tokens i+1..n in [b, V] for some chord
    (a, b) with a <= a_max, b >= b_min (monotone in a and b, so a = a_max, b = b_min are the loosest)."""
    n = len(anchors)
    for i in range(n + 1):
        if fits_below(anchors[:i], a_max) and fits_above(anchors[i:], b_min):
            return False
    return True


# ---------------------------------------------------------------- (2) octagon polygon and typing box
def cs(m):
    return (1 - m * m) / (1 + m * m), 2 * m / (1 + m * m)


def square(c, sn, k):
    """vertices (ccw) of k * R_theta Q, cos = c, sin = sn."""
    h = k / 2
    return [(c * a - sn * b, sn * a + c * b) for (a, b) in ((h, -h), (h, h), (-h, h), (-h, -h))]


def clip(poly, n, r):
    """Sutherland-Hodgman: poly cap {p : n.p <= r}."""
    out = []
    L = len(poly)
    for i in range(L):
        P, Q = poly[i], poly[(i + 1) % L]
        fp = n[0] * P[0] + n[1] * P[1] - r
        fq = n[0] * Q[0] + n[1] * Q[1] - r
        if fp <= 0:
            out.append(P)
        if (fp < 0 < fq) or (fq < 0 < fp):
            lam = fp / (fp - fq)
            out.append((P[0] + lam * (Q[0] - P[0]), P[1] + lam * (Q[1] - P[1])))
    # remove consecutive duplicates
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


class Interval:
    def __init__(self, mlo, mhi, sign):
        self.mlo, self.mhi, self.sign = mlo, mhi, sign
        if not (0 < mlo < mhi < 1):
            fail("bad interval")
        (c0, a0), (c1, a1) = cs(mlo), cs(mhi)
        cosD = c0 * c1 + a0 * a1
        if not cosD > 0:
            fail("Delta >= pi/2")
        self.kappa = (1 + cosD) / 2          # = cos^2(Delta/2) <= cos(Delta/2) (Lemma OCT)
        k = self.kappa
        poly = square(c0, sign * a0, k)
        sn1 = sign * a1
        for n in ((c1, sn1), (-sn1, c1), (-c1, -sn1), (sn1, -c1)):
            poly = clip(poly, n, k / 2)
        self.poly = poly
        # sanity: polygon is convex, ccw, contained in both squares
        for i in range(len(poly)):
            P, Q, R = poly[i], poly[(i + 1) % len(poly)], poly[(i + 2) % len(poly)]
            cr = (Q[0] - P[0]) * (R[1] - Q[1]) - (Q[1] - P[1]) * (R[0] - Q[0])
            if not cr > 0:
                fail("octagon not strictly convex ccw")
        # w upper bound over the interval, verified
        w0, w1 = c0 + a0, c1 + a1
        root_in = (mlo + 1) ** 2 <= 2 <= (mhi + 1) ** 2      # sqrt2 - 1 in [mlo, mhi]
        if root_in:
            wu = Fr(3363, 2378)
            if not wu * wu > 2:
                fail("w_up")
        else:
            wu = max(w0, w1)          # w is monotone on each side of sqrt2 - 1
        self.wu = wu
        fl = wu - gam * (wu * wu - 1)
        if not (1 <= wu <= Fr(3, 2) and 2 * gam > 1):
            fail("f monotonicity range")
        self.Z = ((s + fl / 2, EX - fl / 2), (2 * s + fl / 2, EY - fl / 2))
        # outward edge normals (not normalised) from the polygon edges
        self.normals = []
        for i in range(len(poly)):
            P, Q = poly[i], poly[(i + 1) % len(poly)]
            self.normals.append((Q[1] - P[1], -(Q[0] - P[0])))

    def support(self, n):
        return max(n[0] * p[0] + n[1] * p[1] for p in self.poly)

    def chord(self, ax, u):
        """open chord of int(K) on the line {x = u} ('v') / {y = u} ('h') in the local frame, or None."""
        P = self.poly if ax == 'v' else [(p[1], p[0]) for p in self.poly]
        xs = [p[0] for p in P]
        if not (min(xs) < u < max(xs)):
            return None
        ys = []
        for i in range(len(P)):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
            if (x1 - u) * (x2 - u) <= 0 and x1 != x2:
                ys.append(y1 + (u - x1) / (x2 - x1) * (y2 - y1))
        lo, hi = min(ys), max(ys)
        return (lo, hi) if lo < hi else None


# ---------------------------------------------------------------- (3) tree decoding
def decode(pre):
    kept, ref = [], []
    pos = 0

    def rec(dep, i, j):
        nonlocal pos
        if pos >= len(pre):
            fail("preorder truncated")
        code = pre[pos]
        pos += 1
        if code == -1:
            for a in (0, 1):
                for b in (0, 1):
                    rec(dep + 1, 2 * i + a, 2 * j + b)
        elif code == -2:
            kept.append((dep, i, j))
        elif code >= 0:
            ref.append(((dep, i, j), code))
        else:
            fail("bad code")
    rec(0, 0, 0)
    if pos != len(pre):
        fail("preorder has trailing entries")
    return kept, ref


def leaf_box(Z, node):
    dep, i, j = node
    (x0, x1), (y0, y1) = Z
    n = 2 ** dep
    return ((x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n),
            (y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n))


def refuted_on_line(iv, line, box):
    ax, t, anchors = line
    (x0, x1), (y0, y1) = box
    if ax == 'v':
        u0, u1, b0, b1 = t - x1, t - x0, y0, y1
    else:
        u0, u1, b0, b1 = t - y1, t - y0, x0, x1
    c0, c1 = iv.chord(ax, u0), iv.chord(ax, u1)
    if c0 is None or c1 is None:
        return False
    a_max = b1 + max(c0[0], c1[0])
    b_min = b0 + min(c0[1], c1[1])
    return blocked(anchors, a_max, b_min)


# ---------------------------------------------------------------- (5) aggregate pair test, integer forms
def extreme(iv, kept, n, want_max, G):
    """exact max (or min) over kept leaves and their corners of n.z."""
    (X0, X1), (Y0, Y1) = iv.Z
    al = n[0] * (X1 - X0) / G
    be = n[1] * (Y1 - Y0) / G
    den = al.denominator * be.denominator
    A = al.numerator * be.denominator
    B = be.numerator * al.denominator
    best = None
    for (dep, i, j) in kept:
        sc = G >> dep
        ix = (i + 1) * sc if (A > 0) == want_max else i * sc
        iy = (j + 1) * sc if (B > 0) == want_max else j * sc
        v = A * ix + B * iy
        if best is None or (v > best if want_max else v < best):
            best = v
    return n[0] * X0 + n[1] * Y0 + Fr(best, den)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cert", "atcbox_cert.json.gz")
    with gzip.open(path, "rt") as fh:
        cert = json.load(fh)
    # (0)
    cx, cy = w14_components()
    if (Fr(0), EX) not in cx or (Fr(7937, 8000), EY) not in cy:
        fail("typing components")
    # J_x = [0, EX] contains exactly the hole bands C_0, C_1 (sub-label rows B3 with g = s);
    # J_y = [7937/8000, EY] contains exactly the hole bands C_1, C_2 (B3 with g = 2s).
    if not (d < s and 2 * s <= EX < 2 * s + d and Fr(7937, 8000) <= s + d and 3 * s <= EY < 3 * s + d):
        fail("component band structure")
    print("W14/X4: J_x = [0, %s] in %s, J_y = [7937/8000, %s] in %s" % (EX, [(str(a), str(b)) for a, b in cx],
                                                                         EY, [(str(a), str(b)) for a, b in cy]))
    L = lines()
    if len(L) != 328:
        fail("line count")
    # interval grid (predeclared)
    ivs = [(Fr(a), Fr(b)) for a, b in cert["intervals"]]
    lo = M0 - Fr(1, 32)
    exp = [(lo + Fr(j, 256), min(lo + Fr(j + 1, 256), MCAP)) for j in range(15)]
    if ivs != exp or cert["sign"] != -1:
        fail("interval grid / sign differ from the predeclared configuration")
    IV = {j: Interval(ivs[j][0], ivs[j][1], -1) for j in range(15)}
    trees = {}
    nref = nkept = 0
    maxdep = 0
    for js, tr in cert["trees"].items():
        j = int(js)
        Zc = ((Fr(tr["Z"][0][0]), Fr(tr["Z"][0][1])), (Fr(tr["Z"][1][0]), Fr(tr["Z"][1][1])))
        if Zc != IV[j].Z:
            fail("typing box of interval %d differs" % j)
        kept, ref = decode(tr["preorder"])
        for (node, li) in ref:
            if not (0 <= li < len(L)) or not refuted_on_line(IV[j], L[li], leaf_box(IV[j].Z, node)):
                fail("refuted leaf %s of interval %d not confirmed on line %d" % (node, j, li))
        trees[j] = kept
        nref += len(ref)
        nkept += len(kept)
        maxdep = max([maxdep] + [n[0] for n in kept] + [n[0] for n, _ in ref])
        print("interval %2d [%s, %s]: kappa-1 = %.3e, octagon %d vertices, %d refuted leaves confirmed, "
              "%d kept" % (j, ivs[j][0], ivs[j][1], float(IV[j].kappa - 1), len(IV[j].poly), len(ref), len(kept)))
    G = 2 ** maxdep
    covered = set()
    for (i, j) in cert["refuted_boxes"]:
        if i not in trees or j not in trees:
            fail("tree missing for box %s" % ((i, j),))
        A, B = trees[i], trees[j]
        if A and B:
            for n in IV[i].normals + IV[j].normals:
                c = IV[i].support(n) + IV[j].support(n)
                if not extreme(IV[j], B, n, True, G) - extreme(IV[i], A, n, False, G) < c:
                    fail("pair condition fails for box %s, normal %s" % ((i, j), n))
        covered.add((i, j))
        covered.add((j, i))
    allb = {(i, j) for i in range(15) for j in range(15)}
    unc = sorted(b for b in allb if b not in covered and b[0] <= b[1])
    print("refuted leaves confirmed: %d; kept leaves: %d; max centre depth %d" % (nref, nkept, maxdep))
    print("refuted tilt boxes (i<=j): %d of 120; uncovered (i<=j): %d" % (len({b for b in covered if b[0] <= b[1]}),
                                                                         len(unc)))
    if unc:
        print("uncovered boxes (i,j):", unc)
    print("certificate status field:", cert["status"])
    print("ATCBOX CHECK PASS")


if __name__ == "__main__":
    main()
