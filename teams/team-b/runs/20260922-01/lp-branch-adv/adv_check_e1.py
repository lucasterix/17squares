"""Item 5: independent exact check that lp-branch/e1_rational_at_V.json is an
admissible 17-packing in [0,V]^2, V = 11689/2500.

Checks (all Fraction):
  - L field equals V; 17 squares; each (cos, sin) is an exact rotation;
  - containment of all four exact vertices in [0,V]^2 (plus min slack);
  - all 136 pairs: (a) own SAT branch test with general support function and
    Step-0 assertion, (b) own exact clipping area == 0; (a) and (b) must agree;
  - comparison with archive E1 (float display only: displacement of the
    centres/angles relative to the V/U-scaled archive packing).

Replay (from this directory):  python adv_check_e1.py
Expected last line:  E1-AT-V CHECK PASS
"""
import json, math, os
from fractions import Fraction as F
from adv_core import (V, is_rotation, inside_box, square_vertices, sat_branches,
                      interiors_meet, common_tau, fl)

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "lp-branch", "e1_rational_at_V.json")
ARCH = os.path.join(HERE, "..", "..", "..", "..", "..", "archive", "legacy_workspace", "candidate_data.json")


def main():
    bad = []
    d = json.load(open(SRC))
    L = F(d["L"])
    if L != V:
        bad.append("L != V")
    sq = [((F(q["x"]), F(q["y"])), F(q["cos"]), F(q["sin"])) for q in d["squares"]]
    if len(sq) != 17:
        bad.append("not 17 squares")
    for i, (a, c, s) in enumerate(sq):
        if not is_rotation(c, s):
            bad.append("square %d: cos^2+sin^2 != 1" % i)
        if not inside_box(a, c, s, V):
            bad.append("square %d not contained" % i)
    # containment slack (exact min over vertices of distance to walls)
    slack = min(min(x, y, V - x, V - y) for (a, c, s) in sq for (x, y) in square_vertices(a, c, s))
    # pairs
    npairs, touching_margin = 0, None
    for i in range(17):
        for j in range(i + 1, 17):
            npairs += 1
            ai, ci, si = sq[i]
            aj, cj, sj = sq[j]
            sat = sat_branches(ai, ci, si, aj, cj, sj)
            meet = interiors_meet(ai, ci, si, aj, cj, sj)
            if (not sat) or meet:
                bad.append("pair (%d,%d): sat=%s meet=%s" % (i, j, sat, meet))
            # best exact separation margin over the 8 branches
            T = common_tau(ci, si, cj, sj)
            dd = (aj[0] - ai[0], aj[1] - ai[1])
            best = None
            for (c, s) in ((ci, si), (cj, sj)):
                for n in ((c, s), (-s, c)):
                    v = abs(n[0] * dd[0] + n[1] * dd[1]) - T
                    best = v if best is None or v > best else best
            touching_margin = best if touching_margin is None or best < touching_margin else touching_margin
    print("squares: %d, pairs checked: %d" % (len(sq), npairs))
    print("min wall slack (exact, shown as float) = %.3e" % fl(slack))
    print("min over pairs of best branch margin (exact, shown as float) = %.3e" % fl(touching_margin))
    # comparison with the archive E1 (display only)
    try:
        e = json.load(open(ARCH))
        U = F(e["L"])
        lam = V / U
        dmax, amax = 0.0, 0.0
        for k, q in enumerate(e["squares"]):
            x = V / 2 + lam * (F(q["x"]) - U / 2)
            y = V / 2 + lam * (F(q["y"]) - U / 2)
            (xa, ya), c, s = sq[k]
            dmax = max(dmax, abs(fl(x - xa)), abs(fl(y - ya)))
            th0 = float(q["theta"]) if "theta" in q else math.atan2(float(q["sin"]), float(q["cos"]))
            th1 = math.atan2(fl(s), fl(c))
            dth = (th1 - th0 + math.pi / 4) % (math.pi / 2) - math.pi / 4
            amax = max(amax, abs(dth))
        print("vs archive E1 scaled by V/U (float display): max centre diff %.2e, max angle diff (mod 90) %.2e rad"
              % (dmax, amax))
    except Exception as ex:  # display only
        print("archive comparison skipped:", ex)
    for b in bad[:10]:
        print("FAIL:", b)
    print("E1-AT-V CHECK", "PASS" if not bad else "FAIL (%d)" % len(bad))


if __name__ == "__main__":
    main()
