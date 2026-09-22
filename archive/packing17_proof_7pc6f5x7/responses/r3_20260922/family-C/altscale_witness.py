"""EXACT witness for the relaxation R at the ALTERNATIVE core side s' = 12303/12500 = 0.98424
(official s = 3937/4000 = 0.98425).  Same L_0 = 11689/2500, gamma = L_0 - 4, d' = L_0 - 4 s'.
At s' we have gamma + d' > sqrt2 (so the anisotropic hitting theorem fails there), and the
45-degree-type square Q_2 hides its fat interval inside the gap [3s', 3s'+d'].
Every constraint atom of R(r=3, kappa==1) is evaluated exactly with Fractions.
This is NOT a packing and NOT a witness at the official scale; it shows that any exclusion of
the fifteen-core class through R must use s > s* = (2L-4-sqrt2)/4 (equivalently gamma+d < sqrt2).
"""
from fractions import Fraction as F
import json
import pairgeom as pg

L, g = pg.L, pg.G
s2 = F(12303, 12500)
d2 = L - 4 * s2
assert 4 * s2 < L < 5 * s2
print("s' =", s2, float(s2), " d' =", d2, float(d2), " gamma+d' =", g + d2, float(g + d2), " (gamma+d')^2 - 2 =", (g + d2)**2 - 2, ">0:", (g + d2)**2 > 2)
# core-side validity: s' <= ell(1/64) >= 1548095/1572864 (master's Taylor bound)
ell_lb = F(1548095, 1572864)
print("s' <= 1548095/1572864 (Taylor lower bound of ell(1/64)):", s2 <= ell_lb, float(ell_lb))

u2 = (F(4059, 5741), F(4060, 5741)); assert u2[0]**2 + u2[1]**2 == 1   # (m,n)=(70,29): tilt 45 deg - 1.23e-4 rad
w2 = u2[0] + u2[1]; f2 = w2 - g * (w2 * w2 - 1)
print("f2 =", f2, float(f2), " d' - f2 =", d2 - f2, float(d2 - f2), ">0:", d2 - f2 > 0)
z2 = (3 * s2 + d2 / 2 - F(1, 100000), 3 + g / 2 + F(1, 200000))   # fat interval inside the gap [3s', 3s'+d']
u1 = (F(45, 53), F(28, 53)); assert u1[0]**2 + u1[1]**2 == 1
z1 = (F(1634, 1000), F(3981, 1000))
r = 3; br = (d2, s2, s2)                        # kappa == 1
out = pg.evaluate((z1, u1), (z2, u2), r, br, s=s2, d=d2, gamma=g, L_=L, detail=True, signed=True)
worst = sorted(out, key=lambda t: -t[1])[:6]
nonkappa = max(v for n, v in out if not n.startswith("kappa"))
print("max signed excess over non-kappa atoms (must be < 0 for a strict margin):", nonkappa, float(nonkappa))
print("atoms:", len(out), " max signed excess:", worst[0][1], float(worst[0][1]))
for n, v in worst: print("   ", float(v), n)
ok = all(v <= 0 for _, v in out)
print("RESULT at s' =", s2, ":", "PASS (every atom has excess <= 0)" if ok else "FAIL")
# fat intervals & phase data
w1 = u1[0] + u1[1]; f1 = w1 - g * (w1 * w1 - 1)
A1 = (z1[0] - f1 / 2, z1[0] + f1 / 2); A2 = (z2[0] - f2 / 2, z2[0] + f2 / 2)
A1y = (z1[1] - f1 / 2, z1[1] + f1 / 2); A2y = (z2[1] - f2 / 2, z2[1] + f2 / 2)
C = pg.bands(s2, d2)
print("A1 =", [float(t) for t in A1], "subset [s',2s'+d'] =", s2 <= A1[0] and A1[1] <= 2 * s2 + d2, " meets C1:", A1[0] < C[1][1] and A1[1] > C[1][0])
print("A2 =", [float(t) for t in A2], "subset gap [3s',3s'+d'] =", 3 * s2 <= A2[0] and A2[1] <= 3 * s2 + d2, " (meets NO band)")
print("A1' =", [float(t) for t in A1y], "A2' =", [float(t) for t in A2y], " both subset [3s',L]:", 3 * s2 <= A1y[0] and A2y[0] >= 3 * s2 and A1y[1] <= L and A2y[1] <= L)
T1 = (max(A1[0], C[1][0]) - s2, min(A1[1], C[1][1]) - s2)
print("T1 = (A1 ∩ C1) - s' =", T1, [float(t) for t in T1])
V1, V2 = pg.vertices(z1, u1), pg.vertices(z2, u2)
gap, ax = pg.sat_gap(V1, V2, [u1, (-u1[1], u1[0]), u2, (-u2[1], u2[0])])
print("separating axis", ax, "gap", gap, float(gap))
json.dump({"scale": {"L": str(L), "s_prime": str(s2), "d_prime": str(d2), "gamma": str(g)},
           "r": r, "breaks": [str(t) for t in br], "kappa": "constant 1",
           "Q1": {"z": [str(t) for t in z1], "u": [str(t) for t in u1], "A_x": [str(t) for t in A1], "A_y": [str(t) for t in A1y], "T1": [str(t) for t in T1]},
           "Q2": {"z": [str(t) for t in z2], "u": [str(t) for t in u2], "A_x": [str(t) for t in A2], "A_y": [str(t) for t in A2y], "note": "A_x inside the gap [3s',3s'+d'], meets no band"},
           "separation": {"axis": [str(t) for t in ax], "gap": str(gap)},
           "atoms": [(n, str(v)) for n, v in out], "max_excess": str(worst[0][1]), "status": "PASS" if ok else "FAIL",
           "scope": "witness for the RELAXATION at core side s'=12303/12500 only; not a packing; not the official scale"},
          open("altscale_witness.json", "w"), indent=1)
