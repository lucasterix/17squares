"""adv_poly.py -- second, structurally different exact computation of the strip projections at a
single tau (worker rti-flow-adv; point mode only, constants in K).

Method (NEW_ROUTES.tex, first of the two finite computations): the complement of an open octagon
is the union of its 8 closed exterior half-planes {n.p >= d}.  Hence
    E_b cap ([xa, xb] x [ylo, yhi]) = union over choices (e_1, ..., e_m) of one exterior half-plane
    per relevant octagon of the convex polygons  R cap H_1(e_1) cap ... cap H_m(e_m),
R the closed rectangle.  Each polygon is built by exact convex clipping (closed half-planes;
degenerate polygons -- segments and points -- are kept) in a depth-first search that prunes empty
polygons; its y-projection is [min y, max y] over its vertices.  Y = union of these intervals
(merged).  No critical-height set, no sweep, no midpoint tests are used.
"""
from adv_geo import J, Oct, lt, le, jmax, jmin
import adv_geo as G


def clip(poly, n, d):
    """closed convex polygon (vertex list, CCW or degenerate) cap {n.p >= d}."""
    if not poly:
        return []
    vals = [p[0] * n[0] + p[1] * n[1] - d for p in poly]
    sg = [v.sign() for v in vals]
    if all(s >= 0 for s in sg):
        return poly
    if all(s < 0 for s in sg):
        return []
    out = []
    m = len(poly)
    for i in range(m):
        P, Q = poly[i], poly[(i + 1) % m]
        sp, sq = sg[i], sg[(i + 1) % m]
        if sp >= 0:
            out.append(P)
        if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
            vp, vq = vals[i], vals[(i + 1) % m]
            t = vp / (vp - vq)  # constant (point mode)
            out.append((P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t))
    return out


def projection_poly(xa, xb, ylo, yhi, octs_all):
    if lt(xb, xa) or lt(yhi, ylo):
        return []
    octs = [o for o in octs_all if lt(o.xmin(), xb) and lt(xa, o.xmax())]
    R = [(xa, ylo), (xb, ylo), (xb, yhi), (xa, yhi)]
    ivs = []

    def dfs(k, poly):
        if not poly:
            return
        if k == len(octs):
            ys = [p[1] for p in poly]
            lo = ys[0]
            hi = ys[0]
            for y in ys[1:]:
                lo = jmin(lo, y)
                hi = jmax(hi, y)
            ivs.append((lo, hi))
            return
        for (n, d) in octs[k].cons:
            dfs(k + 1, clip(poly, n, d))
    dfs(0, R)
    ivs.sort(key=lambda t: float(t[0]))
    # exact merge (sort by float only proposes; merging checks exactly)
    ivs2 = []
    for s, e in ivs:
        ivs2.append((s, e))
    # exact insertion sort by left end
    srt = []
    for iv in ivs2:
        pos = len(srt)
        while pos > 0 and lt(iv[0], srt[pos - 1][0]):
            pos -= 1
        srt.insert(pos, iv)
    merged = []
    for s, e in srt:
        if merged and le(s, merged[-1][1]):
            if lt(merged[-1][1], e):
                merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    return merged


def analyse_poly(L, obstacles, a, b, alpha=0, beta=0):
    half = b / 2
    ylo, yhi = half, L - half
    alpha, beta = J(alpha), J(beta)
    octV = [Oct(zx, zy, c, s, a, b) for (zx, zy, c, s) in obstacles]
    octH = [Oct(zy, zx, s, c, a, b) for (zx, zy, c, s) in obstacles]
    SV = G.strips(alpha, b, ylo, yhi)
    SH = G.strips(beta, b, ylo, yhi)
    Y = [projection_poly(jmax(x0, ylo), jmin(x1, yhi), ylo, yhi, octV) for (x0, x1) in SV]
    X = [projection_poly(jmax(y0, ylo), jmin(y1, yhi), ylo, yhi, octH) for (y0, y1) in SH]
    return Y, X


def same_comps(A, B):
    if len(A) != len(B):
        return False
    return all((s1 - s2).sign() == 0 and (e1 - e2).sign() == 0 for (s1, e1), (s2, e2) in zip(A, B))
