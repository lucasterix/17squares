"""geom_cd.py -- exact (Fraction) geometry for the consumer-design worker (Team A run 20260924-16).

Own code, standard library only.  No producer code is imported.  Constants follow C14-FOUND / ATC conventions
(re-derived here, compared against the pinned values quoted in the atc-pilot PROOF.txt):

  V = 11689/2500, s = 3937/4000, d = V - 4s = 3693/5000, gamma = V - 4.
  Fix (C14-FOUND): token (k,l) not in H has lower-left core corner p in [ks, ks+d], q in [ls, ls+d] and
  unsigned tilt <= 1/64; its closed axis core [p,p+s]x[q,q+s] lies in the token square (ATC admission).
  Anchor G_k = [ks+d, (k+1)s] (the part of the core x-range common to all Fix poses).
  si12: H = {(0,1),(1,2)}; cell 0102 typing (C14X B2/B3 via C14-FOUND):
     x - f/2 >= s, x + f/2 <= EX, y - f/2 >= 2s, y + f/2 <= EY, f = w - gamma (w^2 - 1), w = cos t + sin t.

Squares are closed; compatibility = disjoint interiors (contact allowed).  A T square of sign sigma and
parameter m = tan(t/2) has exact rational frame (c, sigma a), c = (1-m^2)/(1+m^2), a = 2m/(1+m^2).
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
GAM = V - 4
EX = Fr(172481, 64000)
EY = Fr(147339, 40000)
HALF = Fr(1, 2)
H_SI12 = frozenset({(0, 1), (1, 2)})
H_SI20 = frozenset({(1, 1), (2, 2)})

# atc-pilot tilt grid (PILOT_CONFIG.txt): I_j = [M0 - 1/32 + j/256, ...]
M0 = Fr(497689, 1280000)


M_TOP = Fr(41422, 100000)   # accepted C14 domain cap M (H16W105 / C14 cut), > sqrt2 - 1


def I(j):
    lo = M0 - Fr(1, 32) + Fr(j, 256)
    return (lo, min(lo + Fr(1, 256), M_TOP))


assert D == Fr(3693, 5000) and GAM == Fr(1689, 2500)
assert I(7) == (Fr(492689, 1280000), Fr(497689, 1280000))
assert I(8) == (Fr(497689, 1280000), Fr(502689, 1280000))


def frame(m, sign):
    m = Fr(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sign * a)


def fval(m):
    c, a = frame(m, 1)
    w = c + a
    return w - GAM * (w * w - 1)


def zbox_0102(m_lo, m_hi):
    """Typing box Z(I) of cell 0102 for all m in [m_lo, m_hi] (subset of [0, sqrt2-1]): w increasing there,
    f decreasing in w, so f >= f(w(m_hi)) (Lemma TY of the pilot, re-derived)."""
    if (m_hi + 1) ** 2 < 2:
        fl = fval(m_hi)
    else:  # interval reaches sqrt2 - 1: use w_up = 3363/2378 > sqrt2 (as the pilot)
        wu = Fr(3363, 2378)
        assert wu * wu > 2
        fl = wu - GAM * (wu * wu - 1)
    return ((S + fl / 2, EX - fl / 2), (2 * S + fl / 2, EY - fl / 2))


def anchors(k):
    return (k * S + D, (k + 1) * S)


def hstar(k):
    """Interval containing the k-th coordinate range of EVERY set contained in all Fix token squares of index k
    (tilt 0 poses at the two extreme Fix centres, clipped by the container walls at L = V):
    centre in [ks + s/2, ks + d + s/2] intersected with [1/2, V - 1/2]; intersection of the unit extents."""
    cmin = max(k * S + S / 2, HALF)
    cmax = min(k * S + D + S / 2, V - HALF)
    return (cmax - HALF, cmin + HALF)


M_EPS = Fr(1, 127)   # tan(1/128) <= (1/128)/(1 - (1/128)^2/2) < 1/127, so 2 atan(1/127) > 1/64


def oct_facets(m_lo, m_hi, sign_lo=1, sign_hi=1):
    """Lemma OCT inner octagon K = kappa R_th0 Q  cap  kappa R_th1 Q (centred at 0) for the angle interval between
    the frames frame(m_lo, sign_lo) and frame(m_hi, sign_hi); kappa = (1 + cos Delta)/2.  Returns facets
    (n, h): K = {x : n.x <= h}.  Exact."""
    c0, s0 = frame(m_lo, sign_lo)
    c1, s1 = frame(m_hi, sign_hi)
    cosD = c0 * c1 + s0 * s1
    kap = (1 + cosD) / 2
    out = []
    for (c, s) in ((c0, s0), (c1, s1)):
        for n in ((c, s), (-s, c), (-c, -s), (s, -c)):
            out.append((n, kap / 2))
    return out, kap


def shrink_facets(facets, cbox):
    """Minkowski difference K (-) C for C = [x0,x1]x[y0,y1] (relative centre offsets): n.P <= h + min_C n.z."""
    (x0, x1), (y0, y1) = cbox
    return [(n, h + min(n[0] * x0, n[0] * x1) + min(n[1] * y0, n[1] * y1)) for (n, h) in facets]


def token_inner_facets(k, l):
    """A SOUND inner body of Fix token (k,l): contained in the token square for every pose with core corner in
    the Fix box, unsigned tilt <= 1/64, inside [0,V]^2.  Built as OCT(+-2atan(M_EPS)) shrunk by the centre box
    (centre = core corner + s/2, clipped to [1/2, V-1/2] -- a superset of the true centre range)."""
    fac, _ = oct_facets(M_EPS, M_EPS, -1, 1)
    cx = (max(k * S + S / 2, HALF), min(k * S + D + S / 2, V - HALF))
    cy = (max(l * S + S / 2, HALF), min(l * S + D + S / 2, V - HALF))
    # reference point = (0,0); obstacle square = z + R_tau Q with z in cx x cy: inner body = K (-) (-C)?  No:
    # P in z + R Q for all z  <=>  P - z in K for all z  <=>  n.P <= h + min_z n.z.
    return shrink_facets(fac, (cx, cy))


def facets_to_poly(facets):
    """Vertices (exact) of the bounded convex polygon {x : n.x <= h for all facets}; [] if empty or degenerate."""
    pts = []
    m = len(facets)
    for i in range(m):
        for j in range(i + 1, m):
            (a, h1), (b, h2) = facets[i], facets[j]
            det = a[0] * b[1] - a[1] * b[0]
            if det == 0:
                continue
            x = (h1 * b[1] - a[1] * h2) / det
            y = (a[0] * h2 - h1 * b[0]) / det
            if all(n[0] * x + n[1] * y <= h for (n, h) in facets):
                pts.append((x, y))
    pts = list(set(pts))
    if len(pts) < 3:
        return []
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    import math
    pts.sort(key=lambda p: math.atan2(float(p[1] - cy), float(p[0] - cx)))
    return pts


def band_gaps(holes, axis, k):
    """Tokens guaranteed on every line of the open band C_k of the given axis ('v': lines x=t, column k;
    'h': lines y=t, row k), ordered by anchor.  Returns list of (token, (g,h), gap=[S_{j-1}, E_j]) where
    E_j = greedy top of tokens 1..j stacked from 0, S_j = greedy bottom of tokens j+1..n stacked from V."""
    toks = []
    for l in range(4):
        tok = (k, l) if axis == 'v' else (l, k)
        if tok not in holes:
            toks.append((tok, anchors(l)))
    n = len(toks)
    E = [Fr(0)]
    for (_, (g, h)) in toks:
        E.append(max(E[-1] + 1, h))
    Sx = [V]
    for (_, (g, h)) in reversed(toks):
        Sx.append(min(Sx[-1] - 1, g))
    Sx = list(reversed(Sx))  # Sx[j] for j = 0..n
    out = []
    for j in range(1, n + 1):
        tok, (g, h) = toks[j - 1]
        lo, hi = Sx[j - 1], E[j]
        assert lo <= g < h <= hi, (axis, k, tok, lo, g, h, hi)
        out.append((tok, (g, h), (lo, hi)))
    # windows [E_j, S_j] pairwise disjoint and ordered (used in the rectangle lemma)
    for j in range(n):
        assert Sx[j] < E[j + 1]
    return out, E, Sx


def xrects(holes):
    """Cross rectangles (closed, axis-parallel) of Lemma XR: for each token, one per axis."""
    out = []
    for axis in ('v', 'h'):
        for k in range(4):
            gl, _, _ = band_gaps(holes, axis, k)
            blo, bhi = anchors(k)
            for (tok, _, (lo, hi)) in gl:
                if axis == 'v':
                    out.append((tok, axis, (blo, bhi), (lo, hi)))
                else:
                    out.append((tok, axis, (lo, hi), (blo, bhi)))
    return out


def rect_as_squares(rx, ry):
    """A closed rectangle with ratio <= 2 as the union of two closed axis squares whose interiors cover its
    interior (sides = shorter side).  Returns list of (centre, side)."""
    (x0, x1), (y0, y1) = rx, ry
    wx, wy = x1 - x0, y1 - y0
    if wx == wy:
        return [(((x0 + x1) / 2, (y0 + y1) / 2), wx)]
    if wx < wy:
        assert wy < 2 * wx
        return [((x0 + wx / 2, y0 + wx / 2), wx), ((x0 + wx / 2, y1 - wx / 2), wx)]
    assert wx < 2 * wy
    return [((x0 + wy / 2, y0 + wy / 2), wy), ((x1 - wy / 2, y0 + wy / 2), wy)]


# ------------------------------------------------------------------ polygons and exact SAT
def square_poly(cx, cy, c, sn, side=Fr(1)):
    h = Fr(side) / 2
    out = []
    for a, b in ((h, h), (-h, h), (-h, -h), (h, -h)):
        out.append((cx + c * a - sn * b, cy + sn * a + c * b))
    return out


def rect_poly(rx, ry):
    (x0, x1), (y0, y1) = rx, ry
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def edge_normals(P):
    out = []
    n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        out.append((y2 - y1, x1 - x2))
    return out


def proj(P, nrm):
    vals = [nrm[0] * x + nrm[1] * y for (x, y) in P]
    return min(vals), max(vals)


def interiors_meet(P, Q):
    """Exact: int(conv P) and int(conv Q) intersect (both with nonempty interior) iff no edge normal of
    either weakly separates them."""
    for nrm in edge_normals(P) + edge_normals(Q):
        a0, a1 = proj(P, nrm)
        b0, b1 = proj(Q, nrm)
        if a1 <= b0 or b1 <= a0:
            return False
    return True


def inside_box(P, bx, by):
    return all(bx[0] <= x <= bx[1] and by[0] <= y <= by[1] for (x, y) in P)
