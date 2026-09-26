# exact.py -- g9: exact per-cell minimum charge (PATH A = S8 engine_a, copied unmodified to s8copy/).
#
# For a Design (unit parents, container [0,T]^2) with integer orbit weights, an interval row of the chain and
# a list of closed axis boxes (cells), computes for every box
#     min over centres c in (box  cap  envelope_I) of F(core_I(c))       (exact integer; None if empty interior)
# plus an exact point in the INTERIOR of (argmin arrangement cell  cap  box-envelope polygon).
# Speed-up (exact-safe): rule images none of whose sites can be captured by a core centred in the union of the
# boxes are dropped (necessary condition for capture: site within L_inf distance B/sqrt2 < 0.7072 of the centre).
import sys, os
from fractions import Fraction as Fr
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 's8copy'))
from engine_a import Engine, envelope_poly   # noqa: E402

REACH = Fr(7072, 10000)   # > 1/sqrt(2) >= B/sqrt(2)


class ExactCells:
    def __init__(self, des, w_int, region=None, fast=True):
        """region: (x0,x1,y0,y1) Fractions: union bounding box of all boxes that will be queried (for the filter)."""
        self.des = des
        self.w_int = np.asarray(w_int, np.int64)
        D = des.D
        S = dict(D=D, LD=des.N, pts=list(des.sites))
        keep_site = None
        if region is not None:
            x0, x1, y0, y1 = [Fr(v) for v in region]
            lo_x, hi_x = (x0 - REACH) * D, (x1 + REACH) * D
            lo_y, hi_y = (y0 - REACH) * D, (y1 + REACH) * D
            keep_site = [lo_x <= X <= hi_x and lo_y <= Y <= hi_y for (X, Y) in des.sites]
        images = []
        self.n_img_total = 0
        for im in des.images:
            wv = int(self.w_int[des.orbit_index[im[0]]])
            if wv == 0:
                continue
            self.n_img_total += 1
            if keep_site is not None and not any(keep_site[s] for s in im[1]):
                continue
            images.append((im[0], im[1], im[2], im[3], im[4], tuple(frozenset(W) for W in im[5]), wv))
        self.n_img = len(images)
        self.M = int(sum(int(a) * int(b) for a, b in zip(des.Mo, self.w_int)))
        self.eng = ((FastEngine if fast else Engine)(S, images)) if images else None
        self.fast = fast

    def cell_mins(self, row, boxes, want_points=True):
        des = self.des
        T = des.T
        polys, which = [], []
        for k, bx in enumerate(boxes):
            p = envelope_poly(row['r'], T, box=tuple(Fr(v) for v in bx))
            if p is not None:
                polys.append(p); which.append(k)
        mins = [None] * len(boxes)
        pts = [None] * len(boxes)
        if not polys:
            return mins, pts
        if self.eng is None:
            for k in which:
                mins[k] = 0
            return mins, pts
        m, info = self.eng.min_over_polys(row['t'], row['B'], polys)
        for q, k in enumerate(which):
            mins[k] = int(m[q])
        if want_points:
            xg, yg, G = info['xg'], info['yg'], info['G']
            sc = 2 * self.eng.S['D'] * G['m'] * G['R']
            C, Sn, R = G['C'], G['S'], G['R']
            for q, k in enumerate(which):
                slab, cell = info['argmin'][q]
                rect = [(xg[slab], yg[cell]), (xg[slab + 1], yg[cell]), (xg[slab + 1], yg[cell + 1]), (xg[slab], yg[cell + 1])]
                cl = clip_exact(rect, convex_ccw(G['polys'][q]))
                assert len(cl) >= 3, 'argmin cell does not meet the polygon'
                us = sum(Fr(p[0]) for p in cl) / len(cl)
                vs = sum(Fr(p[1]) for p in cl) / len(cl)
                u, v = us / sc, vs / sc
                X = (C * u - Sn * v) / R
                Y = (Sn * u + C * v) / R
                pts[k] = (X + T / 2, Y + T / 2)
        return mins, pts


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
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


# ---------------------------------------------------------------------------------------------------------
# FastEngine: identical output to Engine.queries (verified by src/test_fastq.py), computed with float64
# filtering + EXACT fallback.  Semantics (as in engine_a.queries): for slab i of polygon p,
#   first = #(grid y <= min(ylow(X_i), ylow(X_{i+1}))) - 1,   last = #(grid y < max(yup(X_i), yup(X_{i+1}))),
# where ylow/yup are the exact lower/upper chain heights.  The float decision is used only if no float grid
# value lies within tol of the float estimate; tol = 1e-10*S*(1+|slope|) exceeds the rounding error bound
# u*S*(6|slope|+20) (u = 2^-53) by a factor > 10^4.  Otherwise the exact big-integer computation is used.
from engine_a import need, floordiv, ceildiv          # noqa: E402
from bisect import bisect_left, bisect_right           # noqa: E402


class FastEngine(Engine):
    def queries(self, G, xgrid_vals, ygrid_vals, poly_index_list):
        xg, yg = xgrid_vals, ygrid_vals
        xf = np.array([float(v) for v in xg])
        yf = np.array([float(v) for v in yg])
        S = max(float(np.abs(xf).max()), float(np.abs(yf).max()), 1.0)
        ny = len(yg)
        out = []
        self.n_fallback = getattr(self, 'n_fallback', 0)
        for pid in poly_index_list:
            pv = G['polys'][pid]
            le, ue, xmin, xmax = self.chains(pv)
            i0 = bisect_left(xg, xmin)
            i1 = bisect_left(xg, xmax)
            need(xg[i0] == xmin and xg[i1] == xmax, 'polygon vertex not on grid')
            m = i1 - i0 + 1

            def chain_vals(edges):
                val = np.empty(m); tol = np.empty(m); eid = np.full(m, -1, np.int64)
                nxt = i0
                for k, (x1, y1, x2, y2) in enumerate(edges):
                    ia = max(bisect_left(xg, x1), nxt)
                    ib = bisect_right(xg, x2) - 1
                    if ib < ia:
                        continue
                    X = xf[ia:ib + 1]
                    x1f, y1f, x2f, y2f = float(x1), float(y1), float(x2), float(y2)
                    val[ia - i0:ib - i0 + 1] = y1f + (y2f - y1f) * (X - x1f) / (x2f - x1f)
                    slope = abs(y2f - y1f) / (x2f - x1f)
                    tol[ia - i0:ib - i0 + 1] = 1e-10 * S * (1.0 + slope)
                    eid[ia - i0:ib - i0 + 1] = k
                    nxt = ib + 1
                need(bool((eid >= 0).all()), 'chain does not cover the x-range')
                return val, tol, eid
            lv, lt, le_id = chain_vals(le)
            uv, ut, ue_id = chain_vals(ue)
            lo_f = np.minimum(lv[:-1], lv[1:]); lo_t = np.maximum(lt[:-1], lt[1:])
            hi_f = np.maximum(uv[:-1], uv[1:]); hi_t = np.maximum(ut[:-1], ut[1:])
            cnt_le = np.searchsorted(yf, lo_f, side='right')
            first = cnt_le - 1
            cnt_lt = np.searchsorted(yf, hi_f, side='left')
            last = cnt_lt
            # ambiguity tests (float grid values within tol of the estimate)
            below_ok = np.where(cnt_le >= 1, yf[np.maximum(cnt_le - 1, 0)] < lo_f - lo_t, True)
            above_ok = np.where(cnt_le < ny, yf[np.minimum(cnt_le, ny - 1)] > lo_f + lo_t, True)
            ok_lo = below_ok & above_ok
            below_ok2 = np.where(cnt_lt >= 1, yf[np.maximum(cnt_lt - 1, 0)] < hi_f - hi_t, True)
            above_ok2 = np.where(cnt_lt < ny, yf[np.minimum(cnt_lt, ny - 1)] > hi_f + hi_t, True)
            ok_hi = below_ok2 & above_ok2
            bad = np.nonzero(~(ok_lo & ok_hi))[0]
            first = first.tolist(); last = last.tolist()
            for s in bad.tolist():
                self.n_fallback += 1
                i = i0 + s
                vals_lo, vals_up = [], []
                for ii in (i, i + 1):
                    X = xg[ii]
                    x1, y1, x2, y2 = le[le_id[ii - i0]]
                    vals_lo.append(floordiv(y1 * (x2 - x1) + (y2 - y1) * (X - x1), x2 - x1))
                    x1, y1, x2, y2 = ue[ue_id[ii - i0]]
                    vals_up.append(ceildiv(y1 * (x2 - x1) + (y2 - y1) * (X - x1), x2 - x1))
                first[s] = bisect_right(yg, min(vals_lo)) - 1
                last[s] = bisect_left(yg, max(vals_up))
            for s in range(m - 1):
                need(0 <= first[s] < last[s] <= ny - 1, 'query range')
                out.append((i0 + s, first[s], last[s], pid))
        return out
