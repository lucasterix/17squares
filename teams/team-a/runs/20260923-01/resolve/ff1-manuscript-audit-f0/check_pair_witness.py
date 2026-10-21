#!/opt/homebrew/bin/python3
"""Own exact replay of the pair witness described in SOLUTION.tex lines 1480-1488 (M5).
Data (centres and frames) read from the archived certificate as input only; every property is recomputed here.
Replay: /opt/homebrew/bin/python3 check_pair_witness.py"""
import json
from fractions import Fraction as F
P = "../../../../../../archive/packing17_proof_7pc6f5x7/reviews/master_parallel_audit_r2_20260922/phase_witness_certificate.json"
dat = json.load(open(P))
L0 = F(11689, 2500); s = F(3937, 4000); d = L0 - 4 * s; gamma = L0 - 4
sq = []
for key in ("single", "reflected"):
    c = tuple(F(x) for x in dat[key]["centre"]); u = tuple(F(x) for x in dat[key]["u"]); v = tuple(F(x) for x in dat[key]["v"])
    assert u[0] ** 2 + u[1] ** 2 == 1 and v == (-u[1], u[0])
    pts = [(c[0] + a * u[0] / 2 + b * v[0] / 2, c[1] + a * u[1] / 2 + b * v[1] / 2) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    sq.append((c, u, v, pts))
def chord_h(pts, y):
    xs = []
    for i in range(4):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 4]
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    return max(xs) - min(xs) if xs else F(0)
ok = True
for (c, u, v, pts) in sq:
    w = abs(u[0]) + abs(u[1]); f = w - gamma * (w * w - 1)
    ok &= all(0 <= p[0] <= L0 and 0 <= p[1] <= L0 for p in pts)
    kx = [k for k in range(4) if c[0] - f / 2 < (k + 1) * s and c[0] + f / 2 > k * s + d]
    ky = [k for k in range(4) if c[1] - f / 2 < (k + 1) * s and c[1] + f / 2 > k * s + d]
    print("centre", [float(t) for t in c], "tilt frame", u, "A meets bands", kx, "A' meets bands", ky)
dots = lambda a, b: a[0] * b[0] + a[1] * b[1]
def disjoint(P, Q, ns):
    for n in ns:
        a = [dots(n, p) for p in P]; b = [dots(n, p) for p in Q]
        if max(a) <= min(b) or max(b) <= min(a):
            return True
    return False
dis = disjoint(sq[0][3], sq[1][3], [sq[0][1], sq[0][2], sq[1][1], sq[1][2]])
y = F(59, 20)
tot = chord_h(sq[0][3], y) + chord_h(sq[1][3], y)
print("contained:", ok, " interiors disjoint:", dis)
print("y=59/20 in C_2 = (2s+d,3s):", 2 * s + d < y < 3 * s, "; phase b = y-2s in I=(d,s):", d < y - 2 * s < s)
print("chord sum at y=59/20:", tot, "=", float(tot), "; equals 511433/400000:", tot == F(511433, 400000), "; > gamma:", tot > gamma)
