"""v2_geom.py -- exact (Fraction) geometry for consumer-design-v2 (Team A run 20260924-18).

Own code, Python standard library only.  Nothing is imported from any other worker directory.
Constants are re-derived from C14-FOUND / ATC conventions and cross-checked (by value, in v2_check.py)
against the numbers quoted in the run-16 consumer-design report and its non-author check.

Conventions.  Squares are closed; admissible = interiors disjoint, boundary contact allowed.
A square of sign sigma and half-angle parameter m = tan(t/2), t in [0, pi/4], has the exact rational frame
(c, sigma*a), c = (1-m^2)/(1+m^2), a = 2m/(1+m^2); its unsigned tilt is t and w(t) = cos t + sin t = c + a.

si12 = C14 class with constant hole set H = {(0,1),(1,2)} at L <= V.  Fourteen tokens (k,l) not in H have
tilt <= 1/64 and (Fix, C14-FOUND) lower-left core corner in [ks, ks+d] x [ls, ls+d]; the axis core has side s
and is concentric with the token, so the token centre lies in X_k x X_l,
    X_k = [max(ks + s/2, w/2), min(ks + d + s/2, L - w/2)],  w = width of the token (>= 1).
Cell-0102 typing of an exceptional square (C14X B2/B3 via C14-FOUND):
    x - f/2 >= s, x + f/2 <= EX, y - f/2 >= 2s, y + f/2 <= EY,  f = w - gamma (w^2 - 1).
"""
from fractions import Fraction as Fr

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
GAM = V - 4
EX = Fr(172481, 64000)
EY = Fr(147339, 40000)
HALF = Fr(1, 2)
L0 = Fr(4675, 1000)          # smallest container side used for completions (L0 < U)
H_SI12 = frozenset({(0, 1), (1, 2)})
TOKENS = [(k, l) for k in range(4) for l in range(4) if (k, l) not in H_SI12]
M0 = Fr(497689, 1280000)
EPS = Fr(1, 64)

assert D == Fr(3693, 5000) and GAM == Fr(1689, 2500)


def I(j):
    lo = M0 - Fr(1, 32) + Fr(j, 256)
    return (lo, lo + Fr(1, 256))


assert I(7) == (Fr(492689, 1280000), Fr(497689, 1280000))
assert I(8) == (Fr(497689, 1280000), Fr(502689, 1280000))

# INNERWIT78 (run 16), both of sign -1
W_M = [Fr(388093, 1000000), Fr(502689, 1280000)]
W_Z = [(Fr(2143266, 1000000), Fr(3105171, 1000000)), (Fr(1408515, 1000000), Fr(2392746, 1000000))]
W_BOX = [7, 8]


def frame(m, sign):
    m = Fr(m)
    c = (1 - m * m) / (1 + m * m)
    a = 2 * m / (1 + m * m)
    return (c, sign * a)


def wval(m):
    c, a = frame(m, 1)
    return c + a


def fval(m):
    w = wval(m)
    return w - GAM * (w * w - 1)


def centre_range(k, L, w=Fr(1)):
    lo = max(k * S + S / 2, w / 2)
    hi = min(k * S + D + S / 2, L - w / 2)
    assert lo <= hi
    return (lo, hi)


def square_poly(cx, cy, c, sn, side=Fr(1)):
    h = Fr(side) / 2
    return [(cx + c * p - sn * q, cy + sn * p + c * q) for (p, q) in ((h, h), (-h, h), (-h, -h), (h, -h))]


def rect_poly(rx, ry):
    (x0, x1), (y0, y1) = rx, ry
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def edge_normals(P):
    n = len(P)
    return [(P[(i + 1) % n][1] - P[i][1], P[i][0] - P[(i + 1) % n][0]) for i in range(n)]


def proj(P, nrm):
    v = [nrm[0] * x + nrm[1] * y for (x, y) in P]
    return min(v), max(v)


def sat_sep(P, Q):
    """Largest weak-separation value over the edge normals of P and Q (not normalised; sign is exact):
    >= 0  iff  interiors disjoint (convex polygons with nonempty interior)."""
    best = None
    for nrm in edge_normals(P) + edge_normals(Q):
        a0, a1 = proj(P, nrm)
        b0, b1 = proj(Q, nrm)
        nn = nrm[0] * nrm[0] + nrm[1] * nrm[1]
        for g in (b0 - a1, a0 - b1):
            # normalise sign-preservingly: g*|g| / nn  (monotone in the Euclidean gap)
            v = g * abs(g) / nn
            if best is None or v > best:
                best = v
    return best


def interiors_disjoint(P, Q):
    return sat_sep(P, Q) >= 0


def inside(P, L):
    return all(0 <= x <= L and 0 <= y <= L for (x, y) in P)


def hstar(k, L):
    """Coordinate interval of the intersection of all tilt-0 Fix token squares of index k in [0,L]^2."""
    lo, hi = centre_range(k, L)
    return (hi - HALF, lo + HALF)


def anchors(k):
    return (k * S + D, (k + 1) * S)


def xrects(holes, L=V):
    """Lemma XR rectangles (run 16), recomputed here: per band, greedy stacking from both walls."""
    out = []
    for axis in ('v', 'h'):
        for k in range(4):
            toks = []
            for l in range(4):
                tok = (k, l) if axis == 'v' else (l, k)
                if tok not in holes:
                    toks.append((tok, anchors(l)))
            E = [Fr(0)]
            for (_, (g, h)) in toks:
                E.append(max(E[-1] + 1, h))
            Sx = [L]
            for (_, (g, h)) in reversed(toks):
                Sx.append(min(Sx[-1] - 1, g))
            Sx = list(reversed(Sx))
            blo, bhi = anchors(k)
            for j, (tok, (g, h)) in enumerate(toks, start=1):
                lo, hi = Sx[j - 1], E[j]
                if axis == 'v':
                    out.append((tok, axis, (blo, bhi), (lo, hi)))
                else:
                    out.append((tok, axis, (lo, hi), (blo, bhi)))
    return out


def rel_frame(f1, f2):
    """(cos, sin) of the relative rotation between two exact frames."""
    (c1, s1), (c2, s2) = f1, f2
    return (c1 * c2 + s1 * s2, s1 * c2 - c1 * s2)


def w_rel(f1, f2):
    """w(d_T(alpha,beta)) = |cos(alpha-beta)| + |sin(alpha-beta)| (exact for rational frames)."""
    c, s = rel_frame(f1, f2)
    return abs(c) + abs(s)
