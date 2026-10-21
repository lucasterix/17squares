"""te_top_probe.py -- exact POINT probe (design only) of the lower-right window near 45 degrees
(Team A run 20260924-16, consumer-design).  Own code, Fractions.  Measure-zero statements at five rational tilts
in I_13 u I_14 (up to m = M = 41422/100000 > sqrt2 - 1): the windows x >= 21/10 and x >= 2 of the cell-0102 typing
box (own f) contain no centre of a sign -1 unit square avoiding all 28 si12 XR rectangles.  Not an interval
certificate.  Usage: /opt/homebrew/bin/python3 te_top_probe.py  -> TOP PROBE PASS / FAIL
"""
import math
from fractions import Fraction as Fr

import geom_cd as g
from te_check import te_decide, box_poly

R12 = [g.rect_poly(rx, ry) for (_, _, rx, ry) in g.xrects(g.H_SI12)]
ok = True
for m in (Fr(4122, 10000), Fr(4130, 10000), Fr(4138, 10000), Fr(41421, 100000), Fr(41422, 100000)):
    c, a = g.frame(m, -1)
    K = g.square_poly(Fr(0), Fr(0), c, a)
    f = g.fval(m)
    zx = (g.S + f / 2, g.EX - f / 2)
    zy = (2 * g.S + f / 2, g.EY - f / 2)
    for (name, x0) in (("x>=21/10", Fr(21, 10)), ("x>=2", Fr(2))):
        z = te_decide(K, R12, box_poly((x0, zx[1]), zy))
        ok = ok and z is None
        print("m=%s (t=%.5f deg) window %s: %s" % (m, 2 * math.degrees(math.atan(float(m))), name,
              "EMPTY" if z is None else "feasible centre (%.6f, %.6f)" % (float(z[0]), float(z[1]))))
print("TOP PROBE PASS" if ok else "TOP PROBE FAIL")
