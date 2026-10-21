"""xa_controls.py -- auditor's negative controls for the band-area budget (own code).

E1 (archive/legacy_workspace/candidate_data.json, 60-digit decimals read as exact rationals; each
square is the parallelogram centre + (+-1/2)(c, s) + (+-1/2)(-s, c)) and Team B's exact rational
E1 at L = V (git show 49d4f23:...e1_rational_at_V.json):
  * number of tilts > 1/64 rad (tan t compared with a bracket of tan(1/64));
  * exact uniform and edge-weight band areas (cell clipping, auditor's own routine) summed over
    the 17 squares: must be <= 16 h^2 (Theorems 3.2 / 3.6 must not be contradicted);
  * tilt-0 squares: band area >= h^2 (Lemma 3.1);
  * the pointwise certified form: sum_i M(t_i) <= 16 with M = 1 at tilt <= 1/64 rad,
    M = certified mu on (1/64 rad, 20 deg], 0 above.
  * 4x4 axis grid: equality 16 h^2 (both weights).
For E1-at-V also: exact admissibility spot check (containment of all vertices in [0,V]^2 and
unit edge vectors: c^2 + s^2 = 1 exactly).
Replay: /opt/homebrew/bin/python3 xa_controls.py  -> XA_CONTROLS PASS
"""
import json
import os
import subprocess
from fractions import Fraction as F

from xa_kernel import V, S as SP, D as DG, H as HB, sin_br, cos_br, DELTA_RAD
from xa_area_selftest import rect_area
from xa_area import fl, PHI_EDGE, THIRD

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
H2 = HB * HB
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"
SIN_D = sin_br(DELTA_RAD)
COS_D = cos_br(DELTA_RAD)
TAN_D_LO = SIN_D[0] / COS_D[1]
TAN_D_HI = SIN_D[1] / COS_D[0]


def poly(q):
    x, y, c, s = F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])
    return [(x + (a * c - b * s) / 2, y + (a * s + b * c) / 2) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]


def weighted_area(P, kind):
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    pieces = [(F(0), HB, F(1))] if kind == "uniform" else [(i * THIRD, (i + 1) * THIRD, PHI_EDGE[i]) for i in range(3)]
    tot = F(0)
    for k in range(fl(min(xs) - DG, SP) - 1, fl(max(xs) - DG, SP) + 2):
        for l in range(fl(min(ys) - DG, SP) - 1, fl(max(ys) - DG, SP) + 2):
            for a0, a1, pa in pieces:
                for b0, b1, pb in pieces:
                    X0, X1 = DG + k * SP + a0, DG + k * SP + a1
                    Y0, Y1 = DG + l * SP + b0, DG + l * SP + b1
                    if X1 <= min(xs) or X0 >= max(xs) or Y1 <= min(ys) or Y0 >= max(ys):
                        continue
                    tot += pa * pb * rect_area(P, X0, X1, Y0, Y1)
    return tot


def tilted(q):
    c, s = abs(F(q["cos"])), abs(F(q["sin"]))
    r = min(c, s) / max(c, s)            # = tan(unsigned tilt) for a rotation (up to scaling)
    if r > TAN_D_HI:
        return True
    if r < TAN_D_LO:
        return False
    raise AssertionError("undecided tilt")


def mu_table():
    d = json.load(open(os.path.join(HERE, "xa_area_uniform.json")))
    assert d["all_ok"]
    return [(r["lo"], F(r["hi"]), F(r["target"])) for r in d["results"]]


def M_of_tan(r, table):
    """certified lower bound of mu at the unsigned tilt with tan = r (for tilted squares).
    Uses only: tilt > 20 deg => M = 0 (tan 20 deg > 0.3639); otherwise we do not need it here."""
    if r > F(3640, 10000):
        return F(0)
    raise AssertionError("E1 tilt below 20 deg not expected")


def analyse(squares, label, table, exact_rot=False):
    assert len(squares) == 17
    out = {}
    k = sum(1 for q in squares if tilted(q))
    out["tilts_gt_1/64rad"] = k
    tot_u = F(0)
    tot_e = F(0)
    Msum = F(0)
    for q in squares:
        P = poly(q)
        au = weighted_area(P, "uniform")
        ae = weighted_area(P, "edge")
        tot_u += au
        tot_e += ae
        if not tilted(q):
            assert au >= H2 and ae >= H2, (label, q)
            Msum += 1
        else:
            c, s = abs(F(q["cos"])), abs(F(q["sin"]))
            Msum += M_of_tan(min(c, s) / max(c, s), table)
        if exact_rot:
            assert F(q["cos"]) ** 2 + F(q["sin"]) ** 2 == 1
            for (x, y) in P:
                assert 0 <= x <= V and 0 <= y <= V
    assert tot_u <= 16 * H2 and tot_e <= 16 * H2 and Msum <= 16
    out["uniform_sum_over_h2"] = round(float(tot_u / H2), 6)
    out["edge_sum_over_h2"] = round(float(tot_e / H2), 6)
    out["sum_M"] = str(Msum)
    return out


def main():
    table = mu_table()
    res = {}
    e1 = json.load(open(os.path.join(ROOT, "archive", "legacy_workspace", "candidate_data.json")))
    res["E1_legacy"] = analyse(e1["squares"], "E1", table)
    raw = subprocess.run([GIT, "-C", ROOT, "show",
                          "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         capture_output=True, check=True).stdout
    ev = json.loads(raw)
    assert F(ev["L"]) == V
    res["E1_at_V"] = analyse(ev["squares"], "E1V", table, exact_rot=True)
    for key in ("E1_legacy", "E1_at_V"):
        assert res[key]["tilts_gt_1/64rad"] == 7          # k = 7: not in R-C (k = 4)
    grid = [{"x": str(F(1, 2) + i), "y": str(F(1, 2) + j), "cos": "1", "sin": "0"} for i in range(4) for j in range(4)]
    tu = sum(weighted_area(poly(q), "uniform") for q in grid)
    te = sum(weighted_area(poly(q), "edge") for q in grid)
    assert tu == 16 * H2 and te == 16 * H2
    res["grid4x4"] = "equality 16 h^2 for both weights"
    json.dump(res, open(os.path.join(HERE, "xa_controls.json"), "w"), indent=1)
    print(res)
    print("XA_CONTROLS PASS")


if __name__ == "__main__":
    main()
