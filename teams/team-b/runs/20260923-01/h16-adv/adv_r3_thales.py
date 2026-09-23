"""h16-adv: independent exact re-certification of Theorem R3 of h16/H16.tex.

Written by the adversary h16-adv; does NOT import or reuse the producer's code.

Method (different from the producer's (s^2, sc)-box enclosure):
  For a square Q with edge normals u = (c, s), u' = (-s, c) and P, P' in Q, the point
      q(theta) = (P.u) u + (P'.u') u'
  lies in Q (Lemma E of H16.tex).  Writing M = (P + P')/2, d = P - P':
      q(theta) = M + (1/2) Refl_theta(d) = M + (1/2) Rot(2 theta) (d1, -d2),
  i.e. q runs along the Thales circle with diameter PP', its angle increasing by 2 theta.
  For theta between two rational tilts (rational half-angle tangents h1 < h2) the swept arc
  has angle 2 (theta2 - theta1) < pi and lies in the triangle E1 E2 T (E_i = q(theta_i),
  T = intersection of the tangents at E1, E2); T is rational and is verified exactly.
  max_{p in C, q in triangle} |p - q|^2 is attained at a corner of the cell C and a vertex of
  the triangle (convexity), so the exact test "all three vertices at squared distance < 1/4
  from the whole cell" proves |p - q(theta)| < 1/2 for all p in C and all theta in the piece.

  A cell is accepted for a square label (k, j) iff for EVERY tilt piece some vertex pair
  (P, P') of the octagon O_kj (all 64 ordered pairs allowed; float preselection only) passes.
  The label (k, j) is fixed per cell (tilts of different squares are independent).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16-adv/adv_r3_thales.py
Expected last line: ADV R3 THALES PASS
"""
import math
import sys
from fractions import Fraction as F

V = F(11689, 2500)
QUARTER = F(1, 4)
HALF = F(1, 2)


def consts(w, L):
    A = w - (w * w - 1) / 2
    l = 1 + w - w * w
    T = [(L - A - (4 - k) * l, A + (k - 1) * l) for k in (1, 2, 3, 4)]
    A0 = [(L - 5 + k, F(k)) for k in (1, 2, 3, 4)]
    return A, l, T, A0


def hypotheses(w, L):
    """exact hypotheses used by Lemmas C, D, F of H16.tex"""
    A, l, T, A0 = consts(w, L)
    assert 1 <= w and w * w < 2 and l > 0
    assert all(a < b for a, b in T), 'T empty'
    assert all(al <= a and b <= be for (a, b), (al, be) in zip(T, A0)), 'T not in A0'
    gaps = [(F(0), T[0][0])] + [(T[i][1], T[i + 1][0]) for i in range(3)] + [(T[3][1], L)]
    assert all(g0 < g1 for g0, g1 in gaps), 'T sets not ordered/separated'
    assert all(g1 - g0 < 1 for g0, g1 in gaps), 'a T-gap has length >= 1'
    return A, l, T, A0, gaps


def junction_intervals(L):
    """[1/2, L-1/2] minus the union of the open loose sets (L-5+k, k)"""
    ends = [F(0)] + [x for k in (1, 2, 3, 4) for x in (L - 5 + k, F(k))] + [L]
    G = [(ends[2 * i], ends[2 * i + 1]) for i in range(5)]
    out = []
    for a, b in G:
        a, b = max(a, HALF), min(b, L - HALF)
        assert a <= b
        out.append((a, b))
    return out


def tilt_bound(w0):
    """rational h_e > 0 with width(h_e) >= w0 exactly and h_e < sqrt(2) - 1"""
    if w0 == 1:
        return F(0)
    x = (1 - math.sqrt(2 - float(w0) ** 2)) / (1 + float(w0))
    h = F(math.ceil(x * 10 ** 7), 10 ** 7)
    while not ((1 + w0) * h * h - 2 * h + (w0 - 1) <= 0):
        h += F(1, 10 ** 7)
    assert h > 0 and h * h + 2 * h < 1
    return h


def rot(h):
    d = 1 + h * h
    return (1 - h * h) / d, 2 * h / d


def octagon(T, A0, k, j):
    (a, b), (al, be) = T[k], A0[k]
    (c, d), (ga, de) = T[j], A0[j]
    pts = {(x, y) for x in (a, b) for y in (ga, de)} | {(x, y) for x in (al, be) for y in (c, d)}
    return sorted(pts)


def qpoint(P, Pp, cs):
    c, s = cs
    pu = P[0] * c + P[1] * s
    pv = -Pp[0] * s + Pp[1] * c
    return (pu * c - pv * s, pu * s + pv * c)


def triangle(P, Pp, cs1, cs2):
    """exact vertices of a triangle containing {q(theta): theta1 <= theta <= theta2}"""
    E1, E2 = qpoint(P, Pp, cs1), qpoint(P, Pp, cs2)
    M = ((P[0] + Pp[0]) / 2, (P[1] + Pp[1]) / 2)
    r2 = ((P[0] - Pp[0]) ** 2 + (P[1] - Pp[1]) ** 2) / 4
    if r2 == 0:
        assert E1 == E2 == P
        return [P]
    e1 = (E1[0] - M[0], E1[1] - M[1])
    e2 = (E2[0] - M[0], E2[1] - M[1])
    assert e1[0] ** 2 + e1[1] ** 2 == r2 and e2[0] ** 2 + e2[1] ** 2 == r2  # on the Thales circle
    dot = e1[0] * e2[0] + e1[1] * e2[1]
    assert dot > 0  # swept angle < pi/2
    # orientation: the angle of q - M increases with theta (counterclockwise sweep e1 -> e2)
    assert e1[0] * e2[1] - e1[1] * e2[0] >= 0
    fac = 1 / (1 + dot / r2)
    Tt = (M[0] + (e1[0] + e2[0]) * fac, M[1] + (e1[1] + e2[1]) * fac)
    t = (Tt[0] - M[0], Tt[1] - M[1])
    assert t[0] * e1[0] + t[1] * e1[1] == r2 and t[0] * e2[0] + t[1] * e2[1] == r2  # on both tangents
    return [E1, E2, Tt]


def far2(cell, v):
    x0, x1, y0, y1 = cell
    dx = max(abs(x0 - v[0]), abs(x1 - v[0]))
    dy = max(abs(y0 - v[1]), abs(y1 - v[1]))
    return dx * dx + dy * dy


class Cert:
    def __init__(self, w0, L, n):
        self.w0, self.L = w0, L
        self.A, self.l, self.T, self.A0, self.gaps = hypotheses(w0, L)
        self.he = tilt_bound(w0)
        he = self.he
        if he == 0:
            self.hs = [F(0), F(0)]
        else:
            self.hs = [-he + 2 * he * i / n for i in range(n + 1)]
        self.cs = [rot(h) for h in self.hs]
        # theta is increasing in h: consecutive pieces cover [-t_e, t_e]
        self.oct = {(k, j): octagon(self.T, self.A0, k, j) for k in range(4) for j in range(4)}
        self.cache = {}
        self.stats = {'cells': 0, 'exact_tests': 0}

    def tri(self, kj, a, b, m):
        key = (kj, a, b, m)
        if key not in self.cache:
            P, Pp = self.oct[kj][a], self.oct[kj][b]
            if self.he == 0:
                tr = [qpoint(P, Pp, self.cs[0])]
            else:
                tr = triangle(P, Pp, self.cs[m], self.cs[m + 1])
            self.cache[key] = (tr, [(float(x), float(y)) for x, y in tr])
        return self.cache[key]

    def label_ok(self, cell, kj):
        fc = [float(v) for v in cell]
        npieces = len(self.hs) - 1
        nv = len(self.oct[kj])  # 8 vertices (4 when w0 = 1: the octagon is a square)
        for m in range(npieces):
            scored = []
            for a in range(nv):
                for b in range(nv):
                    _, ftr = self.tri(kj, a, b, m)
                    fs = max(max(abs(fc[0] - x), abs(fc[1] - x)) ** 2 + max(abs(fc[2] - y), abs(fc[3] - y)) ** 2
                             for x, y in ftr)
                    scored.append((fs, a, b))
            scored.sort()
            ok = False
            for fs, a, b in scored[:3]:
                if fs > 0.26:
                    break
                self.stats['exact_tests'] += 1
                tr, _ = self.tri(kj, a, b, m)
                if all(far2(cell, v) < QUARTER for v in tr):
                    ok = True
                    break
            if not ok:
                return False
        return True

    def cover(self, cell, depth, maxdepth, used):
        cx, cy = float(cell[0] + cell[1]) / 2, float(cell[2] + cell[3]) / 2
        labels = sorted(self.oct, key=lambda kj: min(math.hypot(float(x) - cx, float(y) - cy)
                                                   for x, y in self.oct[kj]))[:4]
        for kj in labels:
            if self.label_ok(cell, kj):
                self.stats['cells'] += 1
                used.add(kj)
                return True
        if depth >= maxdepth:
            self.fail = cell
            return False
        x0, x1, y0, y1 = cell
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        return all(self.cover(c, depth + 1, maxdepth, used)
                   for c in ((x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1)))

    def run(self, maxdepth=9, verbose=True):
        G = junction_intervals(self.L)
        for i in range(5):
            for ii in range(5):
                cell = (G[i][0], G[i][1], G[ii][0], G[ii][1])
                used = set()
                if not self.cover(cell, 0, maxdepth, used):
                    if verbose:
                        print('   junction', (i, ii), 'NOT covered; failing cell',
                              [round(float(v), 5) for v in self.fail])
                    return False
        return True


def main():
    w0 = F(5479, 5000)
    c = Cert(w0, V, 20)
    A, l = c.A, c.l
    print('w0 = 5479/5000: A = %s, l = %s, 2A+3l-V = %s (~%.4e)' % (A, l, 2 * A + 3 * l - V,
                                                                     float(2 * A + 3 * l - V)))
    print('   T-gaps:', [round(float(b - a), 6) for a, b in c.gaps])
    print('   h_e = %s (exact: width(h_e) >= w0, h_e < sqrt2-1); tilt bound 2atan(h_e) = %.5f deg'
          % (c.he, math.degrees(2 * math.atan(float(c.he)))))
    ok = c.run()
    print('R3 at L = V, w0 = 5479/5000, 20 tilt pieces: all 25 junctions covered: %s; cells %d; exact pair tests %d'
          % (ok, c.stats['cells'], c.stats['exact_tests']))
    assert ok
    # sanity/negative controls of the covering method itself
    Lc = 4 + F(985, 1393)
    cc = Cert(F(1), Lc, 1)
    okc = cc.run(maxdepth=7, verbose=False)
    print('control: cross side L = 4+985/1393, w0 = 1: covered = %s (must be False: the cross has a free disk)' % okc)
    assert okc is False
    ca = Cert(F(1), F(4707, 1000), 1)
    oka = ca.run()
    print('control: L = 4.707, w0 = 1 (Lemma AX): covered = %s' % oka)
    assert oka
    print('ADV R3 THALES PASS')


if __name__ == '__main__':
    main()
