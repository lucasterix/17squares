"""p2-s1-scout: node-count model driven by the measured all-class closure ratios alpha(r, dir) of hscan_all (FLOAT).
alpha(c) for a box centre c = min over the scanned directions d with cos(c, d) >= COS of alpha interpolated linearly in r
between the scanned rings (constant outside); directions with no neighbour get alpha_default (the global minimum at
that r, conservative).  Longest-side bisection; central cube hc.  Usage: boxcount4.py <scan.jsonl> <dstar> <hc> [COS]"""
import sys, json
import numpy as np

fn, dstar, hc = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
COS = float(sys.argv[4]) if len(sys.argv) > 4 else 0.8
R = [json.loads(l) for l in open(fn)]
rings = sorted({r["r"] for r in R})
dirs = []
for r in R:
    d = np.array(r["dir"]); d = d / np.linalg.norm(d)
    dirs.append((r["r"], d, r["alpha"] if r["alpha"] is not None else 0.0))
U = {}
for rr, d, a in dirs:
    U.setdefault(tuple(np.round(d, 6)), {})[rr] = a
D = [(np.array(k), v) for k, v in U.items()]


def a_of(dd, v, r):
    xs = sorted(v); ys = [v[x] for x in xs]
    return float(np.interp(r, xs, ys))


def alpha(c):
    r = np.abs(c).max()
    n = np.linalg.norm(c)
    if n == 0:
        return 0.0
    u = c / n
    vals = [a_of(d, v, r) for d, v in D if u @ d >= COS]
    if not vals:
        vals = [min(a_of(d, v, r) for d, v in D)]
    return min(vals)


def count(k=4, cap=3_000_000):
    nodes = leaves = 0
    stack = [(np.zeros(k), np.full(k, dstar))]
    while stack:
        c, hv = stack.pop(); nodes += 1
        if nodes > cap:
            return None
        m = np.abs(c).max(); hmax = hv.max()
        if m + hmax <= hc + 1e-15:
            leaves += 1; continue
        if hmax <= alpha(c) * m:
            leaves += 1; continue
        j = int(np.argmax(hv))
        for s in (-0.5, 0.5):
            c2 = c.copy(); c2[j] += s * hv[j]; h2 = hv.copy(); h2[j] *= 0.5
            stack.append((c2, h2))
    return nodes, leaves


print("scan %s dstar %.3f hc %.4f COS %.2f -> nodes, leaves:" % (fn, dstar, hc, COS), count(len(D[0][0])))
