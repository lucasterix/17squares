"""Exact constructions of the new regions of VOID2.tex on a given exact packing:
inner-corner regions K (Lemma IC) and sealed wedge pockets Pi (Lemma SP / Corollary TW).
All arithmetic in Fractions."""
from fractions import Fraction as F
from sv2_kernel import (verts, SC, tan_tilt, area, clip, inter_area, inside_convex, ccw)


# ----------------------------------------------------------------------------- Lemma IC
def inscribed_box(q):
    """axis box [x2, x3] x [y2, y3] (2nd/3rd order statistics of the vertex coordinates) of a near-axis
    square; returned only after exact verification that its four corners lie in the square."""
    P = verts(q)
    xs = sorted(p[0] for p in P)
    ys = sorted(p[1] for p in P)
    x0, x1, y0, y1 = xs[1], xs[2], ys[1], ys[2]
    box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    assert all(inside_convex(c, P) for c in box), 'inscribed box not inside the square'
    return x0, x1, y0, y1


def corner_setup(sq, i1, i2, sx, sy):
    """Corner formed by flat square i1 (flat edge facing +local x) and flat square i2 (flat edge facing
    +local y).  Local coordinates: x = sx (X - cx), y = sy (Y - cy), sx, sy in {+1,-1}.
    Returns the exact data of Lemma IC: c, R1 = [-w1,0]x[beta,p], R2 = [alpha,q]x[-w2,0] (local),
    and alpha*, beta* (margins that keep the flat squares themselves out of the box)."""
    q1 = next(q for q in sq if q['i'] == i1)
    q2 = next(q for q in sq if q['i'] == i2)
    b1 = inscribed_box(q1)
    b2 = inscribed_box(q2)
    # corner x from R1's facing side, corner y from R2's facing side
    cx = b1[1] if sx == 1 else b1[0]
    cy = b2[3] if sy == 1 else b2[2]

    def loc(p):
        return (sx * (p[0] - cx), sy * (p[1] - cy))

    def rect_local(b):
        pts = [loc((b[0], b[2])), loc((b[1], b[3]))]
        return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))
    r1 = rect_local(b1)
    r2 = rect_local(b2)
    assert r1[1] == 0 and r2[3] == 0
    w1, beta, p = -r1[0], r1[2], r1[3]
    alpha, qq, w2 = r2[0], r2[1], -r2[2]
    # margins: the flat squares must not meet the open box (alpha*, q) x (beta*, p)
    xmax1 = max(loc(v)[0] for v in verts(q1))
    ymax2 = max(loc(v)[1] for v in verts(q2))
    alpha_s = max(alpha, xmax1, F(0))
    beta_s = max(beta, ymax2, F(0))
    return dict(c=(cx, cy), sx=sx, sy=sy, loc=loc, glob=lambda z: (cx + sx * z[0], cy + sy * z[1]),
                w1=w1, beta=beta, p=p, alpha=alpha, q=qq, w2=w2, alpha_s=alpha_s, beta_s=beta_s,
                flat=(i1, i2))


def ic_region(cs, S, C):
    """K = {x > alpha*, y > beta*} cap Tri(t0) cap Tri(pi/2 - t0), sin t0 = S, cos t0 = C (S < C),
    in global coordinates, after exact verification of the hypotheses of Lemma IC (window
    Phi = [t0, pi/2 - t0])."""
    assert S * S + C * C == 1 and 0 < S < C
    a, b = cs['alpha_s'], cs['beta_s']
    # Lemma IC side conditions (phi1 = t0, phi2 = pi/2 - t0): p >= cos phi1, q >= sin phi2 = cos t0,
    # alpha <= sin phi1 = S, beta <= cos phi2 = S, beta tan(phi2) <= w1, alpha cot(phi1) <= w2,
    # alpha sin + beta cos < 1 on the window (implied by alpha, beta <= S < 1/2... checked directly)
    assert cs['p'] >= C and cs['q'] >= C
    assert 0 <= a <= S and 0 <= b <= S
    assert b * C / S <= cs['w1'] and a * C / S <= cs['w2']
    assert a * C + b * C < 1
    Pp = S * C / (S + C)
    K0 = [(F(0), F(0)), (S, F(0)), (Pp, Pp), (F(0), S)]
    # clip by x >= a, y >= b
    from sv2_kernel import halfplane_clip
    K = halfplane_clip(K0, F(-1), F(0), -a)
    K = halfplane_clip(K, F(0), F(-1), -b)
    Kg = ccw([cs['glob'](z) for z in K])
    return Kg, area(Kg), area(K0)


def box_global(cs):
    pts = [cs['glob']((cs['alpha_s'], cs['beta_s'])), cs['glob']((cs['q'], cs['p']))]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ic_min_tilt(sq, cs):
    """squares meeting the open box B* (positive-area intersection) and the smallest tan tilt among them;
    the flat squares must not meet B*."""
    B = box_global(cs)
    meet = [q for q in sq if inter_area(verts(q), B) > 0]
    assert all(q['i'] not in cs['flat'] for q in meet), 'flat square meets the corner box'
    return B, meet, min(tan_tilt(q) for q in meet)


# ----------------------------------------------------------------------------- Lemma SP / TW
def tw_pocket(sq, iY, kY, iX, eX, toward, a_frac, b):
    """Wedge pocket at the near-contact of vertex kY of square iY with edge eX of square iX.
    toward = +1/-1: the wedge on the side of increasing/decreasing edge parameter.
    a_frac in (0,1]: p1 = q0 + a_frac * (end - q0) along X's edge towards that end.
    b in (0,1]: p2 = v + b f along Y's edge f at v that heads the same way.
    Returns dict with the quadrilateral Pi = [q0, p1, p2, v], openings and the SP bound."""
    X = next(q for q in sq if q['i'] == iX)
    Y = next(q for q in sq if q['i'] == iY)
    PX, PY = verts(X), verts(Y)
    A, B = PX[eX], PX[(eX + 1) % 4]
    d = (B[0] - A[0], B[1] - A[1])
    assert d[0] * d[0] + d[1] * d[1] == 1
    v = PY[kY]
    t = (v[0] - A[0]) * d[0] + (v[1] - A[1]) * d[1]
    assert 0 < t < 1
    q0 = (A[0] + t * d[0], A[1] + t * d[1])
    end = B if toward == 1 else A
    p1 = (q0[0] + a_frac * (end[0] - q0[0]), q0[1] + a_frac * (end[1] - q0[1]))
    dd = d if toward == 1 else (-d[0], -d[1])
    fs = [(PY[(kY + 1) % 4][0] - v[0], PY[(kY + 1) % 4][1] - v[1]),
          (PY[(kY - 1) % 4][0] - v[0], PY[(kY - 1) % 4][1] - v[1])]
    f = max(fs, key=lambda f: f[0] * dd[0] + f[1] * dd[1])
    cosd = f[0] * dd[0] + f[1] * dd[1]
    assert 0 < cosd < 1
    p2 = (v[0] + b * f[0], v[1] + b * f[1])
    Pi = ccw([q0, p1, p2, v])
    g2 = (v[0] - q0[0]) ** 2 + (v[1] - q0[1]) ** 2
    m2 = (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2
    ar = area(Pi)
    cov = (m2 + g2) / 4
    # hypotheses of Lemma SP
    assert m2 < 1 and g2 < 1
    assert ar + cov < 1
    assert inter_area(PX, Pi) == 0 and inter_area(PY, Pi) == 0
    # convexity (4 distinct vertices, strictly convex) -- the kernel's clip assumes convex polygons
    n = len(Pi)
    assert n == 4 and all(
        (Pi[(k + 1) % n][0] - Pi[k][0]) * (Pi[(k + 2) % n][1] - Pi[k][1])
        - (Pi[(k + 1) % n][1] - Pi[k][1]) * (Pi[(k + 2) % n][0] - Pi[k][0]) > 0 for k in range(n))
    return dict(name=f'W{iY}.{kY}/{iX}.{eX}{"+" if toward == 1 else "-"}', poly=Pi, area=ar, cov=cov,
                m2=m2, g2=g2, cosd=cosd, a=a_frac * abs(t if toward == -1 else 1 - t), b=b,
                owners=(iX, iY))


# ----------------------------------------------------------------------------- Theorem 3, signed window
def local_orientation(q, cs):
    """(cos phi, sin phi) of the square q in the corner frame of cs: the edge normal with both components
    > 0 after the map x -> sx x, y -> sy y.  Exact; asserts that q has no axis-parallel edge."""
    c, s = cs['sx'] * q['c'], cs['sy'] * q['s']
    cands = [(c, s), (-c, -s), (-s, c), (s, -c)]
    pos = [v for v in cands if v[0] > 0 and v[1] > 0]
    assert len(pos) == 1, 'square with an axis-parallel edge meets the corner box'
    return pos[0]


def ic_region_window(sq, cs):
    """Theorem 3 with the signed window [phi1, phi2] = [min, max] of the orientations (in the corner frame)
    of the squares meeting the open box (alpha*, q) x (beta*, p).  Verifies the hypotheses of Lemma 1
    exactly and returns (K in global coordinates, |K|, window, squares meeting the box)."""
    B, meet, _ = ic_min_tilt(sq, cs)
    ors = [local_orientation(q, cs) for q in meet]
    c1, s1 = min(ors, key=lambda v: v[1] / v[0])      # smallest phi
    c2, s2 = max(ors, key=lambda v: v[1] / v[0])      # largest phi
    a, b = cs['alpha_s'], cs['beta_s']
    assert cs['p'] >= c1 and cs['q'] >= s2                    # (a)
    assert 0 <= a <= s1 and 0 <= b <= c2                      # (b)
    assert b * s2 / c2 <= cs['w1'] and a * c1 / s1 <= cs['w2']  # (c)
    assert a + b < 1                                          # (d)
    from sv2_kernel import halfplane_clip
    box = [(a, b), (cs['q'], b), (cs['q'], cs['p']), (a, cs['p'])]
    K = halfplane_clip(halfplane_clip(box, c1, s1, s1 * c1), c2, s2, s2 * c2)
    Kg = ccw([cs['glob'](z) for z in K])
    return Kg, area(Kg), ((c1, s1), (c2, s2)), meet
