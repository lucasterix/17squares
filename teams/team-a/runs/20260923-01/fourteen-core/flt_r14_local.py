"""DISCOVERY ONLY (floats): local pattern search around a seed for R14 with a
soft tilt constraint; logs every improvement.  Not a certificate.
Usage: /opt/homebrew/bin/python3 flt_r14_local.py LOG MU k1 k2 l1 l2 seed iters p0..p8
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flt_r14_search as m  # noqa: E402


def main():
    log = sys.argv[1]
    m.MU = float(sys.argv[2])
    K = (int(sys.argv[3]), int(sys.argv[4]))
    L = (int(sys.argv[5]), int(sys.argv[6]))
    seed, iters = int(sys.argv[7]), int(sys.argv[8])
    p = [float(x) for x in sys.argv[9:18]]
    rng = random.Random(seed)

    def fun(q):
        tl = [m.tilt(q[3 * i + 2]) for i in range(3)]
        soft = 10 * max(0.0, 0.145 - max(tl)) + sum(10 * max(0.0, 0.0175 - t) for t in tl)
        return m.penalty(q, K, L, NS=24, NH=10) + soft

    f = fun(p)
    step = 0.02
    last = f
    for it in range(iters):
        q = list(p)
        k = rng.randrange(9)
        q[k] += rng.gauss(0, step)
        if rng.random() < 0.3:
            k2 = rng.randrange(9)
            q[k2] += rng.gauss(0, step)
        fq = fun(q)
        if fq <= f:
            p, f = q, fq
        if it % 400 == 399:
            if f >= last * 0.999:
                step = max(step * 0.6, 2e-5)
            last = f
            with open(log, "a") as fh:
                fh.write("  it=%d K=%s L=%s MU=%g pen=%.6g step=%.2g params=%s\n" % (
                    it, K, L, m.MU, f, step, [round(x, 8) for x in p]))
        if f == 0:
            break
    with open(log, "a") as fh:
        fh.write("LOCAL K=%s L=%s MU=%g penalty=%.6g params=%s tilts=%s\n" % (
            K, L, m.MU, f, [round(x, 9) for x in p],
            [round(math.degrees(m.tilt(p[3 * i + 2])), 4) for i in range(3)]))


if __name__ == "__main__":
    main()
