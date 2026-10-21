"""flt_model.py -- FLOAT discovery model of the typed relaxation R14 ^ X14
(labelled discovery only; nothing here certifies anything).

Per T square i (point tilt t_i in (0, pi/4], sign sg_i): variables x_i, y_i.
Base rows:   container; fat containment in the typed x/y components.
Disjunctions (each row group = one option):
  TT(i,j)  : 8 separating-axis options;
  TC(i,c)  : 8 separating-axis options T_i vs the open core c (axis-parallel,
             side s, centre anywhere in its W14 box) -- relaxation: the core
             position is chosen independently for each T square;
  POKE(i,side): 'np' or window m in 0..4 at a component end adjacent to X4/Y4.
"""
import json
import math
import os
from flt_lp import solve

HERE = os.path.dirname(os.path.abspath(__file__))
V = 11689 / 2500
S = 3937 / 4000
D = V - 4 * S
G = V - 4


def load_struct():
    with open(os.path.join(HERE, "w14_struct.json")) as fh:
        return json.load(fh)


def frac(s):
    from fractions import Fraction
    return float(Fraction(s))


class Tsq:
    def __init__(self, t, sg):
        self.t, self.sg = t, sg
        c, a = math.cos(t), math.sin(t)
        self.c, self.a = c, a
        self.u = (c, sg * a)
        self.v = (-sg * a, c)
        self.w = c + a
        self.f = self.w - G * (self.w ** 2 - 1)

    def normals(self):
        return [self.u, self.v]

    def side_normals(self, side):
        """(n_low, n_high) outward normals of the two edges at the extreme vertex
        for side in L,R (low/high in y) or B,T (low/high in x)."""
        u, v = self.u, self.v
        neg = lambda p: (-p[0], -p[1])
        if self.sg > 0:
            tab = {"L": (neg(u), v), "R": (neg(v), u), "B": (neg(u), neg(v)), "T": (v, u)}
        else:
            tab = {"L": (neg(v), neg(u)), "R": (u, v), "B": (neg(v), u), "T": (neg(u), v)}
        return tab[side]


def core_boxes(st):
    """centre boxes of the cores: cx in [P- + s/2, P+ + s/2] etc."""
    out = {}
    bx, by = st["x"]["bounds"], st["y"]["bounds"]
    for key in bx:
        pm, pp = frac(bx[key][0]), frac(bx[key][1])
        qm, qp = frac(by[key][0]), frac(by[key][1])
        out[key] = (pm + S / 2, pp + S / 2, qm + S / 2, qp + S / 2)
    return out


def live_components(st, axis):
    return [(frac(c["lo"]), frac(c["hi"]), c["hole_bands_met"]) for c in st[axis]["components"] if not c["dead"]]


class Model:
    def __init__(self, st, regions, tilts, use_poke=True, use_core=True, core_side=S):
        """regions: list of (ix, iy) indices into live components; tilts: list of (t, sg)."""
        self.st = st
        self.N = len(regions)
        self.n = 2 * self.N
        self.T = [Tsq(t, sg) for t, sg in tilts]
        self.cx = live_components(st, "x")
        self.cy = live_components(st, "y")
        self.regions = regions
        self.cores = core_boxes(st)
        self.cs = core_side
        self.base = []
        self.disj = []          # list of (name, [option rows list])
        for i, (ix, iy) in enumerate(regions):
            self._single(i, self.cx[ix], self.cy[iy], use_poke)
        for i in range(self.N):
            for j in range(i + 1, self.N):
                self.disj.append((f"TT{i}{j}", self._tt(i, j)))
        if use_core:
            for i in range(self.N):
                for key, box in self.cores.items():
                    opts = self._tc(i, box)
                    if opts is not None:
                        self.disj.append((f"TC{i}:{key}", opts))

    def row(self, coeffs, b):
        a = [0.0] * self.n
        for idx, val in coeffs:
            a[idx] += val
        return (a, b)

    def _single(self, i, cx, cy, use_poke):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        w, f = T.w, T.f
        R = self.row
        self.base += [R([(X, -1)], -w / 2), R([(X, 1)], V - w / 2), R([(Y, -1)], -w / 2), R([(Y, 1)], V - w / 2)]
        (xl, xh, _), (yl, yh, _) = cx, cy
        self.xbox = getattr(self, "xbox", {})
        if xl > 1e-12:
            self.base.append(R([(X, -1)], -(xl + f / 2)))
        if xh < V - 1e-12:
            self.base.append(R([(X, 1)], xh - f / 2))
        if yl > 1e-12:
            self.base.append(R([(Y, -1)], -(yl + f / 2)))
        if yh < V - 1e-12:
            self.base.append(R([(Y, 1)], yh - f / 2))
        if use_poke:
            for side, end, is_x in (("L", xl, True), ("R", xh, True), ("B", yl, False), ("T", yh, False)):
                if end <= 1e-12 or end >= V - 1e-12:
                    continue
                self.disj.append((f"P{i}{side}", self._poke(i, side, end)))

    def _poke(self, i, side, E):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        w = T.w
        R = self.row
        opts = []
        nlo, nhi = T.side_normals(side)
        if side == "L":
            opts.append([R([(X, -1)], -(E + w / 2))])                   # x - w/2 >= E
            poke = R([(X, 1)], E + w / 2)
            for m in range(5):
                # n.((E, m) - z) >= 1/2  ->  n.z <= n.(E,m) - 1/2
                r1 = R([(X, nlo[0]), (Y, nlo[1])], nlo[0] * E + nlo[1] * m - 0.5)
                r2 = R([(X, nhi[0]), (Y, nhi[1])], nhi[0] * E + nhi[1] * (m + G) - 0.5)
                opts.append([poke, r1, r2])
        elif side == "R":
            opts.append([R([(X, 1)], E - w / 2)])
            poke = R([(X, -1)], -(E - w / 2))
            for m in range(5):
                r1 = R([(X, nlo[0]), (Y, nlo[1])], nlo[0] * E + nlo[1] * m - 0.5)
                r2 = R([(X, nhi[0]), (Y, nhi[1])], nhi[0] * E + nhi[1] * (m + G) - 0.5)
                opts.append([poke, r1, r2])
        elif side == "B":
            opts.append([R([(Y, -1)], -(E + w / 2))])
            poke = R([(Y, 1)], E + w / 2)
            for m in range(5):
                r1 = R([(X, nlo[0]), (Y, nlo[1])], nlo[0] * m + nlo[1] * E - 0.5)
                r2 = R([(X, nhi[0]), (Y, nhi[1])], nhi[0] * (m + G) + nhi[1] * E - 0.5)
                opts.append([poke, r1, r2])
        else:
            opts.append([R([(Y, 1)], E - w / 2)])
            poke = R([(Y, -1)], -(E - w / 2))
            for m in range(5):
                r1 = R([(X, nlo[0]), (Y, nlo[1])], nlo[0] * m + nlo[1] * E - 0.5)
                r2 = R([(X, nhi[0]), (Y, nhi[1])], nhi[0] * (m + G) + nhi[1] * E - 0.5)
                opts.append([poke, r1, r2])
        return opts

    def _tt(self, i, j):
        Ti, Tj = self.T[i], self.T[j]
        R = self.row
        opts = []
        for owner in (Ti, Tj):
            for nvec in owner.normals():
                h = 0.5 + 0.5 * (abs(nvec[0] * Ti.u[0] + nvec[1] * Ti.u[1]) + abs(nvec[0] * Ti.v[0] + nvec[1] * Ti.v[1])) \
                    if owner is Tj else 0.5 + 0.5 * (abs(nvec[0] * Tj.u[0] + nvec[1] * Tj.u[1]) + abs(nvec[0] * Tj.v[0] + nvec[1] * Tj.v[1]))
                for sgn in (1, -1):
                    # sgn * n.(z_j - z_i) >= h
                    opts.append([R([(2 * j, -sgn * nvec[0]), (2 * j + 1, -sgn * nvec[1]),
                                    (2 * i, sgn * nvec[0]), (2 * i + 1, sgn * nvec[1])], -h)])
        return opts

    def _tc(self, i, box):
        T = self.T[i]
        X, Y = 2 * i, 2 * i + 1
        cxl, cxh, cyl, cyh = box
        s = self.cs
        R = self.row
        w = T.w
        # quick irrelevance test: can the T square's bounding box meet the core's possible hull?
        opts = [[R([(X, -1)], -(cxl + (w + s) / 2))], [R([(X, 1)], cxh - (w + s) / 2)],
                [R([(Y, -1)], -(cyl + (w + s) / 2))], [R([(Y, 1)], cyh - (w + s) / 2)]]
        K = 0.5 + s * w / 2
        for nvec in T.normals():
            mx = max(nvec[0] * cxl, nvec[0] * cxh) + max(nvec[1] * cyl, nvec[1] * cyh)
            mn = min(nvec[0] * cxl, nvec[0] * cxh) + min(nvec[1] * cyl, nvec[1] * cyh)
            opts.append([R([(X, nvec[0]), (Y, nvec[1])], mx - K)])       # core on +n side
            opts.append([R([(X, -nvec[0]), (Y, -nvec[1])], -mn - K)])     # core on -n side
        return opts

    def violation(self, rows, z):
        return max(sum(ai * zi for ai, zi in zip(a, z)) - b for a, b in rows)

    def bnb(self, max_nodes=20000, tol=1e-9):
        """depth-first branch and bound. Returns ('infeasible', nodes) or ('feasible', z, margin)."""
        stack = [[]]
        nodes = 0
        best = None
        while stack:
            chosen = stack.pop()
            nodes += 1
            if nodes > max_nodes:
                return ("limit", nodes, best)
            rows = list(self.base)
            fixed = set()
            for di, oi in chosen:
                rows += self.disj[di][1][oi]
                fixed.add(di)
            res = solve(rows, self.n)
            if res is None:
                continue
            val, z, y = res
            if val > tol:
                continue
            # find most violated unresolved disjunction
            worst, wi = -1e9, -1
            for di, (name, opts) in enumerate(self.disj):
                if di in fixed:
                    continue
                v = min(self.violation(o, z) for o in opts)
                if v > worst:
                    worst, wi = v, di
            if wi < 0 or worst <= tol:
                return ("feasible", z, -val, chosen)
            for oi in range(len(self.disj[wi][1])):
                stack.append(chosen + [(wi, oi)])
        return ("infeasible", nodes)
