"""tp_check.py -- independent consistency checks for tp_point.py (own code; exact).

 (1) Soundness of single-square refutation: for random rational centres z in the typing box that lie in NO
     kept box of a depth-6 cover (i.e. in a refuted box), the independent per-line greedy tslib.apl_line
     (with the same tokens, the single T square as obstacle) must report infeasibility on some line of the
     same line set.
 (2) Pair logic: for random pairs of centres that are single-feasible on every line (tslib.apl_line), the
     exact separating-axis test (atc_controls.sat_separated) must report overlap -- as the exclusion claims.
Usage: /opt/homebrew/bin/python3 tp_check.py [samples]  -> TP CHECK PASS / FAIL
"""
import os
import random
import sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tp_point as tp  # noqa: E402
from tslib import Sq, apl_line, token_ranges  # noqa: E402
from atc_controls import sat_separated  # noqa: E402

TOKS = [("F%dF%d" % (k, l),) + token_ranges(('F', k, 'F', l)) for (k, l) in tp.TOK]


def single_feasible(sh, z):
    T = [Sq.from_m(z[0], z[1], tp.M, sh.sign, "T")]
    for (ax, t, slots) in tp.LINES:
        ok, _ = apl_line(TOKS, T, ax, t)
        if not ok:
            return False
    return True


def inside(z, box):
    (x0, x1), (y0, y1) = box
    return x0 <= z[0] <= x1 and y0 <= z[1] <= y1


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    random.seed(20260924)
    fails = 0
    for sign in (-1, 1):
        sh = tp.Shape(sign)
        kept, _ = tp.cover(sh, 6)
        (x0, x1), (y0, y1) = tp.typing_box(sh)
        n_out = n_in_feas = 0
        feas_pts = []
        for _ in range(n):
            z = (x0 + (x1 - x0) * Fr(random.randint(0, 10 ** 6), 10 ** 6),
                 y0 + (y1 - y0) * Fr(random.randint(0, 10 ** 6), 10 ** 6))
            inkept = any(inside(z, b) for (b, _) in kept)
            feas = single_feasible(sh, z)
            if feas:
                feas_pts.append(z)
            if not inkept:
                n_out += 1
                if feas:
                    fails += 1
                    print("SOUNDNESS FAIL: feasible centre in a refuted box", sign, z)
            elif feas:
                n_in_feas += 1
        print("sign %+d: %d samples, %d in refuted boxes (all infeasible by apl_line: %s), %d single-feasible" % (
            sign, n, n_out, fails == 0, len(feas_pts)))
        # (2) pairs of single-feasible centres must overlap
        npairs = 0
        for i in range(len(feas_pts)):
            for j in range(i + 1, len(feas_pts)):
                a = Sq.from_m(feas_pts[i][0], feas_pts[i][1], tp.M, sign, "A")
                b = Sq.from_m(feas_pts[j][0], feas_pts[j][1], tp.M, sign, "B")
                npairs += 1
                if sat_separated(a, b):
                    fails += 1
                    print("PAIR FAIL: two single-feasible centres are separated", feas_pts[i], feas_pts[j])
        print("sign %+d: %d pairs of single-feasible centres, all overlapping: %s" % (sign, npairs, fails == 0))
    print("TP CHECK PASS" if fails == 0 else "TP CHECK FAIL")


if __name__ == "__main__":
    main()
