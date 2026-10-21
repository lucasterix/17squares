#!/usr/bin/env python3
"""digit_mechanism.py -- resolve/adversary-admit-f0 (finding R-A, mechanism; resolver-written).

For the family F<m>_feas of indep_cert.build (L = 6, 17 squares on the 6/5 grid,
t_k = (k+1)/10^m), computes with its own formula the exact gap of every pair on every
edge normal n of either square,
    gap(n) = |(a_j - a_i).n| - h_i(n) - h_j(n),   h_k(n) = (|u_k.n| + |v_k.n|)/2,
and reports the minimum number of decimal digits of max(|numerator|, denominator) over all
544 = 136*4 gaps, and over all 17*4 wall margins (L - x - w etc.).  If the minimum over the
gaps exceeds 4300, then str() of ANY pair gap (in particular the "tightest separated pair"
string built unconditionally at line 324 of the object) raises ValueError under Python's
default 4300-digit int->str limit, whichever pair is tightest.  Digit counts use
len(str(abs(int))) with the limit lifted in THIS process only.
Replay:  /opt/homebrew/bin/python3 digit_mechanism.py 1100 1060 1000
"""
import sys
from fractions import Fraction as F

import indep_cert as C

sys.set_int_max_str_digits(0)


def digits(q):
    return max(len(str(abs(q.numerator))), len(str(q.denominator)))


def main(ms):
    for m in ms:
        d = C.build(m, "feas")
        L = C.rat(d["L"])
        sq = [tuple(C.rat(r[k]) for k in ("x", "y", "cos", "sin")) for r in d["squares"]]
        gd = []
        for i in range(17):
            for j in range(i + 1, 17):
                xi, yi, ci, si = sq[i]
                xj, yj, cj, sj = sq[j]
                dv = (xj - xi, yj - yi)
                for n in ((ci, si), (-si, ci), (cj, sj), (-sj, cj)):
                    h = lambda c, s: (abs(c * n[0] + s * n[1]) + abs(-s * n[0] + c * n[1])) / 2
                    gap = abs(dv[0] * n[0] + dv[1] * n[1]) - h(ci, si) - h(cj, sj)
                    gd.append(digits(gap))
        wd = []
        for (x, y, c, s) in sq:
            w = (abs(c) + abs(s)) / 2
            wd += [digits(x - w), digits(L - x - w), digits(y - w), digits(L - y - w)]
        print("m=%d  input parts <= %d digits;  pair gaps: min %d / max %d digits;  wall margins: max %d digits;"
              "  every gap string exceeds 4300 digits: %s" % (
                  m, max(digits(q[k]) for q in sq for k in range(4)), min(gd), max(gd), max(wd), min(gd) > 4300))


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [1100])
