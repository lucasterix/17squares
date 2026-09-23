"""DISCOVERY ONLY (floats): R14 with ONE breakpoint in K and in Lambda
(moving holes): K(a) = K0 for a < a*, K1 for a > a*; Lambda(b) = L0 / L1 at b*.
Parameters: 9 square parameters + a*, b*.  Not a certificate.
Usage: /opt/homebrew/bin/python3 flt_r14_moving.py LOG seed rounds K0 K1 L0 L1   (each as "k1,k2")
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flt_r14_search as m  # noqa: E402
from flt_r14_nm import nm  # noqa: E402


def valid_pairs(K, L):
    k1, k2 = K
    l1, l2 = L
    res = []
    for (a, b) in (((k1, l1), (k2, l2)), ((k1, l2), (k2, l1))):
        if a != b and sorted([a[0], b[0]]) == sorted(K) and sorted([a[1], b[1]]) == sorted(L):
            res.append({a, b})
    return res


def penalty(p, K0, K1, L0, L1, NS=16, NH=8):
    Ts = [m.square(*p[3 * i:3 * i + 3]) for i in range(3)]
    astar = min(max(p[9], m.D), m.S)
    bstar = min(max(p[10], m.D), m.S)
    pen = 0.0
    tl = [m.tilt(p[3 * i + 2]) for i in range(3)]
    pen += 10 * max(0.0, 0.145 - max(tl)) + sum(10 * max(0.0, 0.0175 - t) for t in tl)
    for T in Ts:
        for x, y in m.verts(T):
            pen += max(0.0, -x) + max(0.0, x - m.V) + max(0.0, -y) + max(0.0, y - m.V)
    for i in range(3):
        for j in range(i + 1, 3):
            pen += 3 * m.overlap_pen(Ts[i], Ts[j])
    for axis, (M0, M1, br) in ((0, (K0, K1, astar)), (1, (L0, L1, bstar))):
        for k in range(4):
            a0, a1 = m.IB[k]
            for t in range(NS):
                x = a0 + (a1 - a0) * (t + 0.5) / NS
                phase = x - k * m.S
                M = M0 if phase < br else M1
                n = 4 - M.count(k)
                tot = 0.0
                for T in Ts:
                    ch = m.chord(T, x, axis)
                    if ch is None:
                        continue
                    tot += ch[1] - ch[0]
                    pen += m.window_pen(ch[0], ch[1], n)
                pen += max(0.0, tot - (m.V - n))
    for ia in range(NH):
        a = m.D + (m.S - m.D) * (ia + 0.5) / NH
        for ib in range(NH):
            b = m.D + (m.S - m.D) * (ib + 0.5) / NH
            K = K0 if a < astar else K1
            L = L0 if b < bstar else L1
            cells = set()
            for k in range(4):
                for l in range(4):
                    for T in Ts:
                        if m.contains(T, a + k * m.S, b + l * m.S):
                            cells.add((k, l))
            if cells and not any(cells <= pr for pr in valid_pairs(K, L)):
                pen += 0.05
    return pen


def parse(sv):
    a, b = sv.split(",")
    return (int(a), int(b))


def main():
    log, seed, rounds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    K0, K1, L0, L1 = map(parse, sys.argv[4:8])
    m.MU = 0.0
    rng = random.Random(seed)
    best = (1e9, None)
    for r in range(rounds):
        p0 = []
        for i in range(3):
            p0 += [rng.uniform(0.7, m.V - 0.7), rng.uniform(0.7, m.V - 0.7), rng.uniform(-0.78, 0.78)]
        p0[2] = rng.choice([1, -1]) * rng.uniform(0.2, 0.78)
        p0 += [rng.uniform(m.D, m.S), rng.uniform(m.D, m.S)]
        fun = lambda q: penalty(q, K0, K1, L0, L1)
        f, p = nm(fun, p0, [0.15, 0.15, 0.1] * 3 + [0.05, 0.05], 1200)
        f, p = nm(fun, p, [0.02, 0.02, 0.02] * 3 + [0.01, 0.01], 1200)
        if f < best[0]:
            best = (f, p)
            with open(log, "a") as fh:
                fh.write("  MOVING K=%s->%s L=%s->%s round=%d pen=%.6g params=%s tilts=%s\n" % (
                    K0, K1, L0, L1, r, f, [round(x, 7) for x in p],
                    [round(math.degrees(m.tilt(p[3 * i + 2])), 3) for i in range(3)]))
        if f == 0:
            break


if __name__ == "__main__":
    main()
