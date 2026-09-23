"""DISCOVERY ONLY (floats, labelled): search for configurations of the
relaxation R14 (FOURTEEN.tex section 6) with constant missing multisets
K = {k1,k2}, Lambda = {l1,l2}.  Output candidates are later rationalised and
checked exactly by r14_check.py; nothing here is a certificate.

Usage: /opt/homebrew/bin/python3 flt_r14_search.py k1 k2 l1 l2 seed iters
"""
import math
import random
import sys

V = 11689 / 2500
S = 3937 / 4000
D = V - 4 * S
G = V - 4
MU = 0.002   # safety margin used by the search (windows shrunk, budgets reduced by MU)
IB = [(k * S + D, (k + 1) * S) for k in range(4)]  # open bands


def square(cx, cy, th):
    c, s = math.cos(th), math.sin(th)
    u, v = (c, s), (-s, c)
    return (cx, cy, u, v)


def verts(T):
    cx, cy, u, v = T
    return [(cx + 0.5 * (a * u[0] + b * v[0]), cy + 0.5 * (a * u[1] + b * v[1])) for a, b in
            ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def chord(T, x, axis):
    """open chord of T on the line coord[axis]=x, returned as (lo,hi) in the other coordinate or None."""
    cx, cy, u, v = T
    if axis == 1:  # horizontal line y = x ; swap roles
        cx, cy = cy, cx
        u = (u[1], u[0])
        v = (v[1], v[0])
    lo, hi = -1e9, 1e9
    for n in (u, v):
        # |n0 (x-cx) + n1 (y-cy)| <= 1/2
        a = n0 = n[0]
        b = n[1]
        r = n0 * (x - cx)
        if abs(b) < 1e-14:
            if abs(r) >= 0.5:
                return None
            continue
        y1 = cy + (-0.5 - r) / b
        y2 = cy + (0.5 - r) / b
        lo = max(lo, min(y1, y2))
        hi = min(hi, max(y1, y2))
    if hi <= lo:
        return None
    return (lo, hi)


def window_pen(lo, hi, m):
    """penalty for open chord (lo,hi) not inside one window [j, j + V - m], j=0..m"""
    w = V - m
    best = 1e9
    for j in range(m + 1):
        p = max(0.0, j + MU - lo) + max(0.0, hi - (j + w - MU))
        best = min(best, p)
    return best


def overlap_pen(T1, T2):
    """penetration depth along best separating axis (0 if separated)."""
    best = 1e9
    for T in (T1, T2):
        for n in (T[2], T[3]):
            p1 = [n[0] * x + n[1] * y for x, y in verts(T1)]
            p2 = [n[0] * x + n[1] * y for x, y in verts(T2)]
            ov = min(max(p1), max(p2)) - max(min(p1), min(p2))
            best = min(best, max(0.0, ov + MU))
    return best


def contains(T, x, y, margin=0.0):
    cx, cy, u, v = T
    return abs(u[0] * (x - cx) + u[1] * (y - cy)) < 0.5 - margin and abs(v[0] * (x - cx) + v[1] * (y - cy)) < 0.5 - margin


def penalty(params, K, L, NS=24, NH=10):
    Ts = [square(*params[3 * i:3 * i + 3]) for i in range(3)]
    pen = 0.0
    for T in Ts:
        for x, y in verts(T):
            pen += max(0.0, MU - x) + max(0.0, x - V + MU) + max(0.0, MU - y) + max(0.0, y - V + MU)
    for i in range(3):
        for j in range(i + 1, 3):
            pen += 3 * overlap_pen(Ts[i], Ts[j])
    for axis, M in ((0, K), (1, L)):
        for k in range(4):
            m = 4 - M.count(k)
            a0, a1 = IB[k]
            for t in range(NS):
                x = a0 + (a1 - a0) * (t + 0.5) / NS
                tot = 0.0
                for T in Ts:
                    ch = chord(T, x, axis)
                    if ch is None:
                        continue
                    tot += ch[1] - ch[0]
                    pen += window_pen(ch[0], ch[1], m)
                pen += max(0.0, tot - (V - m - MU))
    # hole certificates on a phase grid
    kset, lset = sorted(set(K)), sorted(set(L))
    for ia in range(NH):
        a = D + (S - D) * (ia + 0.5) / NH
        for ib in range(NH):
            b = D + (S - D) * (ib + 0.5) / NH
            cells = set()
            for k in range(4):
                for l in range(4):
                    for T in Ts:
                        if contains(T, a + k * S, b + l * S, 0.0):
                            cells.add((k, l))
            if not cells:
                continue
            ok = False
            for pair in valid_pairs(K, L):
                if cells <= pair:
                    ok = True
            if not ok:
                pen += 0.05
    return pen


def valid_pairs(K, L):
    k1, k2 = K
    l1, l2 = L
    res = []
    if k1 != k2 and l1 != l2:
        res.append({(k1, l1), (k2, l2)})
        res.append({(k1, l2), (k2, l1)})
    elif k1 == k2 and l1 != l2:
        res.append({(k1, l1), (k1, l2)})
    elif k1 != k2 and l1 == l2:
        res.append({(k1, l1), (k2, l1)})
    return res


def tilt(th):
    t = abs(th) % (math.pi / 2)
    return min(t, math.pi / 2 - t)


RESTARTS = 8


def run(K, L, seed, iters):
    rng = random.Random(seed)
    best = None
    for rest in range(RESTARTS):
        p = []
        for i in range(3):
            p += [rng.uniform(0.6, V - 0.6), rng.uniform(0.6, V - 0.6), rng.uniform(-math.pi / 4, math.pi / 4)]
        p[2] = rng.choice([1, -1]) * rng.uniform(0.2, math.pi / 4)  # T1 tilted > 8.03 deg
        f = penalty(p, K, L)
        step = 0.2
        for it in range(iters):
            q = list(p)
            i = rng.randrange(9)
            q[i] += rng.gauss(0, step)
            if abs(q[2]) < 0.145:
                continue
            fq = penalty(q, K, L)
            if fq <= f:
                p, f = q, fq
            if it % 300 == 299:
                step = max(step * 0.7, 1e-3)
            if f == 0:
                break
        if best is None or f < best[0]:
            best = (f, p)
        if f == 0:
            break
    return best


if __name__ == "__main__":
    k1, k2, l1, l2, seed, iters = map(int, sys.argv[1:7])
    f, p = run((k1, k2), (l1, l2), seed, iters)
    print("penalty", f)
    print("params", [round(x, 6) for x in p])
    print("tilts_deg", [round(math.degrees(tilt(p[3 * i + 2])), 3) for i in range(3)])
