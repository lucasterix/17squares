"""e1_control.py -- EXACT negative control (own code).  E1 (archive/legacy_workspace/
candidate_data.json, 60-digit decimals read as exact rationals) must not lie in the class C14
that this shard's exclusions concern (EXACTLY three unsigned tilts > 1/64).  The unsigned tilt
t = min over k of |theta - k pi/2| is compared with 1/64 through its sine and cosine:
t > 1/64 iff min(|sin|,|cos|) > sin(1/64) (t in [0, pi/4]).  sin(1/64) is enclosed by
[x - x^3/6, x] with x = 1/64 (alternating series), so the counts below are exact:
'above' needs min(|s|,|c|)/sqrt(s^2+c^2) > 1/64 (stronger than > sin(1/64)),
'below' needs it <= 1/64 - 1/64^3/6.  Normalisation is done with squares, all in Fractions."""
import json, os
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, "../../../../../../archive/legacy_workspace/candidate_data.json"))
d = json.load(open(P))
x = Q(1, 64)
lo_sin = x - x ** 3 / 6
above = below = undecided = 0
for sq in d["squares"]:
    c, s = Q(sq["cos"]), Q(sq["sin"])
    m2 = min(c * c, s * s) / (c * c + s * s)     # sin^2 of the unsigned tilt
    if m2 > x * x:
        above += 1
    elif m2 <= lo_sin * lo_sin:
        below += 1
    else:
        undecided += 1
print("E1: L =", float(Q(d["L"])), "squares", len(d["squares"]), "tilts > 1/64:", above,
      "tilts <= 1/64:", below, "undecided:", undecided)
ok = undecided == 0 and above != 3
print("E1 CONTROL PASS (E1 is not in C14: it does not have exactly three tilts > 1/64)" if ok else "E1 CONTROL FAIL")
