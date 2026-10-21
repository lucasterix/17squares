"""HEURISTIC float discovery library (rd-zone-2).  NEVER evidence.

Band grid: period s, gap d = V - 4 s, band h = s - d; band cells [d + i s, (i+1) s].
Weight: m x m array X (mean 1) on the band cell, s-periodic; W = X[a][b]/h^2.
I_W(Q) = sum_ab X[a][b] area(Q n subcells_ab (all lattice copies)) / h^2.
Fast evaluation: per x-grid-line, clip Q to {X <= x}, then sweep its width profile in y.
"""
import math

V = 11689 / 2500

class Grid:
    def __init__(self, s=3937 / 4000, m=10):
        self.s = s; self.d = V - 4 * s; self.h = s - self.d; self.m = m

def square(t_deg, cx, cy):
    t = math.radians(t_deg); c = math.cos(t); sn = math.sin(t)
    pts = []
    for (u, v) in ((0.5, 0.5), (-0.5, 0.5), (-0.5, -0.5), (0.5, -0.5)):
        pts.append((cx + u * c - v * sn, cy + u * sn + v * c))
    return pts

def clip_le_x(poly, x0):
    out = []; n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        pin = P[0] <= x0; qin = Q[0] <= x0
        if pin: out.append(P)
        if pin != qin:
            t = (x0 - P[0]) / (Q[0] - P[0])
            out.append((x0, P[1] + t * (Q[1] - P[1])))
    return out

def width_profile(poly):
    """breakpoints (y_k, width_k) of the horizontal chord length of a convex polygon."""
    if len(poly) < 3: return []
    ys = sorted(set(p[1] for p in poly))
    prof = []
    n = len(poly)
    for y in ys:
        xs = []
        for i in range(n):
            P = poly[i]; Q = poly[(i + 1) % n]
            if (P[1] - y) * (Q[1] - y) <= 0:
                if P[1] == Q[1]:
                    xs.append(P[0]); xs.append(Q[0])
                else:
                    t = (y - P[1]) / (Q[1] - P[1]); xs.append(P[0] + t * (Q[0] - P[0]))
        prof.append((y, (max(xs) - min(xs)) if xs else 0.0))
    return prof

def cum_area(prof, yq):
    """area of polygon n {Y <= y} for sorted query list yq."""
    out = []; k = 0; acc = 0.0; nb = len(prof)
    if nb == 0: return [0.0] * len(yq)
    for y in yq:
        while k + 1 < nb and prof[k + 1][0] <= y:
            acc += (prof[k][1] + prof[k + 1][1]) / 2 * (prof[k + 1][0] - prof[k][0]); k += 1
        if y <= prof[0][0]: out.append(0.0); continue
        if k + 1 >= nb: out.append(acc); continue
        y0, w0 = prof[k]; y1, w1 = prof[k + 1]
        wy = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
        out.append(acc + (w0 + wy) / 2 * (y - y0))
    return out

def grid_lines(g, lo, hi):
    """x-lines of sub-cells of all band columns meeting (lo, hi): list of (band index i, [x_0..x_m])."""
    res = []
    for i in range(math.floor((lo - g.d) / g.s) - 1, math.floor((hi - g.d) / g.s) + 2):
        bx = g.d + i * g.s
        if bx + g.h <= lo or bx >= hi: continue
        res.append([bx + g.h * a / g.m for a in range(g.m + 1)])
    return res

def cell_areas(g, poly):
    """dict (a,b) -> total area of poly within sub-cell (a,b) over all band cells."""
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    XL = grid_lines(g, min(xs), max(xs)); YL = grid_lines(g, min(ys), max(ys))
    out = {}
    m = g.m
    for xl in XL:
        F = []
        for x in xl:
            px = clip_le_x(poly, x)
            prof = width_profile(px)
            F.append([cum_area(prof, yl) for yl in YL])
        for a in range(m):
            for bi, yl in enumerate(YL):
                for b in range(m):
                    A = F[a + 1][bi][b + 1] - F[a][bi][b + 1] - F[a + 1][bi][b] + F[a][bi][b]
                    if A > 0: out[(a, b)] = out.get((a, b), 0.0) + A
    return out

def IW(g, X, t_deg, cx, cy):
    ca = cell_areas(g, square(t_deg, cx, cy))
    return sum(X[a][b] * A for (a, b), A in ca.items()) / (g.h * g.h)

def orbits(m):
    orb = {}
    for i in range(m):
        for j in range(m):
            imgs = []
            for (a, b) in ((i, j), (j, i)):
                for (x, y) in ((a, b), (m - 1 - a, b), (a, m - 1 - b), (m - 1 - a, m - 1 - b)):
                    imgs.append((x, y))
            key = min(imgs)
            orb.setdefault(key, set()).update(imgs)
    keys = sorted(orb)
    idx = {}
    for o, k in enumerate(keys):
        for c in orb[k]: idx[c] = o
    return keys, idx

def weight_from_orbitvals(m, keys, vals):
    _, idx = orbits(m)
    kidx = {tuple(k): i for i, k in enumerate(keys)}
    X = [[0.0] * m for _ in range(m)]
    korder, idx2 = orbits(m)
    for a in range(m):
        for b in range(m):
            X[a][b] = vals[kidx[tuple(korder[idx2[(a, b)]])]]
    tot = sum(sum(r) for r in X)
    return [[v * m * m / tot for v in r] for r in X]

def orbit_vec(g, keys_idx, no, t_deg, cx, cy):
    ca = cell_areas(g, square(t_deg, cx, cy))
    out = [0.0] * no
    for (a, b), A in ca.items(): out[keys_idx[(a, b)]] += A
    return [v / (g.h * g.h) for v in out]

def zone(g, T_deg):
    t = math.radians(T_deg); w = math.cos(t) + math.sin(t)
    l = w - g.s * (w * w - 1)
    return l / 2 - g.h, g.s - l / 2
