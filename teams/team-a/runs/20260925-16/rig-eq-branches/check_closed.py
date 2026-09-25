#!/usr/bin/env python3
"""Exact spot controls for the audit of lem:closedbranches (A-028, lens 1b).
Written AFTER the analysis in REPORT.txt. Fraction only; no floats in any assertion.
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/rig-eq-branches/check_closed.py
(from the worktree root). Never run with python -O."""
from fractions import Fraction as F
import json, subprocess, itertools, random

K = F(50, 21)
out = []

# 1. Identity z - e{1+K(t-y)} = (1-Ky)(z-e) + K(t-D), D=xt-yz, e=x-1 (polynomial of degree 2;
#    hand-expanded in REPORT; here checked at 200 random rational points as a control only).
rnd = random.Random(17)
for _ in range(200):
    x, y, z, t = (F(rnd.randint(-999, 999), rnd.randint(1, 999)) for _ in range(4))
    e = x - 1; D = x*t - y*z
    assert z - e*(1 + K*(t - y)) == (1 - K*y)*(z - e) + K*(t - D)
out.append("identity: 200/200 exact points agree (hand expansion is the proof)")

# 2. Equality family E_y = (1,y,0,1,0,0) satisfies all eight closed systems with D=1, on z=0.
def rows(x, y, z, t, q, r):
    A0 = x*(1+q*q) >= 1+abs(q)
    A1 = x*(1-q*q) + 2*y*q >= 1+abs(q)
    B0 = t*(1+r*r) >= 1+abs(r)
    B1 = t*(1-r*r) - 2*z*r >= 1+abs(r)
    rhs = (1+q*r)*(1+q*r+abs(r-q))
    Cq = ((x-z)*(1-q*q) + 2*(y-t)*q)*(1+r*r) >= rhs
    Cr = ((x-z)*(1-r*r) + 2*(y-t)*r)*(1+q*q) >= rhs
    return A0, A1, B0, B1, Cq, Cr
for y in [F(0), F(1, 4), F(21, 50), F(49, 100)]:
    x, z, t, q, r = F(1), F(0), F(1), F(0), F(0)
    A0, A1, B0, B1, Cq, Cr = rows(x, y, z, t, q, r)
    assert all([A0, A1, B0, B1, Cq, Cr])
    assert x*t - y*z == 1 and (x-z)**2 + (t-y)**2 <= 2 and x*x+y*y < F(5, 4) and z*z+t*t < F(5, 4)
out.append("E_y (1,y,0,1,0,0), y in {0,1/4,21/50,49/100}: all 8 closed systems hold, D=1, z=0 (outside 0<z)")
# mirror (1,0,z,1,0,0), z>0: C_q and C_r fail (owned by negative vertical; reflection maps it to E_y)
A0, A1, B0, B1, Cq, Cr = rows(F(1), F(0), F(1, 4), F(1), F(0), F(0))
assert not Cq and not Cr
out.append("mirror (1,0,1/4,1,0,0): C_q, C_r both fail -> reflected into E_y, as in thm:reduction")

# 3. Constants re-checked exactly.
assert 1/K == F(21, 50)
assert K*F(5, 4)/4 == F(125, 168) and F(125, 168) < 1
assert F(255625, 410881) > F(3, 5)
assert F(9, 8)*F(200, 641) - F(1, 2)*F(609, 641) == -F(159, 1282)
assert F(3, 4) - F(21, 50) == F(33, 100) and 1 - 2*F(33, 100) == F(17, 50)
assert F(28, 25)**2 > F(5, 4) and F(9, 8)**2 > F(5, 4)
assert 2*(F(28, 25) - F(21, 50)) - F(3, 5) == F(4, 5)     # endpoint y=21/50 needs t<28/25 strict
assert 2*(F(28, 25) - F(1, 3)) - F(3, 5) == F(73, 75)
assert F(73, 75)*F(5, 4) == F(73, 60) and F(73, 60) < F(7, 4) and F(30, 17) < 2
assert F(5, 2)*F(28, 25) == F(14, 5) and F(14, 5)*F(1, 3) == F(14, 15)
out.append("constants: 21/50, 125/168<1, 255625/410881>3/5, 159/1282, 33/100, 17/50, 4/5, 73/75, 73/60, 14/15 exact")

# 4. Endpoint slack: (x-z)(1-c_q) = 2a^2(x-z)/(1+a^2) > 0 for a=-q in (0,4/25], x-z>1/2.
for a in [F(1, 10**6), F(1, 25), F(4, 25)]:
    cq = (1 - a*a)/(1 + a*a)
    assert 1 - cq == 2*a*a/(1 + a*a) and 1 - cq > 0
out.append("endpoint slack 1-c_q = 2a^2/(1+a^2) > 0 for a>0 (exact)")

# 5. Negative control (informative): E1 centre triangles with all squared sides <= 2: min of 2*area.
raw = subprocess.run(["/Library/Developer/CommandLineTools/usr/bin/git", "show",
                      "2a892cb:archive/legacy_workspace/candidate_data.json"],
                     capture_output=True, text=True, check=True).stdout
dat = json.loads(raw)
P = [(F(s["x"]), F(s["y"])) for s in dat["squares"]]
mins = None; cnt = 0
for i, j, k in itertools.combinations(range(len(P)), 3):
    (a1, b1), (a2, b2), (a3, b3) = P[i], P[j], P[k]
    d = lambda u, v: (u[0]-v[0])**2 + (u[1]-v[1])**2
    if d(P[i], P[j]) <= 2 and d(P[j], P[k]) <= 2 and d(P[i], P[k]) <= 2:
        cnt += 1
        D = abs((a2-a1)*(b3-b1) - (a3-a1)*(b2-b1))
        mins = D if mins is None or D < mins else mins
assert mins is None or mins >= 1
out.append("E1 (60-digit decimals as exact rationals): %d short triangles, min 2*area = %s (>=1, consistent)"
           % (cnt, "none" if mins is None else format(float(mins), ".12f")))
print("\n".join(out)); print("ALL CHECKS PASS")
