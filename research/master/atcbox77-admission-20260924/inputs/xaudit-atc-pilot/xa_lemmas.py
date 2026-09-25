"""xa_lemmas.py -- exact spot checks of the analytic lemmas of the ATCBOX77 proof (xaudit-atc-pilot).

The PROOFS are re-derived in REPORT.txt; this script only exercises them exactly (Fractions) on I_7 and shows
that the checks are sensitive (a mutation with kappa = 1 is caught).  Imports only xa_geom.py.

 L1 (OCT)  For N rational tilts m in I_7 (endpoints, midpoint, pseudo-random), every vertex v of the octagon
           K(I_7) satisfies |n.v| <= 1/2 for the four actual edge normals of R_{-t} Q  (so K subset R_theta Q).
           Exact identity check of the decomposition e = alpha e0 + beta e1 with alpha, beta >= 0 at rational
           points (tan-half-angle parametrisation; alpha + beta <= 1/cos(Delta/2) checked via
           (alpha + beta)^2 <= 1/cos^2(Delta/2) = 2/(1 + cos Delta)).
 L1m       Mutation: with kappa = 1 some octagon vertex leaves R_theta Q at the rational tilt nearest the
           middle of I_7 (exact) -- the shrink factor is load-bearing.
 L2 (TY)   1 - 2m - m^2 > 0 on I_7 (w increasing), 2 gamma > 1 (f decreasing for w >= 1), and
           f(w(m)) >= f_lb for the sampled m; also w(m) <= w_up exactly.
 L3 (CH)   chord of int K on sampled lines: the lower end is convex / the upper end concave in the offset
           (exact midpoint-convexity on 2000 random offset triples), and the chord of int K is contained in the
           chord of every sampled actual square.
Usage: /opt/homebrew/bin/python3 xa_lemmas.py      -> XA LEMMAS PASS / FAIL
"""
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xa_geom as G  # noqa: E402

MLO, MHI = Fr(492689, 1280000), Fr(497689, 1280000)


def fail(msg):
    print("FAIL:", msg)
    print("XA LEMMAS FAIL")
    sys.exit(1)


def main():
    rng = random.Random(4242)
    O = G.octagon(MLO, MHI, -1)
    tilts = [MLO, MHI, (MLO + MHI) / 2] + [MLO + (MHI - MLO) * Fr(rng.randrange(1, 10 ** 7), 10 ** 7)
                                          for _ in range(997)]
    # L1
    worst = None
    for m in tilts:
        sq = G.actual_square(m, -1)
        for v in O['poly']:
            for n in sq['N']:
                val = n[0] * v[0] + n[1] * v[1]
                if val > G.HALF:
                    fail("octagon vertex %s outside R_theta Q at m = %s" % (v, m))
                worst = val if worst is None or val > worst else worst
    print("L1 PASS: %d tilts x 8 vertices x 4 normals: max n.v = 1/2 - %.3e" % (len(tilts), float(G.HALF - worst)))
    # L1 identity: e(theta) = alpha e0 + beta e1 with alpha = sin(th1-theta)/sin D, beta = sin(theta-th0)/sin D
    c0, a0 = G.cs(MLO)
    c1, a1 = G.cs(MHI)
    # sign -1: theta = -t; th0 = -t_hi, th1 = -t_lo; e_j = n(theta + j pi/2); check j = 0 with rational sines
    sD = a1 * c0 - c1 * a0                      # sin(t_hi - t_lo) > 0
    cD = c0 * c1 + a0 * a1
    for m in tilts[:200]:
        c, a = G.cs(m)
        # sin(th1 - theta) = sin(t - t_lo) = a c0 - c a0 ; sin(theta - th0) = sin(t_hi - t) = a1 c - c1 a
        al = (a * c0 - c * a0) / sD
        be = (a1 * c - c1 * a) / sD
        if al < 0 or be < 0:
            fail("negative coefficient")
        e0, e1, e = (c1, -a1), (c0, -a0), (c, -a)   # n(th0) = n(-t_hi), n(th1) = n(-t_lo), n(theta) = n(-t)
        if (al * e0[0] + be * e1[0], al * e0[1] + be * e1[1]) != e:
            fail("identity fails at m = %s" % m)
        if (al + be) ** 2 * (1 + cD) > 2:
            fail("alpha + beta > 1/cos(Delta/2) at m = %s" % m)
    print("L1 PASS: decomposition identity exact at 200 tilts; alpha, beta >= 0; (alpha+beta)^2 <= 2/(1+cos Delta)")
    # L1m mutation kappa = 1
    N = O['N']
    poly = [(Fr(-2), Fr(-2)), (Fr(2), Fr(-2)), (Fr(2), Fr(2)), (Fr(-2), Fr(2))]
    for n in N:
        poly = G.clip(poly, n, G.HALF)
    mid = (MLO + MHI) / 2
    sq = G.actual_square(mid, -1)
    viol = max(n[0] * v[0] + n[1] * v[1] for v in poly for n in sq['N']) - G.HALF
    if not viol > 0:
        fail("mutation kappa=1 not detected")
    print("L1m PASS (mutation caught): with kappa = 1 a vertex exceeds R_theta Q by %.3e at the mid tilt" % float(viol))
    # L2
    if not (1 - 2 * MHI - MHI ** 2 > 0 and 2 * G.gam > 1):
        fail("monotonicity premises")
    w_up = c1 + a1
    f_lb = G.f_of_w(w_up)
    for m in tilts:
        c, a = G.cs(m)
        w = c + a
        if not (1 <= w <= w_up and G.f_of_w(w) >= f_lb):
            fail("TY at m = %s" % m)
    print("L2 PASS: w <= w_up = w(m_hi), f(w) >= f_lb at all %d tilts; premises 1-2m-m^2 > 0 on I_7, 2 gamma > 1"
          % len(tilts))
    # L3
    xs = [p[0] for p in O['poly']]
    xmin, xmax = min(xs), max(xs)
    for ax in ('v', 'h'):
        for _ in range(1000):
            us = sorted(xmin + (xmax - xmin) * Fr(rng.randrange(1, 10 ** 6), 10 ** 6) for _ in range(2))
            u0, u1 = us
            um = (u0 + u1) / 2
            c0_, c1_, cm = G.chord_poly(O['poly'], ax, u0), G.chord_poly(O['poly'], ax, u1), G.chord_poly(O['poly'], ax, um)
            if None in (c0_, c1_, cm):
                continue
            if not (cm[0] <= (c0_[0] + c1_[0]) / 2 and cm[1] >= (c0_[1] + c1_[1]) / 2):
                fail("convexity/concavity at offsets %s %s" % (u0, u1))
            m = tilts[rng.randrange(len(tilts))]
            sq = G.actual_square(m, -1)
            ca = G.chord_hp(sq['N'], sq['r'], ax, um)
            if ca is None or not (ca[0] <= cm[0] and cm[1] <= ca[1]):
                fail("octagon chord not inside actual chord")
    print("L3 PASS: midpoint convexity of lower / concavity of upper chord ends and chord inclusion (2000 samples)")
    print("XA LEMMAS PASS")


if __name__ == '__main__':
    main()
