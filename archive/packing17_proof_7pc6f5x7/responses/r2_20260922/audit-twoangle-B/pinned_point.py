"""Exact rational interior point certifying that the theorem's extremal pair (cell (1,1)) violates a pinned rectangle."""
from fractions import Fraction as F
from sat_exact import *
import json
L = F(11689, 2500); s = F(3937, 4000); d = L - 4*s; g = L - 4; D = s + d
dat = json.load(open("ceiling_witness.json"))
c, sn = F(dat["rotation"][0]), F(dat["rotation"][1]); f = F(dat["f"])
k = r = 1
z1 = (k*s + f/2, r*s + f/2); z2 = (z1[0] + D - f, z1[1] + D - f)
Q1 = mk(*z1, c, sn); Q2 = mk(*z2, c, sn)
C = [(i*s + d, (i+1)*s) for i in range(4)]; B = [(j + g, j + 1) for j in range(4)]
found = []
for (Q, name, rect, label) in ((Q1, "Q1", (C[0][0], C[0][1], B[1][0], B[1][1]), "C0 x B1"),
                               (Q1, "Q1", (B[1][0], B[1][1], C[0][0], C[0][1]), "B1 x C0"),
                               (Q2, "Q2", (B[1][0], B[1][1], C[2][0], C[2][1]), "B1 x C2"),
                               (Q2, "Q2", (C[2][0], C[2][1], B[1][0], B[1][1]), "C2 x B1")):
    x0, x1, y0, y1 = rect
    best = None
    N = 60
    for i in range(1, N):
        for j in range(1, N):
            px = x0 + (x1 - x0)*F(i, N); py = y0 + (y1 - y0)*F(j, N)
            if contains_open_point(Q, px, py, strict=True):
                cx, cy, cc, ss = Q
                dx, dy = px - cx, py - cy
                u = dx*cc + dy*ss; v = -dx*ss + dy*cc
                depth = F(1,2) - max(abs(u), abs(v))
                if best is None or depth > best[0]:
                    best = (depth, px, py, u, v)
    if best:
        depth, px, py, u, v = best
        print(name, "meets open", label, "at", (str(px), str(py)), "local coords", (str(u), str(v)), "depth", float(depth))
        found.append(dict(square=name, rect=label, point=[str(px), str(py)], local=[str(u), str(v)]))
    else:
        print(name, label, "no grid point found (SAT said they meet)")
json.dump(found, open("pinned_point.json", "w"), indent=1)
