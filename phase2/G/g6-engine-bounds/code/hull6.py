"""
(hc) disjunctive hull cuts -- the LP form of the chain idea (f).
For an undecided pair p the packings of the node satisfy Delta_p in rect(p) cap U_{k in F_p} H_k (F_p = box-feasible
faces, H_k = {n_k.Delta >= h_k - tol}); hence Delta_p lies in the convex hull of that union, a polygon.  Its facets
that are not sides of rect(p) are valid linear inequalities a.(c_j - c_i) >= b for every packing of the node region
(proof: tex, Proposition hull).  Cutting-plane loop: LP point -> most violated hull facet per pair -> rows -> LP.
The directional chain arcs m_p of (f) are exactly the support values of these polygons, so the LP with all hull
facets implies every chain bound whose directions are hull-facet normals, and combines directions.
"""
import numpy as np
from numba import njit
from engine6 import _pair_rect, TOL_FEAS


@njit(cache=True)
def _poly_pts(xl, xu, yl, yu, nx, ny, h, px, py, k0):
    k = k0
    for a in range(4):
        X = xl if (a & 1) == 0 else xu
        Y = yl if (a & 2) == 0 else yu
        if nx * X + ny * Y >= h:
            px[k] = X; py[k] = Y; k += 1
    if ny != 0.0:
        for X in (xl, xu):
            Y = (h - nx * X) / ny
            if Y >= yl and Y <= yu:
                px[k] = X; py[k] = Y; k += 1
    if nx != 0.0:
        for Y in (yl, yu):
            X = (h - ny * Y) / nx
            if X >= xl and X <= xu:
                px[k] = X; py[k] = Y; k += 1
    return k


@njit(cache=True)
def _cross(ox, oy, ax, ay, bx, by):
    return (ax - ox) * (by - oy) - (ay - oy) * (bx - ox)


@njit(cache=True)
def _hull(px, py, m, hx, hy):
    """Andrew monotone chain; returns number of hull vertices (CCW) written to hx, hy."""
    idx = np.argsort(px[:m] + 1e-12 * py[:m])
    # stable lexicographic sort by (x, y)
    xs = px[:m][idx].copy(); ys = py[:m][idx].copy()
    for a in range(1, m):
        b = a
        while b > 0 and (xs[b - 1] > xs[b] or (xs[b - 1] == xs[b] and ys[b - 1] > ys[b])):
            tx = xs[b]; xs[b] = xs[b - 1]; xs[b - 1] = tx
            ty = ys[b]; ys[b] = ys[b - 1]; ys[b - 1] = ty
            b -= 1
    k = 0
    for a in range(m):
        while k >= 2 and _cross(hx[k - 2], hy[k - 2], hx[k - 1], hy[k - 1], xs[a], ys[a]) <= 1e-15:
            k -= 1
        hx[k] = xs[a]; hy[k] = ys[a]; k += 1
    t = k + 1
    for a in range(m - 2, -1, -1):
        while k >= t and _cross(hx[k - 2], hy[k - 2], hx[k - 1], hy[k - 1], xs[a], ys[a]) <= 1e-15:
            k -= 1
        hx[k] = xs[a]; hy[k] = ys[a]; k += 1
    return k - 1


@njit(cache=True)
def _hull_cuts(lo, hi, xv, n, status, pf_start, f_i, f_j, f_nx, f_ny, f_h, sameclass, tol_feas, viol_tol,
               out_p, out_ax, out_ay, out_b, px, py, hx, hy):
    """for every undecided pair: hull of the feasible face pieces; the most violated non-rect facet at the LP point
    xv (if violated by > viol_tol) is written out.  returns the number of cuts (or -1 if some pair has no piece)."""
    NP = status.shape[0]
    nc = 0
    for p in range(NP):
        if status[p] != 0:
            continue
        i = f_i[pf_start[p]]
        j = f_j[pf_start[p]]
        xl, xu, yl, yu = _pair_rect(lo, hi, n, i, j, sameclass[p])
        m = 0
        for f in range(pf_start[p], pf_start[p + 1]):
            m = _poly_pts(xl, xu, yl, yu, f_nx[f], f_ny[f], f_h[f] - tol_feas, px, py, m)
        if m == 0:
            return -1
        if m < 3:
            continue
        k = _hull(px, py, m, hx, hy)
        if k < 3:
            continue
        dx = xv[j] - xv[i]
        dy = xv[n + j] - xv[n + i]
        best = viol_tol
        bax = 0.0; bay = 0.0; bb = 0.0
        found = False
        for e in range(k):
            x1 = hx[e]; y1 = hy[e]
            x2 = hx[(e + 1) % k]; y2 = hy[(e + 1) % k]
            ax = -(y2 - y1); ay = x2 - x1          # inner normal of a CCW polygon
            nrm = (ax * ax + ay * ay) ** 0.5
            if nrm < 1e-12:
                continue
            ax /= nrm; ay /= nrm
            # skip rect sides (implied by the box)
            if (abs(ay) < 1e-12 and (abs(x1 - xl) < 1e-12 or abs(x1 - xu) < 1e-12)) or \
               (abs(ax) < 1e-12 and (abs(y1 - yl) < 1e-12 or abs(y1 - yu) < 1e-12)):
                continue
            b = ax * x1 + ay * y1
            v = b - (ax * dx + ay * dy)
            if v > best:
                best = v; bax = ax; bay = ay; bb = b; found = True
        if found:
            out_p[nc] = p; out_ax[nc] = bax; out_ay[nc] = bay; out_b[nc] = bb - 1e-9
            nc += 1
    return nc
