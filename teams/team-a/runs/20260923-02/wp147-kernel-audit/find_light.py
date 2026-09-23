#!/usr/bin/env python3
"""find_light.py -- DISCOVERY (labelled): search light admissible placements of the
frozen 147/32 certificate.  Random restarts + greedy coordinate moves; the search is
heuristic, but every reported weight and every admissibility claim is exact
(certtools.weight / certtools.contained, integers only).  Output: light_placements.json.
The placements are used as exact anchors for the forced-failure mutation tests
(audit_mutations.py); nothing here is a coverage claim.
Replay: /opt/homebrew/bin/python3 find_light.py
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import certtools as C  # noqa: E402

RUN = os.path.dirname(HERE)
CERT = os.path.join(RUN, "wp147-kernel", "inputs", "WP_L1176_256.txt")
K, Lint, W0, pts = C.parse(open(CERT).read())
ONE = 1 << C.SC
TT = 1 << C.TM
L = Lint << (C.SC - K)


def rand_adm(rng, region=None):
    while True:
        if region is None:
            M = rng.randint(0, TT)
            CX = rng.randint(ONE // 2, L // 2)
            CY = rng.randint(ONE // 2, L // 2)
        else:
            (x0, x1, y0, y1, m0, m1) = region
            CX, CY, M = rng.randint(x0, x1), rng.randint(y0, y1), rng.randint(m0, m1)
        if C.contained(K, Lint, CX, CY, M):
            return CX, CY, M


def descend(CX, CY, M, wt, rng, steps=60):
    step_c = ONE >> 6
    step_m = TT >> 6
    for _ in range(steps):
        improved = False
        for (dx, dy, dm) in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                             (1, 1, 0), (-1, -1, 0), (1, -1, 0), (-1, 1, 0)):
            c = (CX + dx * step_c, CY + dy * step_c, max(0, min(TT, M + dm * step_m)))
            if 2 * c[0] > L or 2 * c[1] > L or not C.contained(K, Lint, *c):
                continue
            w = C.weight(K, pts, *c)
            if w < wt:
                CX, CY, M, wt, improved = c[0], c[1], c[2], w, True
                break
        if not improved:
            step_c >>= 1
            step_m >>= 1
            if step_c < (ONE >> 30):
                break
    return CX, CY, M, wt


def main():
    rng = random.Random(4711)
    found = []
    # regions: the whole reduced domain, and the top box of task 1366 (smallest slack)
    # task 1366: ix = 1366 // 160 = 8, iy = (1366 % 160) // 8 = 10, im = 6 (breakpoints re-derived)
    S = K + 36
    lo, hi = 1 << (S - 1), Lint << (S - K - 1)
    sh = S - C.SC

    def bp(i, g):
        return (lo + (hi - lo) * i // g) >> sh
    reg1366 = (bp(8, 20), bp(9, 20), bp(10, 20), bp(11, 20), TT * 6 // 8, TT * 7 // 8)
    for (region, n) in ((None, 40), (reg1366, 40)):
        for _ in range(n):
            CX, CY, M = rand_adm(rng, region)
            w = C.weight(K, pts, CX, CY, M)
            CX, CY, M, w = descend(CX, CY, M, w, rng)
            found.append((w, CX, CY, M, "all" if region is None else "task1366"))
    found.sort()
    best = []
    for (w, CX, CY, M, tag) in found[:6]:
        assert C.contained(K, Lint, CX, CY, M) and C.weight(K, pts, CX, CY, M) == w
        best.append({"weight": w, "weight_minus_W0": w - W0, "CX": CX, "CY": CY, "M": M,
                     "scale_centre_bits": C.SC, "scale_slope_bits": C.TM, "region": tag,
                     "task": C.task_of(K, Lint, CX, CY, M)})
        print(best[-1])
    json.dump({"note": "DISCOVERY search; weights and containment exact", "W0": W0,
               "placements": best}, open(os.path.join(HERE, "light_placements.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
