# exact_sep.py -- exact separation oracle for the class LP, built on the S8 path-A engine (copied, read-only use)
import sys, os, math
from fractions import Fraction as Fr
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
from engine_a import Engine, envelope_poly


def int_weights(w, scale):
    return np.floor(np.maximum(w, 0) * scale).astype(np.int64)


class ExactSep:
    def __init__(self, des, w_int):
        D = des.D
        LD = des.Lc * D
        assert LD.denominator == 1
        pts = []
        for (x, y) in des.sites:
            X, Y = x * D, y * D
            assert X.denominator == 1 and Y.denominator == 1
            pts.append((X.numerator, Y.numerator))
        S = dict(D=D, LD=LD.numerator, pts=pts)
        images = []
        for im in des.images:
            wv = int(w_int[des.orbit_index[im[0]]])
            images.append((im[0], im[1], im[2], im[3], im[4], tuple(frozenset(W) for W in im[5]), wv))
        self.des = des
        self.w_int = np.asarray(w_int, np.int64)
        self.M = int(sum(int(a) * int(b) for a, b in zip(des.Mo.astype(np.int64), self.w_int)))
        self.eng = Engine(S, images)

    def box_min(self, row, box=None):
        """exact min over envelope [r, L-r]^2 intersected with box (container coords); returns
        (min, centre float (x,y), exact centre (Fr,Fr)) or (None,..) if empty."""
        des = self.des
        L = des.Lc
        poly = envelope_poly(row['r'], L, box=None if box is None else tuple(Fr(v) for v in box))
        if poly is None:
            return None, None, None
        m, info = self.eng.min_over_polys(row['t'], row['B'], [poly])
        slab, cell = info['argmin'][0]
        xg, yg, G = info['xg'], info['yg'], info['G']
        # a point in the INTERIOR of (argmin cell) meet (envelope polygon), exact: clip the cell rectangle
        rect = [(xg[slab], yg[cell]), (xg[slab + 1], yg[cell]), (xg[slab + 1], yg[cell + 1]), (xg[slab], yg[cell + 1])]
        pg = convex_ccw(G['polys'][0])
        cl = clip_exact(rect, pg)
        assert len(cl) >= 3, 'argmin cell does not meet the envelope'
        us = sum(Fr(p[0]) for p in cl) / len(cl)
        vs = sum(Fr(p[1]) for p in cl) / len(cl)
        sc = 2 * self.eng.S['D'] * G['m'] * G['R']
        u, v = us / sc, vs / sc
        C, Sn, R = G['C'], G['S'], G['R']
        X = (C * u - Sn * v) / R
        Y = (Sn * u + C * v) / R
        cx, cy = X + L / 2, Y + L / 2
        return int(m[0]), (float(cx), float(cy)), (cx, cy)


def convex_ccw(pts):
    P = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def clip_exact(poly, clipper):
    """Sutherland-Hodgman with exact rationals; clipper convex ccw; keeps boundary (closed clip)."""
    out = [(Fr(x), Fr(y)) for (x, y) in poly]
    n = len(clipper)
    for k in range(n):
        ax, ay = clipper[k]; bx, by = clipper[(k + 1) % n]
        inp, out = out, []
        if not inp:
            break
        def side(p):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        for i in range(len(inp)):
            P, Q = inp[i], inp[(i + 1) % len(inp)]
            sp, sq = side(P), side(Q)
            if sp >= 0:
                out.append(P)
            if (sp > 0 and sq < 0) or (sp < 0 and sq > 0):
                t = Fr(sp) / (sp - sq)
                out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    # drop duplicate consecutive points
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def quarter_boxes(Lc, k=2):
    """k x k boxes covering the quarter [0, L/2]^2 (enough by the C4 rotation symmetry of the charge)."""
    h = Fr(Lc) / 2
    out = []
    for i in range(k):
        for j in range(k):
            out.append((h * i / k, h * (i + 1) / k, h * j / k, h * (j + 1) / k))
    return out
