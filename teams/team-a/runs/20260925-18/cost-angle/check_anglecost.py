#!/usr/bin/env python3
"""cost-angle exact controls for thm:anglecost (A-029 lens 1). Non-author.
Exact Fraction arithmetic only. Finite controls, not a continuum proof.
Replay: perl -e 'alarm shift; exec @ARGV' 30 /opt/homebrew/bin/python3 \
  teams/team-a/runs/20260925-18/cost-angle/check_anglecost.py
"""
from fractions import Fraction as F
import random

ok = True
def chk(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name)
    ok = ok and bool(cond)

# (i) constants, section 5
chk("1/sqrt2 > 707/1000", F(707, 1000) ** 2 < F(1, 2))
chk("(653/500)^2 < 1707/1000", F(653, 500) ** 2 < F(1707, 1000))
chk("m(pi/8) > 1153/1000", (1 + F(653, 500)) / 2 == F(1153, 1000))
chk("4(1153/1000)^2-1 > (27/13)^2", 4 * F(1153, 1000) ** 2 - 1 > F(27, 13) ** 2)
chk("27/52 = 1/2 + 1/52", F(27, 52) == F(1, 2) + F(1, 52))
chk("f(pi/4)<3/2 : 2sqrt2<3", 8 < 9)
chk("sqrt(11/2) < 47/20", F(47, 20) ** 2 > F(11, 2))
# eps/10 corollary: 3*(2sqrt2-1)/pi /(4*(47/20+2)) > 1/10, with sqrt2>1414/1000, pi<22/7
lowslope = (2 * F(1414, 1000) - 1) / F(22, 7)
chk("sqrt2>1414/1000", F(1414, 1000) ** 2 < 2)
chk("clipped corollary coefficient > 1/10", 3 * lowslope / (4 * (F(47, 20) + 2)) > F(1, 10))
chk("1+3f<7 and <12 for f<3/2", 1 + 3 * F(3, 2) < 7)

# (ii) polynomial identities at random rational points
rnd = random.Random(20260925)
def rq():
    return F(rnd.randint(-400, 400), rnd.randint(1, 60))
def H(a, b, c):
    return 2 * (a * b + b * c + c * a) - a * a - b * b - c * c
idok = True
for _ in range(300):
    a, b, c, x, y, z, t = (rq() for _ in range(7))
    if H(x, y, z) != 2 * z * (x + y) - z * z - (x - y) ** 2: idok = False
    s = a + b - 2; d = a - b; H0 = 4 * (a + b) - 4 - d * d
    cc = 2 + t
    N = min(a, F(2)) * (b + cc - a) + min(b, F(2)) * (a + cc - b) + 2 * (a + b - cc)
    # identity valid when a,b<=2: use a,b in [1,2]
    a2 = 1 + abs(a) / (1 + abs(a)); b2 = 1 + abs(b) / (1 + abs(b))
    s2 = a2 + b2 - 2; H02 = 4 * (a2 + b2) - 4 - (a2 - b2) ** 2
    N2 = a2 * (b2 + cc - a2) + b2 * (a2 + cc - b2) + 2 * (a2 + b2 - cc)
    if N2 != H02 + s2 * t: idok = False
    if H(a2, b2, cc) != H02 + 2 * s2 * t - t * t: idok = False
    D = H02 + 2 * s2 * t - t * t
    if s2 * D - (H02 + s2 * t) * (s2 - t) != t * (H02 + s2 * s2): idok = False
    if H02 < 4 + 3 * s2: idok = False
chk("polynomial identities (H(x,y,z), N, H, g' numerator, H0>=4+3sigma) at 300 rational points", idok)

# (iii) exact packed-triple controls with Pythagorean rotations
def pyth(p, q):  # rotation with cos=(p^2-q^2)/(p^2+q^2), sin=2pq/(p^2+q^2)
    n = p * p + q * q
    return (F(p * p - q * q, n), F(2 * p * q, n))
ROTS = [(F(1), F(0))] + [pyth(p, q) for p in range(1, 9) for q in range(1, p) ]
def verts(cen, rot):
    c, s = rot; ux = (c / 2, s / 2); uy = (-s / 2, c / 2)
    return [(cen[0] + e1 * ux[0] + e2 * uy[0], cen[1] + e1 * ux[1] + e2 * uy[1]) for e1 in (1, -1) for e2 in (1, -1)]
def interiors_disjoint(c1, r1, c2, r2):
    V1 = verts(c1, r1); V2 = verts(c2, r2)
    for (c, s) in (r1, r2):
        for n in ((c, s), (-s, c)):
            p1 = [n[0] * v[0] + n[1] * v[1] for v in V1]
            p2 = [n[0] * v[0] + n[1] * v[1] for v in V2]
            if max(p1) <= min(p2) or max(p2) <= min(p1):
                return True
    return False
def mrel(r1, r2):  # m of relative rotation, folded: (1+|cos|+|sin|)/2
    c = r1[0] * r2[0] + r1[1] * r2[1]; s = r1[0] * r2[1] - r1[1] * r2[0]
    return (1 + abs(c) + abs(s)) / 2, abs(c) + abs(s)
def qval(P):
    (x1, y1), (x2, y2), (x3, y3) = P
    A2 = (x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)
    if A2 == 0: return None
    Delta = abs(A2) / 2
    sides = []
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        sides.append((P[j][0] - P[k][0]) ** 2 + (P[j][1] - P[k][1]) ** 2)  # opposite vertex i
    a, b, c = sides
    q = Delta
    for i in range(3):
        l2 = sides[i]; o = [sides[j] for j in range(3) if j != i]
        cot = (o[0] + o[1] - l2) / (4 * Delta)
        q -= max(l2 - 2, F(0)) / 4 * cot
    return q, sides
cnt = 0; viol = 0; bigspread = 0; clipped = 0; allshort_big = 0
rng = random.Random(17)
for trial in range(4000):
    rs = [rng.choice(ROTS) for _ in range(3)]
    cen = [(F(0), F(0))]
    for k in (1, 2):
        # place at a random rational point at distance roughly 1..2.2
        R = 1450 if trial % 2 else 2200; cen.append((F(rng.randint(-R, R), 1000), F(rng.randint(-R, R), 1000)))
    if not all(interiors_disjoint(cen[i], rs[i], cen[j], rs[j]) for i in range(3) for j in range(i + 1, 3)):
        continue
    r = qval(cen)
    if r is None: continue
    q, sides = r
    # max orientation distance <-> smallest?? no: m increasing in d_o, so max d_o <-> max (|c|+|s|)
    ms = [mrel(rs[i], rs[j]) for i in range(3) for j in range(i + 1, 3)]
    mmax = max(ms, key=lambda u: u[1])[0]
    f = mmax * mmax
    cnt += 1
    if q * q * 16 < 4 * f - 1: viol += 1; print("VIOLATION first", cen, rs, q, f)
    if max(sides) >= 2:
        clipped += 1
        if q * q * 16 < 1 + 3 * f: viol += 1; print("VIOLATION clipped", cen, rs, q, f)
    # spread >= pi/8 <=> |c|+|s| >= sqrt(1+1/sqrt2); use exact test (|c|+|s|)^2 >= 1 + 1/sqrt2
    w = max(u[1] for u in ms)
    if w * w - 1 > 0 and (w * w - 1) ** 2 * 2 >= 1:
        bigspread += 1
        if not q > F(27, 52): viol += 1; print("VIOLATION 1/52", cen, rs, q)
        if max(sides) <= 2: allshort_big += 1
    if q < F(1, 2): viol += 1; print("VIOLATION q>=1/2", cen, rs, q)
print(f"packed triples tested={cnt} clipped={clipped} spread>=pi/8={bigspread} allshort&spread>=pi/8={allshort_big} violations={viol}")
chk("no control violations", viol == 0)
print("ALL PASS" if ok else "SOME FAIL")
