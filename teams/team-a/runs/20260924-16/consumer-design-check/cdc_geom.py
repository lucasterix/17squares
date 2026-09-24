"""cdc_geom.py -- independent exact geometry for the NON-AUTHOR check consumer-design-check
(Team A run 20260924-16).  Own code written from the master texts (MASTER_LEMMAS.tex at 5b7ff74, ATC_ADMISSION.md)
and the atc-pilot PROOF.txt constants.  It does NOT import geom_cd.py or any producer module.

Conventions: closed squares, compatibility = disjoint interiors (contact allowed).  A square with centre z and
unit frame (c, a) (c = cos, a = sin, exact rationals) is z + {t (c,a)/2 + u (-a,c)/2 : |t|,|u| <= 1}.
Core (MASTER_LEMMAS 'Cores and tokens'): the CENTRED open axis square of side s; lower-left core corner
p = centre - s/2.  Fix (constant holes, MASTER_LEMMAS l.95): p in [ks, ks+d].
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S                 # 3693/5000
GAM = V - 4                   # 1689/2500
EX = Fr(172481, 64000)        # pilot PROOF.txt 0 (C14X B2/B3 via C14-FOUND)
EY = Fr(147339, 40000)
M0 = Fr(497689, 1280000)
MTOP = Fr(41422, 100000)
HALF = Fr(1, 2)
H12 = {(0, 1), (1, 2)}
H20 = {(1, 1), (2, 2)}


def Ibox(j):
    lo = M0 - Fr(1, 32) + Fr(j, 256)
    return lo, min(lo + Fr(1, 256), MTOP)


def fr(m, sign=1):
    m = Fr(m)
    return ((1 - m * m) / (1 + m * m), sign * 2 * m / (1 + m * m))


def fcell(m):
    c, a = fr(m)
    w = c + a
    return w - GAM * (w * w - 1)


def sq(z, frame, side=Fr(1)):
    (x, y), (c, a) = z, frame
    h = Fr(side) / 2
    return [(x + c * u * h - a * v * h, y + a * u * h + c * v * h) for (u, v) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def rect(rx, ry):
    return [(rx[0], ry[0]), (rx[1], ry[0]), (rx[1], ry[1]), (rx[0], ry[1])]


def normals(P):
    n = len(P)
    return [(P[(i + 1) % n][1] - P[i][1], P[i][0] - P[(i + 1) % n][0]) for i in range(n)]


def span(P, n):
    v = [n[0] * x + n[1] * y for (x, y) in P]
    return min(v), max(v)


def disjoint_int(P, Q):
    """True iff int conv P and int conv Q are disjoint (both full-dimensional convex polygons): some edge normal of
    either weakly separates (separating axis theorem for convex polygons, contact allowed)."""
    for n in normals(P) + normals(Q):
        a0, a1 = span(P, n)
        b0, b1 = span(Q, n)
        if a1 <= b0 or b1 <= a0:
            return True
    return False


def sep_gap(P, Q):
    """float display only: best normalised separation (positive = separated)."""
    best = None
    for n in normals(P) + normals(Q):
        a0, a1 = span(P, n)
        b0, b1 = span(Q, n)
        g = float(max(b0 - a1, a0 - b1)) / (float(n[0]) ** 2 + float(n[1]) ** 2) ** 0.5
        best = g if best is None else max(best, g)
    return best


def contains(Poly, pts):
    """closed containment of points in a convex polygon given counter-clockwise."""
    k = len(Poly)
    for i in range(k):
        (x1, y1), (x2, y2) = Poly[i], Poly[(i + 1) % k]
        for (x, y) in pts:
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) < 0:
                return False
    return True


def ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if a > 0 else list(reversed(P))


def xr_rects(H):
    """Lemma XR rectangles, re-derived: vertical band k, tokens (k,l) l not in H ordered by l (anchors
    G_l = [ls+d,(l+1)s] increasing); E_0 = 0, E_j = max(E_{j-1}+1, h_j); S_n = V, S_{j-1} = min(S_j-1, g_j)."""
    out = []
    for axis in 'vh':
        for k in range(4):
            toks = [((k, l) if axis == 'v' else (l, k), l) for l in range(4) if ((k, l) if axis == 'v' else (l, k)) not in H]
            n = len(toks)
            E = [Fr(0)]
            for (_, l) in toks:
                E.append(max(E[-1] + 1, (l + 1) * S))
            Sx = [None] * (n + 1)
            Sx[n] = V
            for j in range(n, 0, -1):
                Sx[j - 1] = min(Sx[j] - 1, toks[j - 1][1] * S + D)
            band = (k * S + D, (k + 1) * S)
            for j in range(1, n + 1):
                gap = (Sx[j - 1], E[j])
                out.append((toks[j - 1][0], axis, band if axis == 'v' else gap, gap if axis == 'v' else band))
    return out


def oct_poly(fr0, fr1):
    """Lemma OCT octagon kappa R0 Q cap kappa R1 Q (kappa=(1+cos Delta)/2) as exact half-planes n.x <= kappa/2."""
    (c0, a0), (c1, a1) = fr0, fr1
    kap = (1 + c0 * c1 + a0 * a1) / 2
    hp = []
    for (c, a) in ((c0, a0), (c1, a1)):
        for n in ((c, a), (-a, c), (-c, -a), (a, -c)):
            hp.append((n, kap / 2))
    return hp, kap


def erode(hp, cbox, shift=(Fr(0), Fr(0))):
    """{P : P - z in K for all z in shift + cbox} for K = {n.x <= h}: n.P <= h + min_z n.z."""
    (x0, x1), (y0, y1) = cbox
    return [(n, h + min(n[0] * (shift[0] + x0), n[0] * (shift[0] + x1)) + min(n[1] * (shift[1] + y0), n[1] * (shift[1] + y1)))
            for (n, h) in hp]


def hp_vertices(hp):
    pts = set()
    for i in range(len(hp)):
        for j in range(i + 1, len(hp)):
            (a, h1), (b, h2) = hp[i], hp[j]
            det = a[0] * b[1] - a[1] * b[0]
            if det == 0:
                continue
            x = (h1 * b[1] - a[1] * h2) / det
            y = (a[0] * h2 - h1 * b[0]) / det
            if all(n[0] * x + n[1] * y <= h for (n, h) in hp):
                pts.add((x, y))
    pts = list(pts)
    if len(pts) < 3:
        return pts
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    # exact angular sort by quadrant + cross product
    def key(p):
        dx, dy = p[0] - cx, p[1] - cy
        q = 0 if (dy > 0 or (dy == 0 and dx > 0)) else 1
        return q
    import functools

    def cmp(p, q):
        kp, kq = key(p), key(q)
        if kp != kq:
            return kp - kq
        cr = (p[0] - cx) * (q[1] - cy) - (p[1] - cy) * (q[0] - cx)
        return -1 if cr > 0 else (1 if cr < 0 else 0)
    return sorted(pts, key=functools.cmp_to_key(cmp))
