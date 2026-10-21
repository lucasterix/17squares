"""te_check.py -- exact fixed-angle translation elimination (Lemma TE) on the Lemma XR obstacles
(Team A run 20260924-16, consumer-design).  Own code, Fractions only.  SMALL design check, measure-zero tilts.

Lemma TE (REPORT 3.4; the fixed-angle case of the line-pair argument of FREE-SQUARE-Q4, proved independently):
for a compact convex polygon K (fixed orientation), compact convex obstacles O_j and a compact convex window W,
   F = {z in W : int(z+K) and int(O_j) are disjoint for all j}
is nonempty iff some intersection point of two non-parallel edge lines of W and of the polygons P_j = O_j + (-K)
lies in F.  (F is a finite union of compact convex polygons W cap (one closed outer half-plane per P_j); a nonempty
one has an extreme point where two independent constraint lines are active.)

Checks, for the si12 pair type (0102,0102;-,-), one T square of sign -1 at the two ENDPOINT tilts of I_8:
 TE1 window W_LR = [21/10, EX - f/2] x [2s + f/2, EY - f/2] (the lower-right end of the diagonal channel,
     inside the typing box of that tilt): F = empty (exact), i.e. no centre there avoids all 28 XR rectangles.
 TE2 the full typing box: F nonempty, with an exact feasible centre (control: the method is not vacuous).
 TE4 MUTATION: removing the two rectangles of token (2,2) must open the window (non-vacuity).
 TE3 POSITIVE CONTROL: for the nine actual si20 packings, the actual T centre lies in F computed with the si20
     XR rectangles over a small window around it (the method must never exclude an actual configuration).
Usage: /opt/homebrew/bin/python3 te_check.py   -> TE CHECK PASS / FAIL
"""
import json
from fractions import Fraction as Fr

import geom_cd as g
from xr_check import PACK_FILES

ok = True


def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    ok = ok and cond


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def facets(poly):
    """counter-clockwise polygon -> list of (n, h) with poly = {z : n.z <= h}, n outward."""
    out = []
    k = len(poly)
    for i in range(k):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % k]
        n = (y2 - y1, x1 - x2)
        out.append((n, n[0] * x1 + n[1] * y1))
    return out


def cspace(obs_poly, K):
    return facets(hull([(o[0] - k[0], o[1] - k[1]) for o in obs_poly for k in K]))


def in_F(z, Wf, Pf):
    if any(n[0] * z[0] + n[1] * z[1] > h for (n, h) in Wf):
        return False
    for fac in Pf:  # z must not be in the open polygon: some facet with n.z >= h
        if all(n[0] * z[0] + n[1] * z[1] < h for (n, h) in fac):
            return False
    return True


def te_decide(K, obstacles, W):
    """exact Lemma TE decision; returns a feasible centre or None."""
    Wf = facets(W)
    # prune obstacles whose C-space polygon misses W's bounding box entirely (exact, conservative)
    xs, ys = [p[0] for p in W], [p[1] for p in W]
    Pf, lines = [], [f for f in Wf]
    for O in obstacles:
        fac = cspace(O, K)
        verts = [(o[0] - k[0], o[1] - k[1]) for o in O for k in K]
        if max(v[0] for v in verts) <= min(xs) or min(v[0] for v in verts) >= max(xs) or \
           max(v[1] for v in verts) <= min(ys) or min(v[1] for v in verts) >= max(ys):
            continue
        Pf.append(fac)
        lines += fac
    for i in range(len(lines)):
        (a, h1) = lines[i]
        for j in range(i + 1, len(lines)):
            (b, h2) = lines[j]
            det = a[0] * b[1] - a[1] * b[0]
            if det == 0:
                continue
            z = ((h1 * b[1] - a[1] * h2) / det, (a[0] * h2 - h1 * b[0]) / det)
            if in_F(z, Wf, Pf):
                return z
    return None


def box_poly(bx, by):
    return [(bx[0], by[0]), (bx[1], by[0]), (bx[1], by[1]), (bx[0], by[1])]


def main():
    R12 = [g.rect_poly(rx, ry) for (_, _, rx, ry) in g.xrects(g.H_SI12)]
    lo, hi = g.I(8)
    for m in (lo, hi):
        c, a = g.frame(m, -1)
        K = g.square_poly(Fr(0), Fr(0), c, a)
        f = g.fval(m)
        zx = (g.S + f / 2, g.EX - f / 2)
        zy = (2 * g.S + f / 2, g.EY - f / 2)
        W = box_poly((Fr(21, 10), zx[1]), zy)
        z = te_decide(K, R12, W)
        check(z is None, "TE1 m=%s: lower-right window x >= 21/10 of the typing box has NO XR-feasible centre" % m)
        z = te_decide(K, R12, box_poly(zx, zy))
        check(z is not None, "TE2 m=%s: full typing box has an exact XR-feasible centre %s" % (
            m, None if z is None else "(%.6f, %.6f)" % (float(z[0]), float(z[1]))))
    # TE4 mutation: without the two rectangles of token (2,2) the lower-right window must open (non-vacuity)
    R12m = [g.rect_poly(rx, ry) for (tok, _, rx, ry) in g.xrects(g.H_SI12) if tok != (2, 2)]
    c, a = g.frame(hi, -1)
    K = g.square_poly(Fr(0), Fr(0), c, a)
    f = g.fval(hi)
    zx = (g.S + f / 2, g.EX - f / 2)
    zy = (2 * g.S + f / 2, g.EY - f / 2)
    z = te_decide(K, R12m, box_poly((Fr(21, 10), zx[1]), zy))
    check(z is not None, "TE4 mutation (token (2,2) rectangles removed) opens the window: centre %s" % (
        None if z is None else "(%.6f, %.6f)" % (float(z[0]), float(z[1]))))
    # TE3 positive control on actual packings (si20 rectangles), window of half-width 1/1000 around the centre
    R20 = [g.rect_poly(rx, ry) for (_, _, rx, ry) in g.xrects(g.H_SI20)]
    n_ok = 0
    n_all = 0
    for fpath in PACK_FILES:
        w = json.load(open(fpath))
        for i in range(2):
            m = Fr(w['m'][i])
            c, a = g.frame(m, w['signs'][i])
            K = g.square_poly(Fr(0), Fr(0), c, a)
            x, y = Fr(w['T'][i][0]), Fr(w['T'][i][1])
            e = Fr(1, 1000)
            z = te_decide(K, R20, box_poly((x - e, x + e), (y - e, y + e)))
            n_all += 1
            # the actual centre itself must be feasible (checked directly) and the window must not be excluded
            Pf = [cspace(O, K) for O in R20]
            direct = in_F((x, y), facets(box_poly((x - e, x + e), (y - e, y + e))), Pf)
            if z is not None and direct:
                n_ok += 1
    check(n_ok == n_all, "TE3 actual si20 packings: %d/%d actual T centres XR-feasible and windows not excluded" % (
        n_ok, n_all))
    print("TE CHECK PASS" if ok else "TE CHECK FAIL")


if __name__ == "__main__":
    main()
