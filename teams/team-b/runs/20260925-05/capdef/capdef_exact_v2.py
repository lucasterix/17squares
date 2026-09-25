"""capdef_exact_v2.py -- continuation of B-015 capdef (new file; v1 frozen).
Exact rational point showing that the single-shift sub-body bound Phi_A (CAPDEF.md s.5, rho = h - u0)
exceeds 1/64 in region II, while the exact relaxation F (two-ended chord, case-verified exactly)
stays below 1/64 there.  One point only: no mesh, no scan.  Stdlib Fractions; explicit raises.
"""
from fractions import Fraction as Fr
import json, sys
def need(c, m):
    if not c:
        raise AssertionError(m)
t = Fr(2, 7)                      # tan(theta/2), theta ~ 0.5507 in (0, pi/4)
need(t * t + 2 * t - 1 < 0, "theta < pi/4")
c = (1 - t * t) / (1 + t * t); s = 2 * t / (1 + t * t)
need(c * c + s * s == 1 and c > s > 0, "c,s")
u0 = (c - s) / 2; u1 = (c + s) / 2
m = Fr(1, 20)                     # rational point on the circle y^2 + b^2 = 1/4
y = Fr(1, 2) * 2 * m / (1 + m * m); b = Fr(1, 2) * (1 - m * m) / (1 + m * m)
need(y * y + b * b == Fr(1, 4) and b > 0 and y > 0, "y,b")
h = u0 + y
need(u0 < h < u1 and 2 * h * h < 1, "region II, h < 1/sqrt2")
# exact A_Q (region II triangle cap), 1/2 - A_Q = int_0^h len_Q
AQ = (u1 - h) ** 2 / (2 * c * s)
# t_+(h): top edge y=1, x = (h - s)/c must lie in [-1/2, 1/2]
xT = (h - s) / c
need(-Fr(1, 2) <= xT <= Fr(1, 2), "top edge case at +h")
tp_plus = (1 - h * s) / c
# t_+(-h): top-left corner disk k=(-1/2,1/2); signed distance d = -h + u0 = -y;
# exit point relative to k: d*n + b*tau = (d c - b s, d s + b c) must have dx <= 0, dy >= 0 (outer arc)
d = -y
dx = d * c - b * s; dy = d * s + b * c
need(dx <= 0 and dy >= 0 and dx * dx + dy * dy == Fr(1, 4), "outer arc case at -h")
tp_minus = u1 + b
wR = tp_plus + tp_minus
F = Fr(1, 2) - AQ - h * wR / 2
# single-shift sub-body bound (rho = h - u0 = y, len_Q(u0) = 1/c)
PhiA = Fr(1, 2) - AQ - (h / 2) * (1 / c + 2 * b)
need(PhiA == (c - s) / (4 * c) + y / (2 * c) - y * y / (2 * c * s) - (u0 + y) * b, "PhiA closed form")
need(PhiA > Fr(1, 64), "PhiA exceeds 1/64")
need(F < Fr(1, 64), "F below 1/64 at this point")
need(F < PhiA, "consistency")
# main-case closed form (CAPDEF_v2 s.2): F_M = h (1/2 + y s - c b)/(2c) - y^2/(2cs)
need(F == h * (Fr(1, 2) + y * s - c * b) / (2 * c) - y * y / (2 * c * s), "F_M identity")
# trig form with y = sin(phi)/2, b = cos(phi)/2: 8c F_M = (c-s+S)(1-cC+sS) - S^2/s
S = 2 * y; C = 2 * b
need(8 * c * F == (c - s + S) * (1 - c * C + s * S) - S * S / s, "trig form")
out = {"t": str(t), "c": str(c), "s": str(s), "y": str(y), "b": str(b), "h": str(h),
       "F": str(F), "F_float": float(F), "PhiA": str(PhiA), "PhiA_float": float(PhiA),
       "one_64": 1 / 64, "status": "PASS"}
json.dump(out, sys.stdout, indent=1, sort_keys=True); sys.stdout.write("\n")
