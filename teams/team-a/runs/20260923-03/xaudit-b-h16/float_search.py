#!/usr/bin/env python3
"""DISCOVERY ONLY (floats; no proof, no lower-bound implication).
Team A xaudit-b-h16, task 4: attempt to construct a counterexample to Theorem R3, i.e. sixteen unit
squares of tilt <= t0 (width <= 5479/5000) in [0,L]^2, L = V, plus an open disk of radius 1/2 in
[0,L]^2 disjoint from their interiors.  Penalty minimisation (exact SAT penetration depths for square
pairs, signed square-point distance for the disk, containment) with momentum gradient descent and
per-object finite differences, from structured and random starts.  A start "succeeds" if the total
penalty drops below 1e-14; any success would be rationalised and checked exactly (never happened).
Usage: python3 float_search.py [seconds_budget] [seed]
"""
import math
import random
import sys
import time

V = 11689 / 2500
T0 = math.asin(5479 / 5000 / math.sqrt(2)) - math.pi / 4    # tilt bound (radians), ~5.7912 deg
N = 16


def sq_geom(x, y, phi):
    th = T0 * math.sin(phi)
    c, s = math.cos(th), math.sin(th)
    return (x, y, c, s)


def verts(g):
    x, y, c, s = g
    ux, uy, vx, vy = c / 2, s / 2, -s / 2, c / 2
    return ((x + ux + vx, y + uy + vy), (x + ux - vx, y + uy - vy), (x - ux - vx, y - uy - vy), (x - ux + vx, y - uy + vy))


def pair_pen(g1, g2):
    if abs(g1[0] - g2[0]) > 1.5 or abs(g1[1] - g2[1]) > 1.5:
        return 0.0
    v1, v2 = verts(g1), verts(g2)
    best = 1e9
    for ax in ((g1[2], g1[3]), (-g1[3], g1[2]), (g2[2], g2[3]), (-g2[3], g2[2])):
        p1 = [p[0] * ax[0] + p[1] * ax[1] for p in v1]
        p2 = [p[0] * ax[0] + p[1] * ax[1] for p in v2]
        ov = min(max(p1), max(p2)) - max(min(p1), min(p2))
        if ov <= 0:
            return 0.0
        best = min(best, ov)
    return best * best


def wall_pen(g, L):
    x, y, c, s = g
    hw = (abs(c) + abs(s)) / 2
    t = 0.0
    for v in (hw - x, x + hw - L, hw - y, y + hw - L):
        if v > 0:
            t += v * v
    return t


def disk_pen(g, p):
    x, y, c, s = g
    rx, ry = p[0] - x, p[1] - y
    a, b = rx * c + ry * s, -rx * s + ry * c
    da, db = abs(a) - 0.5, abs(b) - 0.5
    if da <= 0 and db <= 0:
        d = max(da, db)
    else:
        d = math.hypot(max(da, 0.0), max(db, 0.0))
    return (0.5 - d) ** 2 if d < 0.5 else 0.0


def disk_wall(p, L):
    t = 0.0
    for v in (0.5 - p[0], p[0] - (L - 0.5), 0.5 - p[1], p[1] - (L - 0.5)):
        if v > 0:
            t += v * v
    return t


def obj_terms(P, i, L, G):
    """penalty terms involving object i (i < N: square, i == N: disk)"""
    if i == N:
        p = (P[3 * N], P[3 * N + 1])
        return disk_wall(p, L) + sum(disk_pen(G[j], p) for j in range(N))
    g = sq_geom(P[3 * i], P[3 * i + 1], P[3 * i + 2])
    t = wall_pen(g, L) + disk_pen(g, (P[3 * N], P[3 * N + 1]))
    for j in range(N):
        if j != i:
            t += pair_pen(g, G[j])
    return t


def total(P, L):
    G = [sq_geom(P[3 * i], P[3 * i + 1], P[3 * i + 2]) for i in range(N)]
    p = (P[3 * N], P[3 * N + 1])
    t = disk_wall(p, L)
    for i in range(N):
        t += wall_pen(G[i], L) + disk_pen(G[i], p)
        for j in range(i + 1, N):
            t += pair_pen(G[i], G[j])
    return t


def grad(P, L):
    G = [sq_geom(P[3 * i], P[3 * i + 1], P[3 * i + 2]) for i in range(N)]
    g = [0.0] * len(P)
    eps = 1e-7
    for i in range(N + 1):
        base = obj_terms(P, i, L, G)
        idx = [3 * N, 3 * N + 1] if i == N else [3 * i, 3 * i + 1, 3 * i + 2]
        for k in idx:
            old = P[k]
            P[k] = old + eps
            g[k] = (obj_terms(P, i, L, G) - base) / eps
            P[k] = old
    return g


def descend(P, L, iters, rnd):
    vel = [0.0] * len(P)
    lr = 0.05
    best, bestP = total(P, L), list(P)
    for it in range(iters):
        g = grad(P, L)
        for k in range(len(P)):
            vel[k] = 0.9 * vel[k] - lr * g[k]
            P[k] += vel[k]
        if it % 50 == 49:
            f = total(P, L)
            if f < best:
                best, bestP = f, list(P)
            if f < 1e-14:
                return f, P
            if it % 400 == 399:
                lr *= 0.7
                for k in range(3 * N):         # small shake
                    P[k] += rnd.gauss(0, 1e-3)
    return best, bestP


def start(kind, rnd, L):
    P = []
    if kind == "cross":           # four 2x2 blocks + disk at centre (needs L >= 4+1/sqrt2 at tilt 0)
        g = L - 4
        for ox in (0, 2 + g):
            for oy in (0, 2 + g):
                for a in (0, 1):
                    for b in (0, 1):
                        P += [ox + a + 0.5, oy + b + 0.5, rnd.uniform(-1.5, 1.5)]
        P += [L / 2, L / 2]
    elif kind == "gapgrid":       # one column gap and one row gap at random positions
        g = L - 4
        ci, rj = rnd.randint(1, 3), rnd.randint(1, 3)
        for a in range(4):
            for b in range(4):
                x = a + 0.5 + (g if a >= ci else 0)
                y = b + 0.5 + (g if b >= rj else 0)
                P += [x, y, rnd.uniform(-1.5, 1.5)]
        P += [ci + g / 2, rj + g / 2]
    elif kind == "rows":          # staggered rows, disk in a row
        for b in range(4):
            off = rnd.uniform(0, L - 4)
            for a in range(4):
                P += [off + a + 0.5, b * (L / 4) + 0.5, rnd.uniform(-1.5, 1.5)]
        P += [rnd.uniform(0.5, L - 0.5), rnd.uniform(0.5, L - 0.5)]
    else:                         # random
        for i in range(N):
            P += [rnd.uniform(0.55, L - 0.55), rnd.uniform(0.55, L - 0.55), rnd.uniform(-1.5, 1.5)]
        P += [rnd.uniform(0.5, L - 0.5), rnd.uniform(0.5, L - 0.5)]
    return P


def main():
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 420
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 17
    rnd = random.Random(seed)
    t_start = time.time()
    kinds = ["cross", "gapgrid", "rows", "random"]
    results = []
    n = 0
    while time.time() - t_start < budget:
        kind = kinds[n % len(kinds)]
        P = start(kind, rnd, V)
        f, P = descend(P, V, 1200, rnd)
        results.append((kind, f))
        print("start %2d %-8s final penalty %.3e" % (n, kind, f), flush=True)
        if f < 1e-14:
            print("CANDIDATE FOUND (would need exact verification):", P)
            break
        n += 1
    best = min(results, key=lambda r: r[1])
    print("DISCOVERY SUMMARY: %d starts, best penalty %.3e (%s); tilt bound %.4f deg; L = V" % (len(results), best[1], best[0], math.degrees(T0)))
    # calibration: the same code at L = 4.7072 (> 4+1/sqrt2) must find zero penalty from the cross start
    P = start("cross", random.Random(1), 4.7072)
    for k in range(2, 3 * N, 3):
        P[k] = 0.0
    f = total(P, 4.7072)
    print("CALIBRATION: axis cross at L = 4.7072 has penalty %.3e (expected 0)" % f)


if __name__ == "__main__":
    main()
