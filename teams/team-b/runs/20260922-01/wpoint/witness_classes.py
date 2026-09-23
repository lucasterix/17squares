#!/usr/bin/env python3
"""witness_classes.py -- exact class masses of a nu*-witness (for Theorem thm:ceiling-class).
Team B worker `wpoint`, round 20260922-01.  Python 3.12 stdlib, exact Fractions.

For the expanded D4 family of a witness (format of nu_lattice_check.py) it reports, with the
witness normalised by D (given on the command line as a rational, e.g. the exact D printed by
nu_lattice_check.py):
  * mass of squares with folded tilt a > 7.45 deg  (FC1 class), decided by sin a >= 13/100
    (13/100 > sin 7.45 deg ~ 0.12966, so sin a >= 13/100 implies a > 7.45 deg; exact test),
  * mass of the FRAME class used by TEAM-B-R01-FRAME at h = 49/80: squares not contained in
    [h, L0-h]^2 with sin a < 49/80.  Robust version: we require that some vertex coordinate is
    <= h/2 or >= L0 - h/2 (then the concentric unit square of the dilate mu*Q, mu <= 11/10,
    still has a vertex coordinate < h, resp. > mu L0 - h, see WP_THEOREM.tex), and
    sin a <= 6/10 (< 49/80).
usage: python witness_classes.py WITNESS.json D
"""
import sys, json
from fractions import Fraction as F
sys.path.insert(0, __file__.rsplit('\\', 1)[0] if '\\' in __file__ else __file__.rsplit('/', 1)[0])
from nu_lattice_check import build_family


def main():
    data = json.load(open(sys.argv[1]))
    D = F(sys.argv[2])
    L0, fam, ok, msgs = build_family(data)
    assert ok
    h = F(49, 80)
    T = sum(f[4] for f in fam)
    tilt = F(0); frame = F(0); both = F(0)
    for (x, y, c, s, m) in fam:
        sa = min(c, s)                      # sine of the folded tilt (c > 0, s >= 0)
        vx = [x + e1 * c - e2 * s for e1 in (F(1, 2), F(-1, 2)) for e2 in (F(1, 2), F(-1, 2))]
        vy = [y + e1 * s + e2 * c for e1 in (F(1, 2), F(-1, 2)) for e2 in (F(1, 2), F(-1, 2))]
        nearwall = min(vx + vy) <= h / 2 or max(vx + vy) >= L0 - h / 2
        is_t = sa >= F(13, 100)
        is_f = nearwall and sa <= F(6, 10)
        if is_t:
            tilt += m
        if is_f:
            frame += m
        if is_t and is_f:
            both += m
    print(f"L0 = {L0}; squares {len(fam)}; T/D = {float(T / D):.6f}")
    print(f"mass/D on FC1 class (folded tilt > 7.45 deg, via sin >= 13/100): {float(tilt / D):.6f}  (exact {tilt / D})")
    print(f"mass/D on FRAME class (vertex within h/2 of a wall, sin a <= 6/10): {float(frame / D):.6f}  (exact {frame / D})")
    print(f"mass/D on both: {float(both / D):.6f}")


if __name__ == '__main__':
    main()
