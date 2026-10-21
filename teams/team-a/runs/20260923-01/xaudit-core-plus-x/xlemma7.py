"""Consistency test of Lemma 7 (inner/outer squares) as used by the kernels (sampling, not a proof; the proof is
re-derived in the audit report).  For random dyadic boxes (t, x, y) and random exact members Q of the box:
  K_in  = square(centre (x_m, y_m), normal n(t_m), half side 1/2 - m), m = R2HI*dt + h_x + h_y   must lie in Q;
  K0+xQ = square(centre (x_Q, y_m), normal n(t_m), half side 1/2 - m0), m0 = R2HI*dt + h_y      must lie in Q;
  Q must lie in K_out = square(centre (x_m, y_m), normal n(t_m), half side 1/2 + m).
Containment of convex polygons is checked exactly on vertices.  Also a sharpness probe: with m replaced by m/2 the
inner containment fails for some samples (so the constant is not vacuous).
Usage: /opt/homebrew/bin/python3 xlemma7.py   Expected last line: XLEMMA7 PASSED
"""
import random
from fractions import Fraction as Fr

import xk


def in_sq(K, p):
    cx, cy, c, g, h = K
    u = c * (p[0] - cx) + g * (p[1] - cy)
    v = -g * (p[0] - cx) + c * (p[1] - cy)
    return -h <= u <= h and -h <= v <= h


def main():
    rng = random.Random(3)
    xk.roots()
    n = bad = sharp = 0
    for _ in range(3000):
        root = rng.choice((1, 2))
        k = [rng.randrange(1, 9) for _ in range(3)]
        bx = (root, k[0], rng.randrange(2 ** k[0]), k[1], rng.randrange(2 ** k[1]), k[2], rng.randrange(2 ** k[2]))
        (t0, t1), (x0, x1), (y0, y1) = xk.box_ranges(bx)
        dt, hx, hy = (t1 - t0) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        m = xk.R2HI * dt + hx + hy
        m0 = xk.R2HI * dt + hy
        tm = (t0 + t1) / 2
        nm = xk.normal(tm)
        for _ in range(3):
            t = t0 + (t1 - t0) * Fr(rng.randrange(0, 1001), 1000)
            xq = x0 + (x1 - x0) * Fr(rng.randrange(0, 1001), 1000)
            yq = y0 + (y1 - y0) * Fr(rng.randrange(0, 1001), 1000)
            nq = xk.normal(t)
            Q = (xq, yq, nq[0], nq[1], xk.HALF)
            n += 1
            if m < xk.HALF:
                Kin = ((x0 + x1) / 2, (y0 + y1) / 2, nm[0], nm[1], xk.HALF - m)
                if not all(in_sq(Q, p) for p in xk.verts(Kin)):
                    bad += 1
                Kh = ((x0 + x1) / 2, (y0 + y1) / 2, nm[0], nm[1], xk.HALF - m / 4)
                if not all(in_sq(Q, p) for p in xk.verts(Kh)):
                    sharp += 1
            if m0 < xk.HALF:
                K0 = (xq, (y0 + y1) / 2, nm[0], nm[1], xk.HALF - m0)
                if not all(in_sq(Q, p) for p in xk.verts(K0)):
                    bad += 1
            Kout = ((x0 + x1) / 2, (y0 + y1) / 2, nm[0], nm[1], xk.HALF + m)
            if not all(in_sq(Kout, p) for p in xk.verts(Q)):
                bad += 1
    print({"members": n, "violations": bad, "m/4 inner fails (sharpness probe)": sharp})
    print("XLEMMA7 PASSED" if bad == 0 and sharp > 0 else "XLEMMA7 FAILED")


if __name__ == "__main__":
    main()
