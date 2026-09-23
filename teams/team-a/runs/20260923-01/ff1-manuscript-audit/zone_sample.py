"""Sanity SAMPLE (not a proof) of FF1's zone lemma (Step 3 / manuscript 'Zones').

Exact rational rotations from Pythagorean triples with tilt t <= 8.03 deg; for a square
centred at 0, the vertical chord at abscissa u is computed exactly by intersecting the
line x = u with the four edges.  Checks, for each rotation and offsets u in [0, w/2):
  (a) chord(u) equals the trapezoid formula min(1/cos t, (w/2-u)/(sin t cos t));
  (b) chord(u) > rho for every sampled u < zlo(8.03 deg)  (rho, zlo from ff1_replay).
The proof of the zone lemma is analytic (REPORT.md); this only guards against a slip.
"""
from fractions import Fraction as F
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ff1_replay import conditions
from kernel_ta import w_enc

ok_all, res, info = conditions(F(1, 64), 'rad', F(803, 100))
rho, zlo = info['rho'], info['zlo']
w_b_hi = w_enc(F(803, 100), 'deg')[1]
rots = []
for m in range(2, 80):
    for n in range(1, m):
        a, b, c = m * m - n * n, 2 * m * n, m * m + n * n
        if b < a:
            co, si = F(a, c), F(b, c)
        else:
            co, si = F(b, c), F(a, c)
        if co + si <= w_b_hi and si > 0:
            rots.append((co, si))
rots = sorted(set(rots))


def chord(co, si, u):
    # square centred at 0 with edge normals (co, si), (-si, co); half-width 1/2
    V = [(co * p / 2 - si * q / 2, si * p / 2 + co * q / 2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    ys = []
    for (x1, y1), (x2, y2) in zip(V, V[1:] + V[:1]):
        if x1 != x2 and (x1 - u) * (x2 - u) <= 0:
            ys.append(y1 + (u - x1) * (y2 - y1) / (x2 - x1))
    return max(ys) - min(ys) if ys else F(0)


bad = 0
tests = 0
for co, si in rots:
    w = co + si
    for j in range(0, 60):
        u = w / 2 * F(j, 60)
        ch = chord(co, si, u)
        formula = min(1 / co, (w / 2 - u) / (si * co))
        tests += 1
        if ch != formula:
            bad += 1
        if u < zlo and not ch > rho:
            bad += 1
    u = zlo - F(1, 10 ** 12)
    tests += 1
    if not chord(co, si, u) > rho:
        bad += 1
print('rotations: %d (tilt <= 8.03 deg), tests: %d, violations: %d  [SAMPLE ONLY]' % (len(rots), tests, bad))
sys.exit(0 if bad == 0 else 1)
