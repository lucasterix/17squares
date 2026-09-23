#!/usr/bin/env python3
"""Exact checks for the resolution of xaudit-fourteen-core finding f2
("coverage map vs Team B VOIDBUDGET", weakest step 7).

Replay (from this directory, standard library, fractions.Fraction only):
    /opt/homebrew/bin/python3 vb_c14_check.py
Expected last line: VB_C14 PASS

Parts
  A. Corollary 5 arithmetic (TEAM-B-R01-VOIDBUDGET @ 49d4f23): psi*, v0, ve,
     the m2 = 0 table, and ALL (k, m1, m2) with m1 + m2 <= 12 satisfying
     k psi* + m1 v0 + m2 ve > V^2 - 17 (confirms the auditor's list), plus the
     two inequalities the repair needs: 2 psi* + 10 ve <= V^2 - 17 and
     psi* + 12 ve <= V^2 - 17.
  B. Area facts of the repair: (V-2h*)(V-h*) < 14, (V-h*)^2 < 17,
     4 h*^2 < 17, 1/64 < h*, 5 h*^2 > 1, h*^2 <= 1/2, arctan(3/4) > 1/64.
  C. Exact TESTS (not a proof; the proof is the hand argument in REPORT.txt)
     of the wall-triangle lemma: for rational rotations with min(sin,cos) >= h*
     at extreme admissible positions meeting the floor strip, an explicit point
     p + r(+-2, 1) lies in int Delta^-(X, e) and in int T_b(h*), for both
     edges e at the lowest vertex p.
  D. Negative controls: E1 at U (archive, 60-digit decimals read as exact
     rationals) and Team B's rational E1 at V (git show 49d4f23:...): number of
     squares of tilt <= 1/64 (must be < 14, i.e. E1 is outside the lemma's
     domain), and per wall whether some square meets Sigma_w(h*) and whether the
     wall is all-apex.
Floats appear only in printed summaries.
"""
from fractions import Fraction as F
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
GIT = "/Library/Developer/CommandLineTools/usr/bin/git"

V = F(11689, 2500)
HS = F(6686, 10000)          # h*
TT = F(1, 64)                # tan tau
B = V * V - 17               # void budget at L = V

# ---------------- A. Corollary 5 arithmetic ----------------
def psi(L, h):
    return L * L * h / (2 * (L + 2 * h))

PSI = psi(V, HS)
s2t = 2 * TT / (1 + TT * TT)          # sin 2 tau
assert s2t == F(128, 4097)
VE = (F(24, 25) - s2t) / 4            # sin 2 t0 = 24/25 (tan t0 = 3/4)
V0 = VE - F(1, 8)
assert V0 == F(87831, 819400) and VE == F(23782, 102425)
assert V0 < VE

# m2 = 0 table (m1 unrestricted): minimal m1 with k psi + m1 v0 > B
table = {}
for k in range(5):
    m1 = 0
    while not (k * PSI + m1 * V0 > B):
        m1 += 1
    table[k] = m1
assert table == {4: 0, 3: 12, 2: 23, 1: 35, 0: 46}, table

# all (k, m1, m2) with m1 + m2 <= 12 satisfying the inequality
hits = [(k, m1, m2) for k in range(5) for m1 in range(13) for m2 in range(13 - m1)
        if k * PSI + m1 * V0 + m2 * VE > B]
hits_k2 = sorted(t[1:] for t in hits if t[0] == 2)
assert hits_k2 == [(0, 11), (0, 12), (1, 11), (2, 10)], hits_k2
assert not any(t[0] <= 1 for t in hits)
assert all(t[1] + t[2] >= 11 for t in hits if t[0] == 2)
# the two inequalities used by the repair
assert 2 * PSI + 10 * VE <= B          # k = 2 needs m1 + m2 >= 11
assert PSI + 12 * VE <= B              # k <= 1 impossible with <= 12 triangles
# the auditor's near miss (2,1,10) fails
assert not (2 * PSI + V0 + 10 * VE > B)
print("A psi*=%.7f v0=%.7f ve=%.7f V^2-17=%.7f" % (PSI, V0, VE, B))
print("A m2=0 table", table, "; k=2 hits (m1,m2) with m1+m2<=12:", hits_k2)
print("A 2psi*+10ve = %.7f <= %.7f ; psi*+12ve = %.7f" % (2 * PSI + 10 * VE, B, PSI + 12 * VE))

# ---------------- B. area facts ----------------
assert (V - 2 * HS) * (V - HS) < 14      # k >= 3
assert (V - HS) ** 2 < 17               # two empty strips impossible
assert 4 * HS * HS < 17                 # L^2 >= 17 implies L > 2 h*
assert TT < HS and F(1, 64) < HS        # sin(tilt) <= tilt <= 1/64 < h*
assert 5 * HS * HS > 1                  # tan(arcsin h*) > 1/2
assert 2 * HS * HS <= 1                 # h* <= 1/sqrt 2
# arctan(3/4) >= 3/4 - (3/4)^3/3 > 1/64 (alternating series, y = 3/4 < 1)
assert F(3, 4) - F(27, 64) / 3 > F(1, 64)
print("B (V-2h*)(V-h*) = %.6f < 14 ; (V-h*)^2 = %.6f < 17" % ((V - 2 * HS) * (V - HS), (V - HS) ** 2))

# ---------------- C. wall-triangle lemma tests ----------------
def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def strictly_inside(tri, z):
    A, Bv, D = tri
    c1, c2, c3 = cross(A, Bv, z), cross(Bv, D, z), cross(D, A, z)
    return (c1 > 0 and c2 > 0 and c3 > 0) or (c1 < 0 and c2 < 0 and c3 < 0)

def tan_minus_tau(tphi):
    return (tphi - TT) / (1 + tphi * TT)

def delta_minus(A, u, n, tA, tB):
    """Triangle on base A -> A+u, apex on the n side; tA, tB = tan of the
    reduced base angles at A and at A+u.  Apex A + x u + y n with
    y = x tA = (1-x) tB."""
    x = tB / (tA + tB)
    y = tA * x
    Bv = (A[0] + u[0], A[1] + u[1])
    D = (A[0] + x * u[0] + y * n[0], A[1] + x * u[1] + y * n[1])
    return (A, Bv, D)

def in_int_Tb(z, L, h):
    return 0 < z[1] < h and z[1] < z[0] < L - z[1]

pairs = [(F(20, 29), F(21, 29)), (F(21, 29), F(20, 29)),
         (F(119, 169), F(120, 169)), (F(120, 169), F(119, 169)),
         (F(696, 985), F(697, 985)), (F(697, 985), F(696, 985)),
         (F(72, 97), F(65, 97)), (F(65, 97), F(72, 97))]
ntest = 0
for (c, s) in pairs:
    assert c * c + s * s == 1 and min(c, s) >= HS
    for L in (V, F(4124, 1000), F(9, 2)):
        assert L * L >= 17
        for px in (s, s + F(1, 10 ** 6), L / 2, L - c):
            for py in (F(0), HS / 2, HS - F(1, 10 ** 6)):
                # admissibility of X in [0,L]^2
                assert px - s >= 0 and px + c <= L and py >= 0 and py + s + c <= L
                p = (px, py)
                # e2 = [p, p+(c,s)], away-normal (s,-c); base angles alpha, 90-alpha
                T2 = delta_minus(p, (c, s), (s, -c), tan_minus_tau(s / c), tan_minus_tau(c / s))
                # e1 = [p, p+(-s,c)], away-normal (-c,-s); base angles 90-alpha, alpha
                T1 = delta_minus(p, (-s, c), (-c, -s), tan_minus_tau(c / s), tan_minus_tau(s / c))
                for tri, d in ((T2, (2, 1)), (T1, (-2, 1))):
                    ok = False
                    r = F(1, 4)
                    for _ in range(80):
                        z = (px + r * d[0], py + r * d[1])
                        if strictly_inside(tri, z) and in_int_Tb(z, L, HS):
                            ok = True
                            break
                        r /= 2
                    assert ok, (c, s, L, px, py, d)
                    ntest += 1
print("C wall-triangle lemma: %d exact point tests passed (tests, not a proof)" % ntest)

# C-neg: the hypothesis sin t >= h* is used.  Tilt with (c,s)=(4/5,3/5),
# sin t = 3/5 < h*, lowest vertex p = (3/5, 13/20) (meets the floor strip,
# touches the left wall).  Delta^-(X, e1) lies in the closed half-plane
# y >= x (all three vertices do), so it is interior-disjoint from T_b(h*):
# the conclusion "both triangles at p meet int T_b" fails without sin t >= h*.
c, s = F(4, 5), F(3, 5)
p = (F(3, 5), F(13, 20))
assert p[0] - s >= 0 and p[1] < HS and p[1] + s + c <= V
T1 = delta_minus(p, (-s, c), (-c, -s), tan_minus_tau(c / s), tan_minus_tau(s / c))
assert all(v[1] >= v[0] for v in T1)
print("C-neg sin t = 3/5 < h*: Delta^-(X,e1) at p=(3/5,13/20) lies in {y >= x}, misses int T_b (hypothesis needed)")

# ---------------- D. negative controls on E1 ----------------
def load_e1_archive():
    with open(os.path.join(ROOT, "archive/legacy_workspace/candidate_data.json")) as fh:
        d = json.load(fh)
    L = F(d["L"])
    sq = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in d["squares"]]
    return L, sq

def load_e1_teamb():
    raw = subprocess.run([GIT, "-C", ROOT, "show",
                          "49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json"],
                         check=True, capture_output=True, text=True).stdout
    d = json.loads(raw)
    L = F(d["L"])
    sq = [(F(q["x"]), F(q["y"]), F(q["cos"]), F(q["sin"])) for q in d["squares"]]
    return L, sq

SIN164_UP = F(1, 64)                          # sin(1/64) <= 1/64
SIN164_LO = F(1, 64) - F(1, 64) ** 3 / 6      # sin(1/64) >= x - x^3/6

def verts(x, y, c, s):
    return [(x + a * c - b * s, y + a * s + b * c)
            for a, b in ((F(1, 2), F(1, 2)), (F(1, 2), F(-1, 2)), (F(-1, 2), F(1, 2)), (F(-1, 2), F(-1, 2)))]

def control(name, L, sq):
    n2 = [c * c + s * s for (_, _, c, s) in sq]
    mins2 = [min(c * c, s * s) for (_, _, c, s) in sq]
    # tilt <= 1/64  <=>  sin^2 t <= sin^2(1/64); certify both directions
    small = [i for i in range(17) if mins2[i] <= SIN164_LO ** 2 * n2[i]]
    large = [i for i in range(17) if mins2[i] > SIN164_UP ** 2 * n2[i]]
    assert len(small) + len(large) == 17, "undecided tilt"
    assert len(small) < 14, name
    walls = {}
    for w in ("floor", "ceiling", "left", "right"):
        meet = []
        for i, (x, y, c, s) in enumerate(sq):
            vs = verts(x, y, c, s)
            dist = {"floor": min(v[1] for v in vs), "ceiling": L - max(v[1] for v in vs),
                    "left": min(v[0] for v in vs), "right": L - max(v[0] for v in vs)}[w]
            if dist < HS:
                meet.append(i)
        apex = all(mins2[i] >= HS * HS * n2[i] for i in meet)
        walls[w] = (len(meet), apex)
        assert len(meet) > 0
    k = sum(1 for w in walls if walls[w][1])
    print("D %s: L=%.9f, tilts<=1/64: %d (<14, outside the lemma's domain); "
          "per wall (#squares meeting Sigma_w(h*), all-apex): %s; k=%d"
          % (name, L, len(small), walls, k))

control("E1 archive (L=U)", *load_e1_archive())
control("E1 Team B rational (L=V)", *load_e1_teamb())

print("VB_C14 PASS")
