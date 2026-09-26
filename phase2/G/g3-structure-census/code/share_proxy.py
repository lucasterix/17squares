"""Crude 'share of configuration space removed' proxy (FLOAT, heuristic): squares independent, centre uniform in
[1/2, L-1/2]^2 (side s=L-1), unsigned tilt uniform in [0,45] deg; disjointness ignored.  For each lemma the retained
probability P (lemma holds) is computed analytically (independence approximations noted inline); we report
-log10 P (0 = removes nothing).  This measures how much a lemma shrinks the naive product domain of a covering,
not the reduction of B&B work."""
import math
from math import comb

L = 4.6756
s = L - 1.0
n = 17


def binom_ge(p, k):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))


def binom_le(p, m):
    return sum(comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(0, m + 1))


def corner_axis(tau, dl):
    p = (tau / 45) * (dl / s) ** 2                   # one square holds a given corner
    return (1 - (1 - p) ** n) ** 4                    # corners treated as independent


def wall_axis_min(k, tau, dl):
    p = (tau / 45) * (dl / s)
    return binom_ge(p, k) ** 4


def frame(k, tau, dl):
    q = 1 - ((s - 2 * dl) / s) ** 2                  # centre within dl of the boundary strip
    return binom_ge((tau / 45) * q, k)


def td(t1, t2, m):
    return binom_le((t2 - t1) / 45, m)


def centre_steep(tau):
    p = ((45 - tau) / 45) * (1 / s ** 2)             # centre point inside a given square: centre in a unit-area region
    return 1 - (1 - p) ** n


def central_far(tau, rho):
    p = (tau / 45) * math.pi * rho ** 2 / s ** 2
    return (1 - p) ** n


ROWS = [
    ('CORNER-AXIS(10deg,0.5)', corner_axis(10, 0.5)),
    ('CORNER-AXIS(5deg,0.5)', corner_axis(5, 0.5)),
    ('WALL-AXIS-MIN(2,5deg,0.1)', wall_axis_min(2, 5, 0.1)),
    ('WALL-AXIS-MIN(1,5deg,0.05)', wall_axis_min(1, 5, 0.05)),
    ('FRAME(8,10deg,0.2)', frame(8, 10, 0.2)),
    ('FRAME(7,10deg,0.15)', frame(7, 10, 0.15)),
    ('FRAME-ANY(10,0.2)', frame(10, 45, 0.2)),
    ('TILT-DICHOTOMY(6,30;2)', td(6, 30, 2)),
    ('TILT-DICHOTOMY(10,30;2)', td(10, 30, 2)),
    ('TILT-DICHOTOMY(10,30;1)', td(10, 30, 1)),
    ('CENTRE-STEEP(20deg)', centre_steep(20)),
    ('CENTRAL-FAR(20deg,0.35)', central_far(20, 0.35)),
]

if __name__ == '__main__':
    for name, P in ROWS:
        print('%-28s retained %.3e   -log10 = %.1f' % (name, P, -math.log10(P)))
