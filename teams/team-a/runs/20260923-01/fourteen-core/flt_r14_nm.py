"""DISCOVERY ONLY (floats): Nelder-Mead refinement of R14 configurations
(uses flt_r14_search.penalty, with its safety margin MU).  Nothing here is a
certificate; candidates must pass r14_check.py.
Usage: /opt/homebrew/bin/python3 flt_r14_nm.py LOG k1 k2 l1 l2 seed rounds [p0..p8]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flt_r14_search as m  # noqa: E402


def nm(fun, x0, step, iters):
    n = len(x0)
    pts = [list(x0)]
    for i in range(n):
        y = list(x0)
        y[i] += step[i]
        pts.append(y)
    vals = [fun(p) for p in pts]
    for _ in range(iters):
        order = sorted(range(n + 1), key=lambda i: vals[i])
        pts = [pts[i] for i in order]
        vals = [vals[i] for i in order]
        if vals[0] == 0:
            break
        c = [sum(p[j] for p in pts[:-1]) / n for j in range(n)]
        xr = [c[j] + (c[j] - pts[-1][j]) for j in range(n)]
        fr = fun(xr)
        if fr < vals[0]:
            xe = [c[j] + 2 * (c[j] - pts[-1][j]) for j in range(n)]
            fe = fun(xe)
            if fe < fr:
                pts[-1], vals[-1] = xe, fe
            else:
                pts[-1], vals[-1] = xr, fr
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = [c[j] + 0.5 * (pts[-1][j] - c[j]) for j in range(n)]
            fc = fun(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                for i in range(1, n + 1):
                    pts[i] = [pts[0][j] + 0.5 * (pts[i][j] - pts[0][j]) for j in range(n)]
                    vals[i] = fun(pts[i])
    i = min(range(n + 1), key=lambda i: vals[i])
    return vals[i], pts[i]


def main():
    log = sys.argv[1]
    K = (int(sys.argv[2]), int(sys.argv[3]))
    L = (int(sys.argv[4]), int(sys.argv[5]))
    seed, rounds = int(sys.argv[6]), int(sys.argv[7])
    rng = random.Random(seed)
    if len(sys.argv) > 8:
        best_p = [float(x) for x in sys.argv[8:17]]
    else:
        best_p = None

    def fun(p):
        tl = [m.tilt(p[3 * i + 2]) for i in range(3)]
        if tl[0] < 0.145 or tl[1] < 0.02 or tl[2] < 0.02:
            return 10.0
        return m.penalty(p, K, L, NS=16, NH=8)

    best = (fun(best_p), best_p) if best_p else (1e9, None)
    for r in range(rounds):
        if best[1] is None or rng.random() < 0.3:
            p0 = []
            for i in range(3):
                p0 += [rng.uniform(0.7, m.V - 0.7), rng.uniform(0.7, m.V - 0.7), rng.uniform(-0.78, 0.78)]
            p0[2] = rng.choice([1, -1]) * rng.uniform(0.2, 0.78)
        else:
            p0 = [x + rng.gauss(0, 0.05) for x in best[1]]
        f, p = nm(fun, p0, [0.15, 0.15, 0.1] * 3, 1500)
        f, p = nm(fun, p, [0.02, 0.02, 0.02] * 3, 1500)
        if f < best[0]:
            best = (f, p)
            with open(log, "a") as fh:
                fh.write("  progress K=%s L=%s round=%d penalty=%.6g params=%s\n" % (
                    K, L, r, best[0], [round(x, 7) for x in best[1]]))
        if best[0] == 0:
            break
    with open(log, "a") as fh:
        fh.write("NM K=%s L=%s penalty=%.6g params=%s tilts=%s\n" % (
            K, L, best[0], [round(x, 7) for x in best[1]],
            [round(math.degrees(m.tilt(best[1][3 * i + 2])), 3) for i in range(3)]))


if __name__ == "__main__":
    main()
