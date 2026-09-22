"""Exact certificate of the near-miss family (gap-hidden 45-degree square).
Configuration N1: r = 3, kappa == 1 (breaks (d, s, s)).
  Q_2: frame (697/985, 696/985) (w = 1393/985, tilt 44.9999 deg), centre (3s + f2/2, 3 + gamma/2):
       its fat interval A_2 = (3s, 3s + f2) is the gap [3s, 3s+d] plus the excess f2 - d.
  Q_1: frame (45/53, 28/53) (tilt 31.89 deg), centre (1634/1000, 3981/1000), forced column 1.
Every constraint atom is evaluated exactly; the ONLY violated atoms must be the four on Q_2's
fat excess (sum + gap in C_2's top and in C_3's bottom), and the total must equal 2(f2-d) + 2(f2-d).
"""
from fractions import Fraction as F
import pairgeom as pg
import json

L, s, d, g = pg.L, pg.S, pg.D, pg.G
def fat(u):
    w = abs(u[0]) + abs(u[1]); return w - g * (w * w - 1), w

u2 = (F(697, 985), F(696, 985)); assert u2[0]**2 + u2[1]**2 == 1
f2, w2 = fat(u2)
print("w2 =", w2, float(w2), " f2 =", f2, float(f2), " f2 - d =", f2 - d, float(f2 - d))
z2 = (3 * s + f2 / 2, 3 + g / 2)
u1 = (F(45, 53), F(28, 53)); assert u1[0]**2 + u1[1]**2 == 1
z1 = (F(1634, 1000), F(3981, 1000))
r = 3; br = (d, s, s)
out = pg.evaluate((z1, u1), (z2, u2), r, br, detail=True)
bad = [(n, v) for n, v in out if v > 0]
print("atoms:", len(out), "violated:", len(bad))
for n, v in bad: print("  VIOL", n, v, float(v))
tot = sum(v for _, v in bad)
print("total violation =", tot, float(tot), " 4(f2-d) =", 4 * (f2 - d), float(4 * (f2 - d)))
# theoretical limit at exactly 45 degrees: 4(sqrt2 - gamma - d); (gamma+d) = 7071/5000
print("gamma + d =", g + d, "; (gamma+d)^2 =", (g + d)**2, "< 2 ?", (g + d)**2 < 2)
print("sqrt2 - gamma - d ~", 2**0.5 - float(g + d), " 4x ~", 4 * (2**0.5 - float(g + d)))
# Now shift Q_2 so that the whole excess lies on one side (C_3 bottom): x2 = 3s + d - f2/2  -> poke into C_2? no: A_2=(3s+d-f2, 3s+d): pokes below 3s into C_2's top
z2b = (3 * s + d - f2 / 2, 3 + g / 2)
out_b = pg.evaluate((z1, u1), (z2b, u2), r, br, detail=True)
bad_b = [(n, v) for n, v in out_b if v > 0]
print("one-sided variant: violated atoms", len(bad_b), [(n, str(v)) for n, v in bad_b], "total", sum(v for _, v in bad_b), float(sum(v for _, v in bad_b)))
json.dump({"config_N1": {"r": r, "breaks": [str(t) for t in br], "z1": [str(t) for t in z1], "u1": [str(t) for t in u1],
                          "z2": [str(t) for t in z2], "u2": [str(t) for t in u2]},
           "violated_atoms": [(n, str(v)) for n, v in bad], "total": str(tot), "four_times_f2_minus_d": str(4 * (f2 - d)),
           "one_sided_variant": {"z2": [str(t) for t in z2b], "violated": [(n, str(v)) for n, v in bad_b], "total": str(sum(v for _, v in bad_b))},
           "status": "NEAR-MISS (not a witness): all atoms exact"}, open("nearmiss_N1.json", "w"), indent=1)
